"""The invariants of every tree with n_min to n_max vertices, as one
table: a NumPy array with one row per tree, in the order in which
cx.trees visits them, and one column per name in NAMES."""

from pathlib import Path

import numpy as np

from cx.trees import parents, trees

from .invariants import NAMES, invariants


def tree_table(n_max, n_min=3):
    rows = []
    for n in range(n_min, n_max + 1):
        par = np.empty(n, np.int64)
        for L in trees(n):
            parents(L, par)
            rows.append(invariants(par.tolist()))
    return np.array(rows, dtype=float)


def columns(table):
    return {x: table[:, i] for i, x in enumerate(NAMES)}


def tree_at(table, row):
    """Level sequence of the tree in a given row: count the rows
    with the same n before it and walk cx.trees that far."""
    ns = table[:, 0]
    n = int(ns[row])
    k = row - int(np.searchsorted(ns, n))
    for i, L in enumerate(trees(n)):
        if i == k:
            return L.tolist()


def cached_table(n_max, n_min=3, folder="data"):
    """tree_table, saved as data/trees-<n_min>-<n_max>.npy the first
    time and loaded from there afterwards."""
    path = Path(folder) / f"trees-{n_min}-{n_max}.npy"
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        tmp = path.with_suffix(".part.npy")
        np.save(tmp, tree_table(n_max, n_min))
        tmp.replace(path)  # never a half-written table
    return np.load(path)


def pair_minima(table):
    """Columns n, mu, lambda1 with one row per pair (n, mu) and the
    smallest lambda_1 over its trees: a lower bound on lambda_1 in
    n and mu holds for all trees exactly if it holds for these."""
    c = columns(table)
    best = {}
    for n, mu, lam in zip(c["n"], c["mu"], c["lambda1"]):
        best[n, mu] = min(best.get((n, mu), np.inf), lam)
    keys = sorted(best)
    return {"n": np.array([k[0] for k in keys]),
            "mu": np.array([k[1] for k in keys]),
            "lambda1": np.array([best[k] for k in keys])}
