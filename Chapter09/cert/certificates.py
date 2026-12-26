"""Producers of certificates for lambda_1 + mu of a tree given as a
parent list (p[0] = -1, 0 <= p[v] < v). They may use any method;
the checkers in cert.check decide whether a certificate proves the
claim."""

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import eigsh

from cert.check import check_matching, collatz_wielandt


def perron_vector(par):
    """Producer: lambda_1 and its eigenvector from Lanczos, in
    floating point. Neither number is trusted."""
    n = len(par)
    rows, cols = np.arange(1, n), np.array(par[1:])
    A = sp.coo_matrix((np.ones(n - 1), (rows, cols)), (n, n))
    A = (A + A.T).tocsr()
    if n <= 64:
        w, V = np.linalg.eigh(A.toarray())
        return float(w[-1]), np.abs(V[:, -1])
    w, V = eigsh(A, k=1, which="LA", v0=np.ones(n), tol=0)
    return float(w[0]), np.abs(V[:, 0])


def matching_certificate(par):
    """Producer: a maximum matching and a vertex cover of the same
    size. Children come before parents; when a vertex and its
    parent are both free, the edge joins the matching and the
    parent joins the cover."""
    taken = [False] * len(par)
    matching, cover = [], []
    for v in range(len(par) - 1, 0, -1):
        p = par[v]
        if not taken[v] and not taken[p]:
            taken[v] = taken[p] = True
            matching.append((v, p))
            cover.append(p)
    return matching, cover


def certify(par):
    """lambda_1 + mu as a ball that provably contains it."""
    if par[0] != -1 or any(not 0 <= par[v] < v
                           for v in range(1, len(par))):
        raise ValueError("not a parent list of a tree")
    _, x = perron_vector(par)
    lo, hi = collatz_wielandt(par, x)
    mu = check_matching(par, *matching_certificate(par))
    return lo.union(hi) + mu
