#!/usr/bin/env python3
"""Add reviewed candidates to the site.

1. In tracking/candidates/<label>.json set "accept": true for papers to keep (optionally change
   "suggested_section" to the right section number 1-7).
2. Run:  python3 tracking/accept_candidates.py
   Each accepted DOI is re-checked against Crossref (title, authors, venue, year), appended to
   data/tracked.json, and data/papers.js is rebuilt. The papers then appear in the Paper Explorer
   marked "tracked, awaiting curation" until a summary is written for them.
Standard library only; no personal information is sent (generic User-Agent).
"""
import glob, json, os, subprocess, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TRACKED = os.path.join(ROOT, "data", "tracked.json")
CATEGORY = {"1": "Degradation", "2": "Material engineering", "3": "Process", "4": "Interface",
            "5": "Encapsulation & testing", "6": "ML methods", "7": "Data infrastructure"}


def crossref(doi):
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi)
    req = urllib.request.Request(url, headers={"User-Agent": "pv-stability-living-review/1.0"})
    m = json.load(urllib.request.urlopen(req, timeout=30))["message"]
    auth = [f'{a.get("given", "")} {a.get("family", "")}'.strip() for a in m.get("author", [])[:3]]
    year = (m.get("published") or m.get("issued") or {}).get("date-parts", [[None]])[0][0]
    return {"title": (m.get("title") or [""])[0], "authors": ", ".join(auth) + (" et al." if len(m.get("author", [])) > 3 else ""),
            "venue": (m.get("container-title") or [""])[0], "year": year}


def main():
    tracked = json.load(open(TRACKED)) if os.path.exists(TRACKED) else []
    have = {p["doi"].lower() for p in tracked}
    n0 = 0
    for fn in ("core_v4.json", "supplement_v5.json"):
        n0 = max([n0] + [p["n"] for p in json.load(open(os.path.join(ROOT, "data", fn)))])
    n = max([n0] + [p["n"] for p in tracked])
    added = 0
    for fn in sorted(glob.glob(os.path.join(HERE, "candidates", "*.json"))):
        batch = json.load(open(fn))
        for c in batch["candidates"]:
            if c.get("accept") is not True or c["doi"].lower() in have:
                continue
            try:
                cr = crossref(c["doi"])
            except Exception as e:
                print("Crossref lookup failed, skipped:", c["doi"], e, file=sys.stderr)
                continue
            sec = str(c.get("suggested_section") or "6")[0]
            n += 1
            tracked.append({"n": n, "doi": c["doi"], "title": cr["title"] or c["title"], "authors": cr["authors"] or c["authors"],
                            "year": cr["year"] or c["year"], "venue": cr["venue"] or c["venue"], "section": sec,
                            "category": CATEGORY.get(sec, "ML methods"), "topics": c.get("topics", []),
                            "methods": c.get("methods", []), "tracked_in": batch["label"], "verified": "crossref"})
            have.add(c["doi"].lower())
            added += 1
            time.sleep(0.2)
    json.dump(tracked, open(TRACKED, "w"), indent=1, ensure_ascii=False)
    print(f"added {added}; data/tracked.json now has {len(tracked)} papers")
    subprocess.run([sys.executable, os.path.join(ROOT, "data", "build_papers_js.py")], check=True)


if __name__ == "__main__":
    main()
