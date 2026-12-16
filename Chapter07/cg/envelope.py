"""Extremal values per n, and formulas in n that match them: the
step with which AutoGraphiX turned extremal graphs into
conjectures. For 17 <= n <= 30 the extremal values come from the
census of Chapter 6, copied to data/ch6-census."""

import json
import math
from pathlib import Path

import networkx as nx
import numpy as np

from cx.trees import edges
from cx.wagner import lambda1, matching_number

CENSUS = "data/ch6-census"


def table_minima(cols, f):
    """min over the trees of each n of f(cols), and the row where
    it is attained."""
    values, ns = f(cols), cols["n"]
    out = {}
    for n in np.unique(ns):
        rows = np.flatnonzero(ns == n)
        i = rows[np.argmin(values[rows])]
        out[int(n)] = (float(values[i]), int(i))
    return out


def census(path=CENSUS):
    """n -> (number of trees, counterexamples, equality cases)."""
    out = {}
    for p in Path(path).glob("n*.json"):
        r = json.loads(p.read_text())["result"]
        out[r["n"]] = (r["trees"], r["counterexample"],
                       r["holds with equality"])
    return dict(sorted(out.items()))


def census_minima(path=CENSUS):
    """min of lambda_1 + mu over all trees on n vertices: the best
    counterexample if there is one; otherwise the bound itself,
    attained by the star."""
    out = {}
    for n, (_, found, _) in census(path).items():
        best = math.sqrt(n - 1) + 1
        for L in found:
            G = nx.Graph(edges(L))
            best = min(best, lambda1(G) + matching_number(G))
        out[n] = best
    return out


def formulas():
    """c sqrt(n + s) + b and c n + b for small c, s, and b."""
    def num(x):
        return f"{x:+g}".replace("+", " + ").replace("-", " - ")
    for c in (0.5, 1, 2):
        cs = "" if c == 1 else f"{c:g}*"
        for s in (-2, -1, 0, 1, 2):
            for b in (-2, -1, 0, 1, 2):
                label = f"{cs}sqrt(n{num(s) if s else ''})"
                label += num(b) if b else ""
                yield label, lambda n, c=c, s=s, b=b: (
                    c * math.sqrt(n + s) + b)
        for b in (-2, -1, 0, 1, 2):
            yield (f"{cs}n{num(b) if b else ''}",
                   lambda n, c=c, b=b: c * n + b)


def fit(minima, tol=1e-9):
    """Formulas that match the minima at the smallest n, each with
    the first n where it stops matching (None: matches them all)."""
    ns = sorted(minima)
    out = []
    for label, g in formulas():
        bad = [n for n in ns if abs(g(n) - minima[n]) > tol]
        if not bad or bad[0] > ns[0]:
            out.append((label, bad[0] if bad else None))
    return sorted(out, key=lambda r: -(r[1] or math.inf))


def shape(L):
    """D(a,b,...): stars with a, b, ... leaves in a row, each center
    joined to the next through one vertex; S(a,b): two stars whose
    centers are adjacent (from Chapter 6)."""
    T = nx.Graph(edges(L))
    inner = T.subgraph(v for v in T if T.degree(v) > 1)
    leaves = {v: T.degree(v) - inner.degree(v) for v in inner}
    ends = [v for v in inner if inner.degree(v) <= 1]
    if max(d for _, d in inner.degree()) <= 2 and len(ends) == 2:
        path = nx.shortest_path(inner, *ends)
        seq = [leaves[v] for v in path]
        seq = max(seq, seq[::-1])
        if len(seq) == 2 and min(seq) > 0:
            return f"S({seq[0]},{seq[1]})"
        if all(s == 0 for s in seq[1::2]) and all(seq[0::2]):
            return "D(" + ",".join(map(str, seq[0::2])) + ")"
    return f"inner degrees {sorted(dict(inner.degree()).values())}"
