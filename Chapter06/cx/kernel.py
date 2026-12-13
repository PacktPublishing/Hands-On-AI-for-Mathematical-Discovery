"""The compiled part of the census: matching number, maximum
degree, and a bound that decides almost every tree without an
eigenvalue."""

import numpy as np
from numba import njit

from .trees import next_rooted, next_tree, parents


@njit(cache=True)
def matching_and_degree(par, matched, deg):
    """Maximum matching of a tree, leaves first, and maximum
    degree."""
    n, mu = par.size, 0
    matched[:] = False
    deg[:] = 0
    for v in range(n - 1, 0, -1):  # children come after parents
        p = par[v]
        deg[v] += 1
        deg[p] += 1
        if not matched[v] and not matched[p]:
            matched[v] = matched[p] = True
            mu += 1
    return mu, deg.max()


@njit(cache=True)
def bound_holds(n, mu, delta):
    """Exact: mu + sqrt(delta) >= 1 + sqrt(n - 1)? Since the star
    on delta + 1 vertices is a subgraph, lambda_1 >= sqrt(delta)."""
    a = mu - 1
    r = n - 1 - a * a - delta  # need 2 a sqrt(delta) >= r
    return r <= 0 or 4 * a * a * delta >= r * r


@njit(cache=True)
def census(L, i, lo, hi, cap):
    """Apply the bound to the trees with WROM index in [lo, hi).
    The walk starts at tree number i with level sequence L and
    leaves both at the first tree it did not visit. Returns how
    many trees the bound decided, up to cap trees it did not
    decide, their number, and the new index (-1 after the end)."""
    n = L.size
    decided, m = 0, 0
    found = np.zeros((cap, n), np.int64)
    par, deg = np.empty(n, np.int64), np.empty(n, np.int64)
    matched = np.empty(n, np.bool_)
    while i < hi:
        if not next_tree(L):
            return decided, found[:min(m, cap)], m, -1
        if i >= lo:
            parents(L, par)
            mu, delta = matching_and_degree(par, matched, deg)
            if bound_holds(n, mu, delta):
                decided += 1
            else:
                if m < cap:
                    found[m] = L
                m += 1
        i += 1
        if not next_rooted(L, -1):
            return decided, found[:min(m, cap)], m, -1
    return decided, found[:min(m, cap)], m, i
