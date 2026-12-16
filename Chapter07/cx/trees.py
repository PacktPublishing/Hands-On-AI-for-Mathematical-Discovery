"""All free trees on n vertices, each once, as level sequences.

The algorithm of Wright, Richmond, Odlyzko, and McKay (WROM) visits
the trees in constant average time per tree. Its whole state is the
current level sequence: L[i] is the depth of vertex i in a preorder
walk from the root, so L[0] = 0 and L[1] = 1."""

import numpy as np
from numba import njit


@njit(cache=True)
def first_tree(n):
    """The path, rooted at its center: the first tree of WROM."""
    L = np.empty(n, np.int64)
    k = n // 2 + 1
    for i in range(k):
        L[i] = i
    for i in range(1, (n + 1) // 2):
        L[k + i - 1] = i
    return L


@njit(cache=True)
def next_rooted(L, p):
    """One step of Beyer and Hedetniemi; False after the last."""
    n = L.size
    if p < 0:
        p = n - 1
        while L[p] == 1:
            p -= 1
    if p == 0:
        return False
    q = p - 1
    while L[q] != L[p] - 1:
        q -= 1
    for i in range(p, n):
        L[i] = L[i - p + q]
    return True


@njit(cache=True)
def second_child(L):
    """Index where the second subtree of the root begins."""
    for i in range(2, L.size):
        if L[i] == 1:
            return i
    return L.size


@njit(cache=True)
def is_canonical(L):
    """WROM's test: is this rooted tree the chosen representative
    of its free tree? Compares the first subtree of the root with
    the rest of the tree by height, size, and then
    lexicographically."""
    n, m = L.size, second_child(L)
    left = 0  # height of the first subtree
    for i in range(1, m):
        left = max(left, L[i] - 1)
    rest = 0  # height of the rest
    for i in range(m, n):
        rest = max(rest, L[i])
    if rest != left:
        return rest > left
    if m - 1 != n - m + 1:
        return m - 1 < n - m + 1
    for i in range(m - 1):  # [L[1]-1, ...] against [0, L[m], ...]
        a, b = L[1 + i] - 1, (0 if i == 0 else L[m + i - 1])
        if a != b:
            return a < b
    return True


@njit(cache=True)
def next_tree(L):
    """Turn L into the next canonical level sequence, in place."""
    if is_canonical(L):
        return True
    p = second_child(L) - 1
    old = L[p]
    if not next_rooted(L, p):
        return False
    if old > 2:
        m, n, h = second_child(L), L.size, 0
        for i in range(1, m):
            h = max(h, L[i] - 1)
        for j in range(h + 1):  # end with the path 1, 2, ..., h + 1
            L[n - h - 1 + j] = j + 1
    return True


@njit(cache=True)
def parents(L, par):
    """par[i]: the parent of vertex i (par[0] = -1)."""
    last = np.empty(L.size + 1, np.int64)
    par[0] = -1
    last[0] = 0
    for i in range(1, L.size):
        par[i] = last[L[i] - 1]
        last[L[i]] = i


def trees(n):
    """Yield a copy of the level sequence of every free tree."""
    if n == 1:
        yield np.zeros(1, np.int64)
        return
    L = first_tree(n)
    while next_tree(L):
        yield L.copy()
        if not next_rooted(L, -1):
            return


def edges(L):
    """Edge list (parent, child) of a level sequence."""
    par = np.empty(len(L), np.int64)
    parents(np.asarray(L, np.int64), par)
    return [(int(par[i]), i) for i in range(1, len(L))]
