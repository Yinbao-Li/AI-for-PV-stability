#!/usr/bin/env python3
"""Trend-clue mining for the "AI for PV Stability" living review.

Pipeline (see trends/index.html for the rationale):
  S1  Corpus      - define the stability corpus B in OpenAlex (title+abstract boolean search).
  S2  Topic lens  - count B ∩ topic per year for every review category (normalised share).
  S3  AI lens     - count B ∩ topic ∩ AI per year -> AI-penetration of each topic.
  S4  Method lens - count B ∩ AI ∩ method family per year (BO, GNN, SHAP, LLM, ...).
  S5  Term lens   - harvest titles of B ∩ AI, compare bigram use in a recent window vs a
                    reference window with weighted log-odds (informative Dirichlet prior).
  S6  Signals     - momentum, volume, AI-gap -> quadrant + "clue score", written to JSON.

Only the Python standard library is used. Every API response is cached in
trends/cache/, so re-running is free and results are reproducible; delete the
cache to refresh (tracking/quarterly_update.py does this automatically). Queries must not contain commas (OpenAlex filter separator).
"""
import json, math, os, re, sys, time, hashlib, urllib.parse, urllib.request
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache")
OUT = os.path.join(HERE, "trend_signals.json")
API = "https://api.openalex.org/works?"
# Windows roll with the calendar so the quarterly update stays current. The current year is
# provisional (indexing lag) and never used in a baseline. Set TREND_YEAR to reproduce a past run
# (TREND_YEAR=2026 gives the published windows: reference 2020-22, recent 2023-25).
Y0 = 2015
Y1 = int(os.environ.get("TREND_YEAR") or time.strftime("%Y"))
REF = tuple(range(Y1 - 6, Y1 - 3))   # reference window, e.g. 2020-2022
REC = tuple(range(Y1 - 3, Y1))       # recent complete window, e.g. 2023-2025

BASE = 'perovskite AND (solar OR photovoltaic) AND (stability OR degradation OR lifetime)'
AI = ('("machine learning" OR "deep learning" OR "neural network" OR "Bayesian optimization" '
      'OR "artificial intelligence" OR "active learning" OR "data-driven")')

# Topic lexicon mirrors the review's section structure (1.x ... 7.x).
TOPICS = {
    "1 Ion migration & phase segregation": '("ion migration" OR "halide segregation" OR "phase segregation")',
    "1 Reverse bias & shading": '("reverse bias" OR "shading")',
    "1 Outdoor / field degradation": '(outdoor OR "field test" OR "real-world")',
    "2 Compositional engineering": '("mixed cation" OR "A-site" OR "compositional engineering" OR "cesium formamidinium")',
    "2 Additives & defect passivation": '(additive OR passivation)',
    "2 Tin-based & lead-free": '(tin OR "lead-free")',
    "3 Scalable deposition & modules": '("slot-die" OR "blade coating" OR "spray coating" OR "module")',
    "3 Self-assembled monolayer HTL": '("self-assembled monolayer" OR SAM)',
    "4 2D/3D interfaces": '("2D/3D" OR "two-dimensional" OR "low-dimensional")',
    "4 Perovskite/Si tandem": '(tandem)',
    "5 Encapsulation": '(encapsulation OR encapsulant OR "barrier layer")',
    "5 Standardised testing (ISOS / damp heat)": '(ISOS OR "damp heat" OR "IEC 61215")',
}
METHODS = {
    "Bayesian optimisation / active learning": '("Bayesian optimization" OR "Bayesian optimisation" OR "active learning" OR "Gaussian process")',
    "Autonomous / high-throughput labs": '("self-driving" OR autonomous OR "high-throughput" OR robotic)',
    "Graph & deep neural networks": '("graph neural network" OR "convolutional neural network" OR "deep learning")',
    "Interpretable ML (SHAP etc.)": '(SHAP OR interpretable OR explainable)',
    "Physics-informed / scientific ML": '("physics-informed" OR "physics informed" OR "scientific machine learning")',
    "LLM / NLP literature mining": '("large language model" OR "natural language processing" OR "text mining" OR GPT)',
    "Interatomic potentials / DFT+ML": '("interatomic potential" OR "machine-learned potential" OR "machine learning potential")',
}

def _auth(url):
    """Optional OpenAlex credentials from the environment (kept out of the cache key and the repo)."""
    extra = {k: os.environ[e] for k, e in (("api_key", "OPENALEX_API_KEY"), ("mailto", "OPENALEX_MAILTO")) if os.environ.get(e)}
    return url + ("&" + urllib.parse.urlencode(extra) if extra else "")

