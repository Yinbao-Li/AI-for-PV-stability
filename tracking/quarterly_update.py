#!/usr/bin/env python3
"""Quarterly update of the living review (run by .github/workflows/quarterly-update.yml, or by hand).

Steps
  1. Refresh trend signals from OpenAlex (clears trends/cache/ first) and rebuild trends/index.html.
  2. Compare the new signals with the previous ones (momentum, quadrant and ranking changes).
  3. Find candidate papers published since the last run (tracking/candidates/<label>.json).
  4. Update the "last updated" stamps on the site and in README.md.
  5. Write tracking/reports/<label>.md (used as the pull-request description) and tracking/state.json.

Nothing is published automatically: the workflow opens a pull request for review.

Usage
  python3 tracking/quarterly_update.py               # full update
  python3 tracking/quarterly_update.py --keep-cache  # reuse cached trend queries (offline test)
  python3 tracking/quarterly_update.py --no-papers   # skip the paper search
"""
import argparse, datetime as dt, glob, io, json, os, re, shutil, subprocess, sys
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STATE = os.path.join(HERE, "state.json")
SIGNALS = os.path.join(ROOT, "trends", "trend_signals.json")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "trends"))


def quarter_label(d):
    return f"{d.year}-Q{(d.month - 1) // 3 + 1}"


def diff_signals(old, new):
    lines = []
    if old.get("windows") != new.get("windows"):
        lines.append(f"- Comparison windows moved: reference {old['windows']['reference']} → {new['windows']['reference']}, "
                     f"recent {old['windows']['recent']} → {new['windows']['recent']}. The written clues (trends/clues.html) need re-reading.")
    o = {t["name"]: t for t in old.get("topics", [])}
    rank_o = {t["name"]: i + 1 for i, t in enumerate(old.get("topics", []))}
    rows = []
    for i, t in enumerate(new["topics"]):
        p = o.get(t["name"], {})
        dm = t["momentum_log2"] - p.get("momentum_log2", float("nan"))
        flag = []
        if p and p.get("quadrant") != t["quadrant"]:
            flag.append(f"quadrant: {p.get('quadrant')} → {t['quadrant']}")
        if p and p.get("robust") != t["robust"]:
            flag.append("robustness changed")
        if p and abs(rank_o.get(t["name"], i + 1) - (i + 1)) >= 3:
            flag.append(f"clue rank {rank_o[t['name']]} → {i + 1}")
        rows.append(f"| {t['name'][2:]} | {p.get('momentum_log2', float('nan')):+.2f} → {t['momentum_log2']:+.2f} "
                    f"| {100 * p.get('ai_pen_recent', float('nan')):.1f}% → {100 * t['ai_pen_recent']:.1f}% | {'; '.join(flag)} |")
        if flag or abs(dm) > 0.3:
            lines.append(f"- **{t['name'][2:]}**: momentum {p.get('momentum_log2', float('nan')):+.2f} → {t['momentum_log2']:+.2f}"
                         + (f" ({'; '.join(flag)})" if flag else ""))
    om = {m["name"]: m for m in old.get("methods", [])}
    for m in new["methods"]:
        p = om.get(m["name"])
        if p and abs(m["momentum_log2"] - p["momentum_log2"]) > 0.3:
            lines.append(f"- Method **{m['name']}**: momentum {p['momentum_log2']:+.2f} → {m['momentum_log2']:+.2f}")
    table = ["| Topic | Momentum (log2) | AI penetration | Notable change |", "|---|---|---|---|"] + rows
    return lines, table


