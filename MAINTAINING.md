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
│   ├── tracked.json         Papers added by the quarterly tracker (summary pending until curated)
│   ├── build_papers_js.py   Builds data/papers.js for the interactive modules
│   └── papers.js            Generated, do not edit
├── assets/site.js           Shared JS: themes, BibTeX, reading list, page toolbar
├── assets/theme.css         Shared visual theme ("lab observatory"), incl. dark mode; loaded on every page
├── assets/lattice.js        Animated perovskite-lattice header background (pauses off-screen, respects reduced motion)
├── tracking/
│   ├── quarterly_update.py  Quarterly pipeline: trends refresh, paper search, report, date stamps
│   ├── find_new_papers.py   OpenAlex search for candidate papers since the last run
│   ├── accept_candidates.py Adds reviewed candidates (Crossref-verified) to data/tracked.json
│   ├── candidates/          One JSON file of candidates per quarter (mark "accept": true)
│   ├── reports/             One Markdown report per quarter (also the pull-request text)
│   └── state.json           Date of the last run
├── toolkit/
│   ├── pvstab_bench/        Python package: split benchmarks, rule replication, sample-size rules
│   ├── tests/               Synthetic-data tests (run `pytest -q` inside toolkit/)
│   └── skills/pv-stability-ml-audit/   Agent skill for auditing ML stability claims
├── .github/workflows/pages.yml              Auto-deploys to GitHub Pages on push
└── .github/workflows/quarterly-update.yml   Quarterly update, opens a pull request for review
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

## Automatic quarterly updates

On the 3rd of January, April, July and October, the workflow `.github/workflows/quarterly-update.yml` runs `tracking/quarterly_update.py`. The run does five things:

1. **Trends:** re-fetches all trend counts from OpenAlex and rebuilds the Trend Clues page. The comparison windows roll with the calendar: in 2027 the recent window becomes 2024–2026.
2. **New papers:** searches for papers published since the last run, ranks them and suggests a section. They are written to `tracking/candidates/<YYYY-Qn>.json`.
3. **Date stamps:** updates the "last updated" dates on the site and in the README badges.
4. **Report:** writes `tracking/reports/<YYYY-Qn>.md`, which compares the new trend signals with the previous ones.
5. **Pull request:** opens a pull request titled "Quarterly update YYYY-Qn", with the report as its description.

**Nothing is published until you merge the pull request.** Merging redeploys GitHub Pages automatically.

### One-time setup on GitHub

1. Go to **Settings → Actions → General → Workflow permissions**. Select **Read and write permissions** and tick **Allow GitHub Actions to create and approve pull requests**.
2. Optional: under **Settings → Secrets and variables → Actions**, add these secrets:
   - `OPENALEX_MAILTO`: an e-mail address for OpenAlex's faster "polite pool". It is stored as a secret, never in the repository.
   - `OPENALEX_API_KEY`: only if OpenAlex asks for one.
3. To test it now, go to **Actions → Quarterly update → Run workflow**.

### Reviewing a quarterly pull request

1. Read the report in the pull-request description. If a topic changed quadrant, or the windows moved (every January), update the written interpretation in `trends/clues.html`.
2. Open `tracking/candidates/<YYYY-Qn>.json` and set `"accept": true` for the papers worth adding. If the suggested section is wrong, correct `suggested_section`.
3. On the pull-request branch, run `python3 tracking/accept_candidates.py` and commit the result. The script re-checks each DOI against Crossref, adds it to `data/tracked.json` and rebuilds `data/papers.js`.

Accepted papers then appear in the Paper Explorer, marked as added by the tracker. They have no summary until you write one in `data/tracked.json` (fields `summary` and `key_result`). The hand-written section pages are not changed automatically.

To run the same update locally:

```bash
python3 tracking/quarterly_update.py               # full run (about 70 OpenAlex requests)
python3 tracking/quarterly_update.py --keep-cache  # reuse cached trend data
```

To reproduce the published trend numbers exactly, set `TREND_YEAR=2026`.

## Changelog

- **2026-12-20:** New visual theme: night-sky headers with an animated perovskite lattice, numbered category cards, monospace read-outs and automatic dark mode.
- **2026-12-20:** Automatic quarterly updates: trend refresh, new-paper tracking and a review pull request (`tracking/`).
- **2026-12-20:** Added the `toolkit/` folder (pvstab-bench package and the pv-stability-ml-audit skill).
- **2026-12-18:** 72 verified papers added; Encapsulation, ML and Data sections written; Trend Clues page and Paper Explorer; interactive section pages; original reference metadata corrected against Crossref; automatic Pages deployment.
- **2026-04-29:** First full site with 10 pages and 69 papers.