def _get(params):
    url = API + urllib.parse.urlencode(params)
    os.makedirs(CACHE, exist_ok=True)
    fn = os.path.join(CACHE, hashlib.sha1(url.encode()).hexdigest()[:16] + ".json")
    if os.path.exists(fn):
        return json.load(open(fn))
    for attempt in range(4):
        try:
            req = urllib.request.Request(_auth(url), headers={"User-Agent": "pv-stability-living-review/1.0"})
            d = json.load(urllib.request.urlopen(req, timeout=60))
            json.dump(d, open(fn, "w"))
            time.sleep(0.2)
            return d
        except Exception as e:  # rate limit / transient
            print("retry", attempt, e, file=sys.stderr); time.sleep(2 * (attempt + 1))
    raise RuntimeError(url)

def yearly(query):
    d = _get({"filter": f"title_and_abstract.search:{query},publication_year:{Y0}-{Y1}",
              "group_by": "publication_year"})
    c = {int(g["key"]): g["count"] for g in d["group_by"]}
    return {y: c.get(y, 0) for y in range(Y0, Y1 + 1)}

def harvest_titles(query, max_pages=6):
    rows = []
    for page in range(1, max_pages + 1):
        d = _get({"filter": f"title_and_abstract.search:{query},publication_year:{Y0}-{Y1}",
                  "select": "id,doi,title,publication_year,cited_by_count",
                  "per_page": 200, "page": page})
        rows += d["results"]
        if len(d["results"]) < 200:
            break
    return rows

def win(series, years):
    return sum(series[y] for y in years)

def log2ratio(a, b, eps=1e-9):
    return math.log2((a + eps) / (b + eps))

STOP = set("""a an the of for in on and with to by via from as at into using based toward towards
its their is are be or under over through than high highly efficient efficiency stable stability
perovskite perovskites solar cell cells photovoltaic photovoltaics device devices study new
review comprehensive challenges future insights strategies perspective perspectives recent advances
progress emerging sustainable framework energy approach approaches application applications role
toward analysis investigation performance enhanced enhancing improved improving novel""".split())

def bigrams(title):
    w = [t for t in re.findall(r"[a-z0-9\-]+", (title or "").lower()) if t not in STOP and len(t) > 2]
    return set(w) | {f"{a} {b}" for a, b in zip(w, w[1:])}

def log_odds(rec, ref, prior):
    """Weighted log-odds with informative Dirichlet prior (Monroe, Colaresi & Quinn 2008)."""
    n1, n2, a0 = sum(rec.values()), sum(ref.values()), sum(prior.values())
    out = {}
    for w in rec:
        if rec[w] < 4:
            continue
        aw = prior[w]
        d = (math.log((rec[w] + aw) / (n1 + a0 - rec[w] - aw))
             - math.log((ref[w] + aw) / (n2 + a0 - ref[w] - aw)))
        var = 1 / (rec[w] + aw) + 1 / (ref[w] + aw)
        out[w] = d / math.sqrt(var)
    return out

def momentum_ci(n_rec, n_ref, base_rec, base_ref, z=1.645):
    """log2 ratio of shares with a 90% Poisson CI (delta method on the log scale)."""
    if n_rec == 0 or n_ref == 0:
        return None, None
    m = log2ratio(n_rec / base_rec, n_ref / base_ref)
    se = math.sqrt(1 / n_rec + 1 / n_ref + 1 / base_rec + 1 / base_ref) / math.log(2)
    return round(m - z * se, 3), round(m + z * se, 3)

