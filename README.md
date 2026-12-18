<div align="center">

# AI for PV Stability

**A living literature review of AI-driven stability engineering for perovskite solar cells**

[![Live site](https://img.shields.io/badge/Live%20site-yinbao--li.github.io%2FAI--for--PV--stability-1a73e8?style=for-the-badge)](https://yinbao-li.github.io/AI-for-PV-stability/)

![Papers](https://img.shields.io/badge/papers-141-2a78d6)
![DOIs verified](https://img.shields.io/badge/DOIs-Crossref%20verified-137333)
![Version](https://img.shields.io/badge/version-5-5f6368)
![Updated](https://img.shields.io/badge/updated-2026--12--18-5f6368)
![No build step](https://img.shields.io/badge/stack-static%20HTML%20%2B%20JS-9334e6)

**[Open the site](https://yinbao-li.github.io/AI-for-PV-stability/)** ·
**[Paper Explorer](https://yinbao-li.github.io/AI-for-PV-stability/explore/)** ·
**[Trend Clues](https://yinbao-li.github.io/AI-for-PV-stability/trends/)** ·
**[References](https://yinbao-li.github.io/AI-for-PV-stability/references/)**

</div>

---

## Why this review

Perovskite solar cells now match silicon on efficiency, but **lifetime** is what stands between them and the market. Machine learning, Bayesian optimisation and self-driving labs promise to speed up stability engineering, but the evidence is scattered across materials science, device physics, reliability testing and data science.

This site brings that evidence together along the whole stability value chain, from degradation physics to field-ready modules. It also adds a **reproducible trend analysis** that shows where research attention is moving and where AI has not yet arrived.

## At a glance

| | |
|---|---|
| **141** curated papers | 69 original + 72 added in v5; every DOI checked against Crossref |
| **7** review sections | Degradation · Materials · Process · Interface · Encapsulation & testing · ML methods · Data |
| **~34,000** papers analysed | OpenAlex stability corpus 2015–2026 for the trend analysis |
| **1.1% → 2.5% → 6.0%** | Share of stability papers using AI/ML (2020–22 → 2023–25 → 2026) |

## Explore the site

| Page | What you will find |
|---|---|
| [Overview](https://yinbao-li.github.io/AI-for-PV-stability/) | Category cards, headline metrics, what's new |
| [1 · Degradation](https://yinbao-li.github.io/AI-for-PV-stability/degradation/) | Intrinsic and stressor-coupled mechanisms, outdoor metastability, ML lifetime prediction |
| [2 · Material engineering](https://yinbao-li.github.io/AI-for-PV-stability/material-engineering/) | Composition, crystallisation, Sn/lead-free, autonomous composition screening, ML-guided additives |
| [3 · Process](https://yinbao-li.github.io/AI-for-PV-stability/process/) | Scalable deposition, HTLs, Bayesian/robotic process optimisation, in-line monitoring |
| [4 · Interface](https://yinbao-li.github.io/AI-for-PV-stability/interface/) | 2D/3D capping, SAM durability, buried interfaces, ML passivator discovery, tandems |
| [5 · Encapsulation & testing](https://yinbao-li.github.io/AI-for-PV-stability/encapsulation/) | Barriers and encapsulants, ISOS/IEC testing, field validation, lead management |
| [6 · ML methods](https://yinbao-li.github.io/AI-for-PV-stability/ml-methods/) | BO and self-driving labs, interpretable models, GNNs, ML potentials, LLMs |
| [7 · Data infrastructure](https://yinbao-li.github.io/AI-for-PV-stability/data-infrastructure/) | Open databases, stability labels, reporting standards, comparability |
| [Trend Clues](https://yinbao-li.github.io/AI-for-PV-stability/trends/) | Bibliometric method, signals, seven evidence-graded clues, research questions |
| [Paper Explorer](https://yinbao-li.github.io/AI-for-PV-stability/explore/) | Search and filter all papers, timeline, section × theme map, reading list, BibTeX |
| [References](https://yinbao-li.github.io/AI-for-PV-stability/references/) | Sortable, searchable full reference list with DOI links |

## Interactive modules

- **Paper Explorer:** full-text search plus filters for section, theme, AI relevance, edition and year. It has a clickable publication timeline and a section × theme heatmap, URLs that preserve the current view, a personal reading list stored in your browser, and one-click BibTeX export.
- **Trend Clues:** compare any topics over time (share, count or AI penetration), browse the topic-landscape bubble chart, and re-weight the clue score with sliders to see how the ranking changes.
- **Section pages:** an in-page filter bar, a "titles only" view, and star / copy-BibTeX / open-in-Explorer buttons on every paper card.

## How the trend analysis works

```
S1 Corpus ─▶ S2 Topic lens ─▶ S3 AI lens ─▶ S4 Method lens ─▶ S5 Term lens ─▶ S6 Signals & clues
OpenAlex     share of          AI-tagged      BO, SDL, GNN,      emerging title     momentum ± 90% CI,
stability    stability corpus  fraction per   SHAP, SciML,       vocabulary         quadrants, clue score,
search       per topic         topic          LLM, ML potentials (log-odds)         checked against papers
```

A signal counts as a **clue** only when it is statistically robust, is not an artefact of the keyword query, **and** is backed by specific papers in the curated review. Everything is cached, so the numbers can be reproduced exactly.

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

## Curation policy

- Every DOI is resolved against **Crossref**. Titles, authors, journals and years come from the Crossref record.
- Quantitative claims come from the papers' abstracts. Where a figure could not be confirmed, the result is described qualitatively.
- Original entries that cannot be matched to any published record are kept but flagged **"citation unverified"**.
- Trend numbers are attention signals, not quality judgements. Keyword lexicons are listed in `trends/trend_mining.py` so anyone can audit them.

## Feedback

Suggestions for missing papers, corrections or new topics are welcome through [GitHub Issues](https://github.com/Yinbao-Li/AI-for-PV-stability/issues).

## Changelog

- **v5 · 2026-12-18:** 72 new verified papers; the Encapsulation, ML and Data sections are written; new Trend Clues page and Paper Explorer; interactive section pages; original reference metadata corrected against Crossref; automatic Pages deployment.
- **v4 · 2026-04-29:** First full site with 10 pages and 69 papers.
