# Maintaining the site

Notes for maintainers. Readers do not need this file.

## Repository layout

```
├── index.html               Overview
├── degradation/ … data-infrastructure/   Seven review sections
├── explore/                 Paper Explorer
├── references/              Full reference list
├── trends/
│   ├── trend_mining.py      OpenAlex pipeline (standard-library Python)
│   ├── build_trends_page.py Renders trends/index.html
│   ├── clues.html           Written interpretation (edit by hand)
│   └── cache/               Cached API responses → reproducible numbers
├── data/
│   ├── core_v4.json         Original 69 papers (Crossref-corrected metadata)
│   ├── supplement_v5.json   72 papers added in v5, with summaries and tags
│   ├── build_papers_js.py   Builds data/papers.js for the interactive modules
│   └── papers.js            Generated, do not edit
├── assets/site.js           Shared JS: themes, BibTeX, reading list, page toolbar
├── toolkit/
│   ├── pvstab_bench/        Python package: split benchmarks, rule replication, sample-size rules
│   ├── tests/               Synthetic-data tests (run `pytest -q` inside toolkit/)
│   └── skills/pv-stability-ml-audit/   Agent skill for auditing ML stability claims
└── .github/workflows/pages.yml   Auto-deploys to GitHub Pages on push
```

## Maintaining the review

**Add or edit papers:** edit `data/core_v4.json` or `data/supplement_v5.json`, then run

```bash
python3 data/build_papers_js.py
```

**Refresh the trend signals.** Delete `trends/cache/` first to fetch new counts.

```bash
python3 trends/trend_mining.py
python3 trends/build_trends_page.py
```

**Preview locally.** The interactive pages also work when opened directly from disk.

```bash
python3 -m http.server 8000
```

Pushing to `main` redeploys the site automatically through GitHub Actions.

## Changelog

- **2026-12-20:** Added the `toolkit/` folder (pvstab-bench package and the pv-stability-ml-audit skill).
- **2026-12-18:** 72 verified papers added; Encapsulation, ML and Data sections written; Trend Clues page and Paper Explorer; interactive section pages; original reference metadata corrected against Crossref; automatic Pages deployment.
- **2026-04-29:** First full site with 10 pages and 69 papers.