def main():
    base = yearly(BASE)
    base_ai = yearly(f"{BASE} AND {AI}")
    allpsc = yearly('perovskite AND (solar OR photovoltaic)')
    topics = []
    for name, q in TOPICS.items():
        t = yearly(f"{BASE} AND {q}")
        ta = yearly(f"{BASE} AND {q} AND {AI}")
        share = {y: t[y] / base[y] if base[y] else 0 for y in t}
        mom = log2ratio(sum(share[y] for y in REC) / 3, sum(share[y] for y in REF) / 3)
        lo, hi = momentum_ci(win(t, REC), win(t, REF), win(base, REC), win(base, REF))
        pen_rec = win(ta, REC) / max(win(t, REC), 1)
        pen_ref = win(ta, REF) / max(win(t, REF), 1)
        topics.append(dict(name=name, counts=t, ai_counts=ta, share=share,
                           volume_recent=win(t, REC), momentum_log2=mom, momentum_ci90=[lo, hi],
                           robust=(lo is not None and (lo > 0 or hi < 0)),
                           ai_pen_recent=pen_rec, ai_pen_ref=pen_ref))
    # Relative thresholds -> robust to corpus size
    vols = sorted(x["volume_recent"] for x in topics); vmed = vols[len(vols) // 2]
    pens = sorted(x["ai_pen_recent"] for x in topics); pmed = pens[len(pens) // 2]
    for x in topics:
        hi_v, up = x["volume_recent"] >= vmed, x["momentum_log2"] > 0.1
        x["quadrant"] = ("Hot (large & rising)" if hi_v and up else
                         "Emerging (small & rising)" if up else
                         "Mature (large & flat/declining)" if hi_v else "Niche / cooling")
        # Clue score: rising topics whose AI penetration is still below median = open opportunity
        x["ai_gap"] = (pmed - x["ai_pen_recent"]) / max(pmed, 1e-9)
        x["clue_score"] = round(x["momentum_log2"] + 0.5 * max(x["ai_gap"], 0), 3)
    methods = []
    for name, q in METHODS.items():
        m = yearly(f"{BASE} AND {AI} AND {q}")
        lo, hi = momentum_ci(win(m, REC), win(m, REF), win(base_ai, REC), win(base_ai, REF))
        methods.append(dict(name=name, counts=m, recent=win(m, REC), reference=win(m, REF),
                            momentum_ci90=[lo, hi], robust=(lo is not None and (lo > 0 or hi < 0)),
                            momentum_log2=log2ratio(win(m, REC) / max(win(base_ai, REC), 1),
                                                    win(m, REF) / max(win(base_ai, REF), 1))))
    rows = harvest_titles(f"{BASE} AND {AI}")
    rec_c, ref_c = Counter(), Counter()
    for r in rows:
        y = r.get("publication_year") or 0
        grams = bigrams(r.get("title"))
        if y >= Y1 - 2: rec_c.update(grams)
        elif y <= Y1 - 4: ref_c.update(grams)
    prior = Counter(); prior.update(rec_c); prior.update(ref_c)
    prior = Counter({w: 0.01 * c + 0.01 for w, c in prior.items()})
    lo = log_odds(rec_c, ref_c, prior)
    emerging = sorted(lo.items(), key=lambda kv: (-kv[1], kv[0]))[:25]
    top_cited_recent = sorted([r for r in rows if (r.get("publication_year") or 0) >= Y1 - 3],
                              key=lambda r: -(r.get("cited_by_count") or 0))[:15]
    out = dict(generated=time.strftime("%Y-%m-%d"), query_base=BASE, query_ai=AI,
               windows=dict(reference=REF, recent=REC, provisional=[Y1]),
               corpus=dict(all_psc=allpsc, stability=base, stability_ai=base_ai,
                           harvested_ai_titles=len(rows)),
               topics=sorted(topics, key=lambda x: -x["clue_score"]),
               methods=sorted(methods, key=lambda x: -x["momentum_log2"]),
               emerging_terms=[dict(term=w, z=round(z, 2), recent=rec_c[w], ref=ref_c[w]) for w, z in emerging],
               top_cited_recent_ai=[dict(title=r["title"], year=r["publication_year"], doi=r.get("doi"),
                                         cites=r.get("cited_by_count")) for r in top_cited_recent])
    json.dump(out, open(OUT, "w"), indent=1, ensure_ascii=False)
    print("wrote", OUT)
    for x in out["topics"]:
        print(f"{x['name']:45s} vol={x['volume_recent']:6d} mom={x['momentum_log2']:+.2f} "
              f"CI={x['momentum_ci90']} robust={x['robust']} AIpen={100*x['ai_pen_recent']:.1f}% (ref {100*x['ai_pen_ref']:.1f}%) {x['quadrant']} clue={x['clue_score']}")
    for m in out["methods"]:
        print(f"  {m['name']:42s} recent={m['recent']:4d} ref={m['reference']:3d} mom={m['momentum_log2']:+.2f} CI={m['momentum_ci90']}")
    print("emerging:", ", ".join(f"{e['term']}({e['z']};{e['ref']}->{e['recent']})" for e in out["emerging_terms"][:25]))
    print("AI corpus by year:", base_ai, "\nstability corpus:", base)

if __name__ == "__main__":
    main()