def stamp(date):
    iso = date.isoformat()
    changed = []
    for fn in glob.glob(os.path.join(ROOT, "*", "index.html")) + [os.path.join(ROOT, "index.html")]:
        t = open(fn, encoding="utf-8").read()
        t2 = re.sub(r"(Living Review · Updated )\d{4}-\d{2}-\d{2}", r"\g<1>" + iso, t)
        t2 = re.sub(r"(Last updated: )\d{4}-\d{2}-\d{2}", r"\g<1>" + iso, t2)
        if t2 != t:
            open(fn, "w", encoding="utf-8").write(t2)
            changed.append(os.path.relpath(fn, ROOT))
    rd = os.path.join(ROOT, "README.md")
    t = open(rd, encoding="utf-8").read()
    n = open(os.path.join(ROOT, "data", "papers.js"), encoding="utf-8").read().count('"n":')
    t2 = re.sub(r"badge/updated-[0-9-]+-", "badge/updated-" + iso.replace("-", "--") + "-", t)
    t2 = re.sub(r"badge/papers-\d+-", f"badge/papers-{n}-", t2)
    if t2 != t:
        open(rd, "w", encoding="utf-8").write(t2)
        changed.append("README.md")
    return changed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep-cache", action="store_true")
    ap.add_argument("--no-papers", action="store_true")
    ap.add_argument("--today", help="override the run date (YYYY-MM-DD)")
    ap.add_argument("--max-pages", type=int, default=10)
    a = ap.parse_args()
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    label = quarter_label(today)
    state = json.load(open(STATE)) if os.path.exists(STATE) else {"last_run": "2026-12-18"}
    old = json.load(open(SIGNALS)) if os.path.exists(SIGNALS) else {}

    # 1. trends (the trend windows follow the run date unless TREND_YEAR is set)
    os.environ.setdefault("TREND_YEAR", str(today.year))
    if not a.keep_cache:
        shutil.rmtree(os.path.join(ROOT, "trends", "cache"), ignore_errors=True)
    import trend_mining
    log = io.StringIO()
    with redirect_stdout(log):
        trend_mining.main()
    subprocess.run([sys.executable, os.path.join(ROOT, "trends", "build_trends_page.py")], check=True)
    new = json.load(open(SIGNALS))
    changes, table = diff_signals(old, new)

    # 2. papers
    cand_md, n_new, n_seen = [], 0, 0
    if not a.no_papers:
        import find_new_papers as F
        since = (dt.date.fromisoformat(state["last_run"]) - dt.timedelta(days=30)).isoformat()  # overlap for indexing lag
        cands, n_seen = F.find(since, max_pages=a.max_pages)
        n_new = len(cands)
        os.makedirs(os.path.join(HERE, "candidates"), exist_ok=True)
        json.dump({"label": label, "since": since, "generated": today.isoformat(), "candidates": cands},
                  open(os.path.join(HERE, "candidates", f"{label}.json"), "w"), indent=1, ensure_ascii=False)
        cand_md = ["| # | Score | § | Date | Title | Venue |", "|---|---|---|---|---|---|"]
        for i, c in enumerate(cands[:30], 1):
            cand_md.append(f"| {i} | {c['score']} | {c['suggested_section']} | {c['date']} | "
                           f"[{c['title'][:110].replace('|', '/')}](https://doi.org/{c['doi']}) | {(c['venue'] or '')[:40]} |")

    # 3. stamps and state
    stamped = stamp(today)
    state.update({"last_run": today.isoformat(), "last_label": label})
    json.dump(state, open(STATE, "w"), indent=1)

    # 4. report
    c = new["corpus"]
    yrs = new["windows"]["recent"]
    ai_share = 100 * sum(c["stability_ai"][str(y)] for y in yrs) / max(sum(c["stability"][str(y)] for y in yrs), 1)
    rep = [f"# Quarterly update {label}", "",
           f"Automatic run on {today.isoformat()}. Nothing is published until this pull request is merged.", "",
           "## Review checklist",
           "- [ ] Skim the trend changes below; if a quadrant or the windows changed, re-read `trends/clues.html`.",
           f"- [ ] Review candidate papers in `tracking/candidates/{label}.json`: set `\"accept\": true` for papers to add,"
           " then run `python3 tracking/accept_candidates.py` and commit to this branch.",
           "- [ ] Merge to publish (GitHub Pages redeploys automatically).", "",
           "## Corpus",
           f"- Stability corpus, recent window {yrs[0]}–{yrs[-1]}: {sum(c['stability'][str(y)] for y in yrs):,} papers; "
           f"AI-tagged share {ai_share:.1f}%.",
           f"- Provisional current year {new['windows']['provisional'][0]}: {c['stability'][str(new['windows']['provisional'][0])]:,} papers so far.", "",
           "## Trend changes since the last update", *(changes or ["- No notable changes (all momentum shifts < 0.3)."]), "",
           *table, ""]
    if not a.no_papers:
        rep += [f"## Candidate papers ({n_new} new of {n_seen} matching works since the last run)",
                "Ranked by a relevance score (AI and stability terms in the title, method keywords, citations). "
                "Top 30 shown; all are in the JSON file.", "", *cand_md, ""]
    rep += ["## Files changed automatically", "- trends/trend_signals.json, trends/index.html, trends/cache/",
            *(f"- {s}" for s in stamped), "- tracking/state.json" + (f", tracking/candidates/{label}.json" if not a.no_papers else "")]
    os.makedirs(os.path.join(HERE, "reports"), exist_ok=True)
    rp = os.path.join(HERE, "reports", f"{label}.md")
    open(rp, "w", encoding="utf-8").write("\n".join(rep) + "\n")
    print(rp)
    gh = os.environ.get("GITHUB_OUTPUT")
    if gh:
        with open(gh, "a") as f:
            f.write(f"label={label}\nreport={os.path.relpath(rp, ROOT)}\n")


if __name__ == "__main__":
    main()
