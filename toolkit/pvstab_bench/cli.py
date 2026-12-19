"""Command-line interface: ``pvstab-bench {bench,rules,power}``."""
from __future__ import annotations

import argparse
import json
import sys


def main(argv=None):
    ap = argparse.ArgumentParser(prog="pvstab-bench", description="Leakage-aware benchmarks and evidence checks for perovskite stability ML.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("bench", help="evaluate the reference model under random / grouped / temporal splits")
    b.add_argument("--data", required=True, help="path to Perovskite_database_content_all_data.csv")
    b.add_argument("--label", default="t80", choices=["t80", "extrap"])
    b.add_argument("--features", default="all,protocol,material")
    b.add_argument("--seeds", type=int, default=5)
    b.add_argument("--out", help="write JSON results here")

    r = sub.add_parser("rules", help="test the built-in design-rule registry (naive / adjusted / within-paper)")
    r.add_argument("--data", required=True)
    r.add_argument("--boot", type=int, default=1000)
    r.add_argument("--out")

    p = sub.add_parser("power", help="sample-size rules for a stability claim")
    p.add_argument("--gain", type=float, default=2.0, help="true lifetime gain (fold)")
    p.add_argument("--devices", type=int, help="your devices per arm (reports the minimum detectable gain)")

    a = ap.parse_args(argv)
    if a.cmd == "power":
        from .power import summary
        print(json.dumps(summary(a.gain, a.devices), indent=1))
        return 0

    from .data import load_perovskite_db
    df = load_perovskite_db(a.data)
    if a.cmd == "bench":
        from .bench import evaluate, leaderboard, mean_model
        res = {"mean predictor": evaluate(df, a.label, "all", seeds=range(a.seeds), model_factory=mean_model)}
        for fs in a.features.split(","):
            res[f"GBT, {fs} features"] = evaluate(df, a.label, fs, seeds=range(a.seeds))
            print(f"done: {fs}", file=sys.stderr)
        print(leaderboard(res))
    else:
        from .rules import run_registry
        res = run_registry(df, B=a.boot)
        for x in res:
            w = x.get("within", {})
            ci = w.get("ci")
            ci_s = f"[{10**ci[0]:.2f}x, {10**ci[1]:.2f}x]" if ci else ""
            print(f"{x['id']:4s} {x['rule'][:48]:48s} pooled {10**x['naive']['est']:.2f}x  adjusted {10**x['adjusted']['est']:.2f}x  "
                  f"within {10**w.get('est', 0):.2f}x {ci_s} papers={w.get('papers', 0)}  -> {x['verdict']}")
    if a.out:
        json.dump(res, open(a.out, "w"), indent=1, default=float)
    return 0


if __name__ == "__main__":
    sys.exit(main())
