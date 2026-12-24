import math
import heapq

def construct(n: int):
    """
    Improved two‑level star construction.

    The tree consists of a root (vertex\u202f0).  It has *k* children (the
    “first‑level” vertices).  All remaining vertices are attached as leaves
    to those first‑level vertices, trying to keep the degree of each first‑
    level vertex as balanced as possible.

    *Why this shape?*  It keeps the number of vertices that can belong to a
    maximum matching small (µ = k, because we can match each first‑level
    vertex with one of its leaves, and the backbone edges are never used in
    a maximum matching).  At the same time the degree distribution is
    very even, which reduces the spectral radius λ₁ compared with the
    path‑backbone used in `construct_v1`.

    The optimal size of the first level is approximately the cube‑root of
    *n* (the same analysis as in `construct_v1`).  We evaluate a small
    neighbourhood around that estimate and pick the integer *k* that gives
    the smallest heuristic   f(k) = k + sqrt((n‑k‑1)/k)   (the extra “‑1”
    accounts for the root vertex).

    The construction runs in O(n) time and returns a parent list `p`
    where `p[0] = -1` and for every v>0 we have 0\u202f≤\u202fp[v]\u202f<\u202fv.
    """
    if n == 1:
        return [-1]
    k_cont = (n / 2.0) ** (1.0 / 3.0)
    base = max(1, int(round(k_cont)))
    cand = {max(1, min(n - 1, base + d)) for d in range(-5, 6)}
    best_k, best_score = (None, float('inf'))
    for k in cand:
        leaves = n - 1 - k
        if leaves < 0:
            continue
        lam_est = math.sqrt(leaves / k) if k else 0.0
        mu_est = k
        score = lam_est + mu_est
        if score < best_score:
            best_score, best_k = (score, k)
    k = best_k
    parent = [-1]
    parent.extend([0] * k)
    remaining = n - 1 - k
    if remaining:
        heap = [(0, i) for i in range(1, k + 1)]
        heapq.heapify(heap)
        for _ in range(remaining):
            leaf_cnt, v = heapq.heappop(heap)
            parent.append(v)
            heapq.heappush(heap, (leaf_cnt + 1, v))
    return parent[:n]
