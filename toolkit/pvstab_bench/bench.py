"""Benchmark a stability model under random, grouped and temporal splits."""
from __future__ import annotations

from typing import Callable

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score

from .data import MATERIAL_FEATURES, PROTOCOL_FEATURES, encode
from .splits import SCHEMES, iter_splits

LABELS = {"t80": "y_t80", "extrap": "y_extrap"}
FEATURE_SETS = {"protocol": PROTOCOL_FEATURES, "material": MATERIAL_FEATURES,
                "all": PROTOCOL_FEATURES + MATERIAL_FEATURES}


def default_model(categorical_mask):
    """Gradient-boosted trees used in the reference re-analysis."""
    return HistGradientBoostingRegressor(max_iter=300, learning_rate=0.06, max_leaf_nodes=31, min_samples_leaf=20,
                                         l2_regularization=1.0, categorical_features=categorical_mask, random_state=0)


def mean_model(categorical_mask):
    class _Mean:
        def fit(self, X, y): self.m = float(np.mean(y)); return self
        def predict(self, X): return np.full(len(X), self.m)
    return _Mean()


def _within_paper_rho(y, p, groups):
    acc = []
    for g in np.unique(groups):
        i = np.where(groups == g)[0]
        if len(i) < 3 or np.ptp(y[i]) == 0:
            continue
        r = spearmanr(y[i], p[i]).correlation
        if np.isfinite(r):
            acc.append(r)
    return float(np.mean(acc)) if acc else float("nan")


def evaluate(df: pd.DataFrame, label: str = "t80", features: str | list[str] = "all",
             schemes=SCHEMES, seeds=(0, 1, 2, 3, 4), model_factory: Callable = default_model,
             cut: int = 2019) -> dict:
    """Out-of-sample metrics for one label/feature set under each split scheme.

    ``model_factory(categorical_mask)`` must return an object with fit/predict. Grouped schemes are averaged over
    ``seeds`` (different group-to-fold assignments); the temporal scheme is a single split.
    Returns {scheme: {metric: [mean, sd]}} plus dataset sizes.
    """
    ycol = LABELS.get(label, label)
    d = df[np.isfinite(df[ycol])].reset_index(drop=True)
    cols = FEATURE_SETS[features] if isinstance(features, str) else list(features)
    X, cat = encode(d[cols])
    y = d[ycol].to_numpy()
    groups = d["doi"].astype(str).to_numpy()
    out = {"label": ycol, "features": cols if not isinstance(features, str) else features,
           "n": int(len(d)), "n_papers": int(d["doi"].nunique())}
    for sc in schemes:
        runs = []
        for sd in (seeds if sc != "temporal" else (0,)):
            pred = np.full(len(y), np.nan)
            for tr, te in iter_splits(d, sc, seed=sd, cut=cut):
                m = model_factory(cat)
                m.fit(X[tr], y[tr])
                pred[te] = m.predict(X[te])
            ok = np.isfinite(pred)
            runs.append({"r2": r2_score(y[ok], pred[ok]), "spearman": spearmanr(y[ok], pred[ok]).correlation,
                         "mae": mean_absolute_error(y[ok], pred[ok]),
                         "within_paper_spearman": _within_paper_rho(y[ok], pred[ok], groups[ok])})
        out[sc] = {k: [float(np.mean([r[k] for r in runs])), float(np.std([r[k] for r in runs]))] for k in runs[0]}
    return out


def leaderboard(results: dict[str, dict], metric: str = "r2") -> str:
    """Markdown table: rows = model/feature runs, columns = split schemes."""
    schemes = [s for s in SCHEMES if any(s in r for r in results.values())]
    lines = ["| run | n | " + " | ".join(schemes) + " | inflation (random/paper) |",
             "|---|---|" + "---|" * len(schemes) + "---|"]
    for name, r in results.items():
        cells = [f"{r[s][metric][0]:.2f}" if s in r else "" for s in schemes]
        infl = ""
        if "random" in r and "paper" in r and r["paper"][metric][0] > 0:
            infl = f"{r['random'][metric][0] / r['paper'][metric][0]:.1f}x"
        lines.append(f"| {name} | {r['n']} | " + " | ".join(cells) + f" | {infl} |")
    return "\n".join(lines)
