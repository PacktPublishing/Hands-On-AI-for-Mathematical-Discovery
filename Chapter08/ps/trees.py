"""Trees as parent lists, and the two numbers that the search
minimizes. A parent list p describes a tree on n vertices if p[0] is
-1 and 0 <= p[v] < v for every other vertex: each vertex hangs from
an earlier one, so the graph is connected and has n - 1 edges."""

import math

import numpy as np
import scipy.sparse as sps
from scipy.sparse.linalg import eigsh


def is_tree(p, n):
    """True if p is the parent list of a tree on n vertices."""
    if len(p) != n or n < 2 or p[0] != -1:
        return False
    return all(type(p[v]) is int and 0 <= p[v] < v
               for v in range(1, n))


def adjacency(p):
    """Sparse adjacency matrix of the graph whose edges join each
    v with p[v] >= 0."""
    n = len(p)
    child = np.array([v for v in range(n) if p[v] >= 0])
    parent = np.array([p[v] for v in child], dtype=int)
    rows = np.concatenate([child, parent])
    cols = np.concatenate([parent, child])
    return sps.csr_matrix((np.ones(len(rows)), (rows, cols)),
                          shape=(n, n))


def lambda1(p):
    """Largest adjacency eigenvalue. Lanczos starts from the vector
    of ones, which is not orthogonal to the positive Perron vector,
    so the run is deterministic and finds the right eigenvalue."""
    A = adjacency(p)
    if A.nnz == 0:
        return 0.0
    if len(p) <= 64:
        return float(np.linalg.eigvalsh(A.toarray())[-1])
    v0 = np.ones(len(p))
    return float(eigsh(A, k=1, which="LA", v0=v0, tol=0,
                       return_eigenvectors=False)[0])


def matching_number(p):
    """Size of a maximum matching of the graph with edges v - p[v],
    p[v] >= 0: match a vertex to its parent whenever both are still
    free, children before parents. Greedy is optimal on forests."""
    free = [True] * len(p)
    mu = 0
    for v in range(len(p) - 1, -1, -1):
        u = p[v]
        if u >= 0 and free[v] and free[u]:
            free[v] = free[u] = False
            mu += 1
    return mu


def lower_bound(n):
    """lambda_1 + mu >= 3 ((n - 1)/4)^(1/3) for every tree on n
    vertices, from lambda_1 >= sqrt(Delta) and mu * Delta >= n - 1
    (Chapter 7)."""
    return 3 * ((n - 1) / 4) ** (1 / 3)


def ratio(p):
    """lower_bound(n) / (lambda_1 + mu): 1 would be optimal."""
    return lower_bound(len(p)) / (lambda1(p) + matching_number(p))


def star(n):
    return [-1] + [0] * (n - 1)


def sqrt_bound(n):
    """sqrt(n - 1) + 1, the value of the star."""
    return math.sqrt(n - 1) + 1
