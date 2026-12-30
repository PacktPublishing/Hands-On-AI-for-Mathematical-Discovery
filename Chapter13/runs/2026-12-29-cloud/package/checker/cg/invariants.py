"""Invariants of a tree given by its parent array (par[0] = -1 and
par[v] < v, as cx.trees produces them). All are exact integers,
except the largest eigenvalue lambda_1."""

from collections import deque

import numpy as np

NAMES = ("n", "leaves", "Delta", "diam", "mu", "alpha", "gamma",
         "lambda1", "wiener")


def children(par):
    kids = [[] for _ in par]
    for v in range(1, len(par)):
        kids[par[v]].append(v)
    return kids


def matching_independence_domination(par):
    """Matching, independence, and domination number by dynamic
    programming from the leaves up; three separate recurrences,
    so that no identity between them is built in."""
    n, kids = len(par), children(par)
    m0, m1 = [0] * n, [0] * n  # matching: v unmatched / any
    i0, i1 = [0] * n, [1] * n  # independent set: v out / v in
    INF = n + 1
    d_in, d_cov, d_open = [1] * n, [0] * n, [0] * n
    for v in range(n - 1, -1, -1):
        ks = kids[v]
        m0[v] = sum(m1[c] for c in ks)
        m1[v] = max([m0[v]]
                    + [m0[v] - m1[c] + m0[c] + 1 for c in ks])
        i0[v] = sum(max(i0[c], i1[c]) for c in ks)
        i1[v] = 1 + sum(i0[c] for c in ks)
        # domination: v in the set / v dominated by a child /
        # v not yet dominated (its parent must dominate it)
        d_in[v] = 1 + sum(min(d_in[c], d_cov[c], d_open[c])
                          for c in ks)
        d_open[v] = sum(d_cov[c] for c in ks) if ks else 0
        if ks:
            base = sum(min(d_in[c], d_cov[c]) for c in ks)
            extra = min(max(0, d_in[c] - d_cov[c]) for c in ks)
            d_cov[v] = base + extra
        else:
            d_cov[v] = INF
    return m1[0], max(i0[0], i1[0]), min(d_in[0], d_cov[0])


def distances_from(adj, s):
    dist = [-1] * len(adj)
    dist[s] = 0
    queue = deque([s])
    while queue:
        u = queue.popleft()
        for w in adj[u]:
            if dist[w] < 0:
                dist[w] = dist[u] + 1
                queue.append(w)
    return dist


def invariants(par):
    """The row of NAMES for one tree."""
    n = len(par)
    adj = [[] for _ in range(n)]
    A = np.zeros((n, n))
    for v in range(1, n):
        p = par[v]
        adj[v].append(p)
        adj[p].append(v)
        A[v, p] = A[p, v] = 1
    deg = [len(a) for a in adj]
    dist = [distances_from(adj, s) for s in range(n)]
    mu, alpha, gamma = matching_independence_domination(par)
    lam = float(np.linalg.eigvalsh(A)[-1])
    return (n, sum(d == 1 for d in deg), max(deg),
            max(max(row) for row in dist), mu, alpha, gamma,
            lam, sum(map(sum, dist)) // 2)
