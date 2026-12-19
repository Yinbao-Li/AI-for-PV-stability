"""Leakage-aware train/test splits for stability data.

Schemes
-------
random       KFold on devices (what most published studies report; leaks paper and composition)
paper        folds grouped by source paper (DOI): tests transfer to unseen laboratories/papers
composition  folds grouped by exact composition: tests transfer to unseen materials
temporal     train on records published before ``cut``, test on ``cut`` onwards: tests transfer to the future
"""
from __future__ import annotations

from typing import Iterator

import numpy as np
from sklearn.model_selection import GroupKFold, KFold

SCHEMES = ("random", "paper", "composition", "temporal")


def iter_splits(df, scheme: str, n_splits: int = 5, seed: int = 0, cut: int = 2019,
                group_col: str | None = None) -> Iterator[tuple[np.ndarray, np.ndarray]]:
    """Yield (train_idx, test_idx) positional index arrays."""
    n = len(df)
    if scheme == "random":
        yield from KFold(n_splits, shuffle=True, random_state=seed).split(np.zeros(n))
        return
    if scheme == "temporal":
        yr = df["year"].to_numpy()
        tr, te = np.where(yr < cut)[0], np.where(yr >= cut)[0]
        if len(tr) == 0 or len(te) == 0:
            raise ValueError(f"temporal split at {cut} leaves an empty side")
        yield tr, te
        return
    col = group_col or {"paper": "doi", "composition": "composition"}.get(scheme)
    if col is None:
        raise ValueError(f"unknown scheme {scheme!r}; choose from {SCHEMES} or pass group_col")
    groups = df[col].astype(str).to_numpy()
    # GroupKFold is deterministic; permute group ids per seed so repeated runs differ
    ug = np.unique(groups)
    perm = dict(zip(ug, np.random.RandomState(seed).permutation(len(ug))))
    g = np.array([perm[x] for x in groups])
    yield from GroupKFold(n_splits).split(np.zeros(n), groups=g)


def check_no_leak(df, train_idx, test_idx, col: str) -> int:
    """Number of ``col`` values present on both sides of a split (0 = no leakage on that key)."""
    a = set(df[col].iloc[train_idx].astype(str))
    b = set(df[col].iloc[test_idx].astype(str))
    return len(a & b)
