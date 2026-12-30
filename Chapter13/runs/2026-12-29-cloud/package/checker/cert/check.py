"""Checkers for the certificates of lambda_1 + mu of a tree given
as a parent list (p[0] = -1, 0 <= p[v] < v). This module imports
nothing but python-flint: it shares no code with the producers,
which use NumPy and SciPy."""

from functools import reduce

from flint import arb


def collatz_wielandt(par, x):
    """Checker: for a connected graph and any vector x > 0,
    min (Ax)_v / x_v <= lambda_1 <= max (Ax)_v / x_v. The ratios
    are balls, so the bounds hold whatever the quality of x."""
    if min(x) <= 0:
        raise ValueError("the certificate must be positive")
    xs = [arb(float(t)) for t in x]  # a float is exact in arb
    ax = [arb(0) for _ in par]
    for v in range(1, len(par)):
        ax[v] += xs[par[v]]
        ax[par[v]] += xs[v]
    ratios = [s / t for s, t in zip(ax, xs)]
    lo = reduce(arb.min, (r.lower() for r in ratios))
    hi = reduce(arb.max, (r.upper() for r in ratios))
    return lo, hi

def check_matching(par, matching, cover):
    """Checker: the matching uses tree edges and no vertex twice,
    the cover touches every edge, and both have the same size.
    Every edge of a matching needs its own cover vertex, so then
    mu = len(matching) exactly."""
    seen = set()
    for v, p in matching:
        if par[v] != p or v in seen or p in seen:
            raise ValueError(f"not a matching at edge {v}-{p}")
        seen.update((v, p))
    c = set(cover)
    for v in range(1, len(par)):
        if v not in c and par[v] not in c:
            raise ValueError(f"edge {v}-{par[v]} is not covered")
    if len(matching) != len(c):
        raise ValueError("matching and cover differ in size")
    return len(matching)
