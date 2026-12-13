"""Three ways to look for a counterexample: all small graphs,
random graphs and trees, and Wagner's cross-entropy loop."""

import math
from collections import Counter

import networkx as nx
import numpy as np

from .kernel import matching_and_degree
from .wagner import TOL, in_domain, score, verdict


def all_small_graphs(n_max=7):
    """Verdicts for every connected graph with 3..n_max vertices
    (the graph atlas holds all graphs up to 7 vertices)."""
    tally = {}
    for G in nx.graph_atlas_g():
        n = G.number_of_nodes()
        if 3 <= n <= n_max and in_domain(G):
            tally.setdefault(n, Counter())[verdict(G)] += 1
    return tally


def random_graphs(n, p, samples, seed):
    """Best score among connected G(n, p) samples."""
    rng = np.random.default_rng(seed)
    best, connected = math.inf, 0
    for _ in range(samples):
        G = nx.gnp_random_graph(n, p, seed=int(rng.integers(2**63)))
        if nx.is_connected(G):
            connected += 1
            best = min(best, score(G))
    return connected, best


def random_trees(n, samples, seed):
    """Best score among uniformly random labeled trees."""
    rng = np.random.default_rng(seed)
    return min(score(nx.random_labeled_tree(
        n, seed=int(rng.integers(2**63)))) for _ in range(samples))


def tree_scores(par):
    """Scores of a batch of trees given as parent arrays."""
    N, n = par.shape
    A = np.zeros((N, n, n))
    rows = np.arange(N)
    for i in range(1, n):
        A[rows, i, par[:, i]] = A[rows, par[:, i], i] = 1
    lam = np.linalg.eigvalsh(A)[:, -1]
    matched, deg = np.empty(n, np.bool_), np.empty(n, np.int64)
    mu = [matching_and_degree(p, matched, deg)[0] for p in par]
    return lam + np.array(mu) - math.sqrt(n - 1) - 1


def cem(n, seed, samples=1000, elite=0.1, alpha=0.1, steps=300):
    """Wagner's loop with a table in place of his neural network:
    vertex i > 0 draws its parent from its own distribution over
    0..i-1, and the best tenth of each generation pulls every
    distribution toward its own choices. Returns the step at which
    a counterexample appeared (or None), the best tree, and its
    score."""
    rng = np.random.default_rng(seed)
    P = [np.full(i, 1 / i) for i in range(1, n)]
    keep = int(samples * elite)
    for step in range(steps):
        par = np.zeros((samples, n), np.int64)
        par[:, 0] = -1
        for i in range(1, n):
            par[:, i] = rng.choice(i, size=samples, p=P[i - 1])
        s = tree_scores(par)
        best = np.argsort(s)[:keep]
        if s[best[0]] < -TOL:
            return step, par[best[0]], s[best[0]]
        for i in range(1, n):
            f = np.bincount(par[best, i], minlength=i) / keep
            P[i - 1] = alpha * f + (1 - alpha) * P[i - 1]
    return None, par[best[0]], s[best[0]]
