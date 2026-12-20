#!/usr/bin/env python3
"""Find candidate papers published since the last update (OpenAlex), rank them and suggest a section.

Candidates are NOT added to the site automatically: they are written to tracking/candidates/<label>.json
for a human to review. Mark the ones to keep with "accept": true and run tracking/accept_candidates.py.

Standard library only. Optional environment variables: OPENALEX_API_KEY, OPENALEX_MAILTO.
"""
import json, math, os, re, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "trends"))
import trend_mining as TM  # noqa: E402  (reuses the validated lexicons)

API = "https://api.openalex.org/works?"
KEEP_TYPES = {"article", "review", "preprint", "letter"}
SECTION_OF_METHOD = "6"


def _rx(q):
    terms = re.findall(r'"([^"]+)"', q) + [w for w in re.sub(r'"[^"]+"', " ", q).replace("(", " ").replace(")", " ").split()
                                         if w not in ("OR", "AND")]
    return re.compile("|".join(r"\b" + re.escape(t).replace(r"\ ", r"[\s-]") + r"\b" for t in terms), re.I)


TOPIC_RX = [(k, _rx(q)) for k, q in TM.TOPICS.items()]
METHOD_RX = [(k, _rx(q)) for k, q in TM.METHODS.items()]
AI_RX = _rx(TM.AI)
STAB_RX = re.compile(r"\b(stab\w*|degrad\w*|lifetime|durab\w*|reliab\w*|T80|ageing|aging)\b", re.I)


def _get(params):
    url = API + urllib.parse.urlencode(params)
    extra = {k: os.environ[e] for k, e in (("api_key", "OPENALEX_API_KEY"), ("mailto", "OPENALEX_MAILTO")) if os.environ.get(e)}
    if extra:
        url += "&" + urllib.parse.urlencode(extra)
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "pv-stability-living-review/1.0"})
            return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception as e:  # rate limit / transient
            print("retry", attempt, e, file=sys.stderr)
            time.sleep(3 * (attempt + 1))
    raise RuntimeError("OpenAlex request failed: " + params.get("filter", ""))


def _abstract(inv):
    if not inv:
        return ""
    pos = sorted((p, w) for w, ps in inv.items() for p in ps)
    return " ".join(w for _, w in pos)


def _norm_doi(d):
    return (d or "").lower().replace("https://doi.org/", "").strip()


def known_dois():
    out = set()
    for fn in ("core_v4.json", "supplement_v5.json", "tracked.json"):
        p = os.path.join(ROOT, "data", fn)
        if os.path.exists(p):
            out |= {_norm_doi(x.get("doi")) for x in json.load(open(p)) if x.get("doi")}
    cdir = os.path.join(HERE, "candidates")
    if os.path.isdir(cdir):
        for fn in os.listdir(cdir):
            if fn.endswith(".json"):
                out |= {_norm_doi(x.get("doi")) for x in json.load(open(os.path.join(cdir, fn)))["candidates"]}
    out.discard("")
    return out


def find(since: str, max_pages: int = 10):
    """Return ranked candidate dicts for works published on/after ``since`` (YYYY-MM-DD)."""
    query = f"{TM.BASE} AND {TM.AI}"
    rows, seen = [], known_dois()
    for page in range(1, max_pages + 1):
        d = _get({"filter": f"title_and_abstract.search:{query},from_publication_date:{since}",
                  "select": "id,doi,title,publication_date,publication_year,type,primary_location,authorships,"
                            "cited_by_count,abstract_inverted_index",
                  "per_page": 100, "page": page, "sort": "publication_date:desc"})
        rows += d["results"]
        if len(d["results"]) < 100:
            break
        time.sleep(0.3)
    out = []
    for r in rows:
        doi = _norm_doi(r.get("doi"))
        if not doi or doi in seen or (r.get("type") or "") not in KEEP_TYPES or not r.get("title"):
            continue
        seen.add(doi)
        title = r["title"]
        abst = _abstract(r.get("abstract_inverted_index"))
        text = title + " " + abst
        topics = [k for k, rx in TOPIC_RX if rx.search(text)]
        methods = [k for k, rx in METHOD_RX if rx.search(text)]
        score = (2.0 * bool(AI_RX.search(title)) + 2.0 * bool(STAB_RX.search(title)) + 1.0 * ("perovskite" in title.lower())
                 + 0.5 * len(methods[:2]) + 0.5 * math.log1p(r.get("cited_by_count") or 0)
                 + (0.5 if r.get("type") != "preprint" else 0.0) - (0.5 if r.get("type") == "review" else 0.0))
        src = ((r.get("primary_location") or {}).get("source") or {}).get("display_name")
        authors = [a["author"]["display_name"] for a in (r.get("authorships") or [])[:3] if a.get("author")]
        sec = topics[0].split(" ")[0] if topics else SECTION_OF_METHOD
        out.append({"accept": None, "score": round(score, 2), "doi": doi, "title": title,
                    "authors": ", ".join(authors) + (" et al." if len(r.get("authorships") or []) > 3 else ""),
                    "venue": src, "date": r.get("publication_date"), "year": r.get("publication_year"),
                    "type": r.get("type"), "cites": r.get("cited_by_count"),
                    "suggested_section": sec, "topics": [t[2:] for t in topics], "methods": methods,
                    "abstract_snippet": abst[:280] + ("…" if len(abst) > 280 else ""), "openalex": r.get("id")})
    out.sort(key=lambda x: -x["score"])
    return out, len(rows)


if __name__ == "__main__":
    since = sys.argv[1] if len(sys.argv) > 1 else time.strftime("%Y-%m-01")
    c, n = find(since, max_pages=2)
    print(f"{n} works since {since}; {len(c)} new candidates")
    for x in c[:10]:
        print(f"{x['score']:5.2f}  §{x['suggested_section']}  {x['date']}  {x['title'][:90]}")
