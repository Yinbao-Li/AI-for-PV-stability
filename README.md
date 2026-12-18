# AI-for-PV-stability
Summary of Cutting-edge AI technology for Perovskite Stability.

## Structure
Static site (GitHub Pages): `index.html` overview, one folder per section
(`degradation/`, `material-engineering/`, `process/`, `interface/`, `encapsulation/`,
`ml-methods/`, `data-infrastructure/`), `references/` (searchable list), and `trends/`.

- **v5 (2026-12-18)** adds 72 Crossref-verified papers as new subsections (1.2–1.4, 2.4–2.6, 3.3–3.4,
  4.4–4.5, 5.x, 6.x, 7.x). The machine-readable list is in `data/supplement_v5.json`.
- **Trend Clues** (`trends/`) is a reproducible bibliometric method (OpenAlex): topic momentum with 90% CIs,
  AI penetration per topic, method-family tracking and emerging-term detection, then interpretation.

Interactive modules (plain JS, no build step; also work when opened from disk):
- `explore/` — Paper Explorer: full-text search, section/theme/AI-relevance/edition/year facets, clickable timeline and
  section × theme map, shareable URL state, reading list (browser-local) and BibTeX export.
- `trends/` — compare topics over time, topic-landscape bubble chart, and adjustable clue-score weights.
- Section pages — filter bar, "titles only" view, star / copy-BibTeX / open-in-Explorer on every card (`assets/site.js`).

Adding papers: edit `data/core_v4.json` or `data/supplement_v5.json`, then run `python3 data/build_papers_js.py`.

Update the trend signals:
```bash
python3 trends/trend_mining.py       # cached in trends/cache/; delete the cache to refresh
python3 trends/build_trends_page.py  # rebuilds trends/index.html (interpretation lives in trends/clues.html)
```
