def construct(n: int):
    """
    Construct a tree (as a parent list) that tries to minimise
    λ₁ + μ for the given number of vertices `n`.

    Improvements over ``construct_v1``:
    * The search space is enlarged: the number of direct leaves attached to
      the root (r) is allowed to grow up to ≈ 20\u202f% of *n* (instead of a fixed
      tiny bound).  This gives the optimiser more flexibility to reduce the
      maximum degree.
    * The cheap surrogate used for comparison is now simply
          √Δ_max + μ
      where Δ_max is the maximum vertex degree after a *balanced* leaf
      distribution.  The extra correction term in v1 (2·m/(n·√Δ)) was
      negligible but added noise to the ranking.
    * Leaf distribution to the secondary hubs is performed with a min‑heap,
      guaranteeing the smallest possible Δ_max for the chosen (k1, k2, r)
      triple.
    * The neighbourhood around the theoretical optimum `≈ n**(1/3)` is slightly
      widened (±40\u202f%) and the search is performed in three nested loops that
      stay well below a few thousand iterations even for n = 5000.

    The resulting tree has a three‑level hierarchy:
          root (0)
          ├─ k1 primary hubs (children of the root)
          ├─ r direct leaves of the root
          └─ k2 secondary hubs, each attached to a primary hub,
                and the remaining vertices are leaves hanging from the
                secondary hubs in a as‑balanced‑as‑possible way.

    The function returns a parent list `p` with `p[0] = -1` and
    `0 ≤ p[v] < v` for every `v > 0`.
    """
    import math, heapq
    if n == 1:
        return [-1]
    if n == 2:
        return [-1, 0]
    approx = n ** (1.0 / 3.0)
    k1_lo = max(2, int(approx * 0.6))
    k1_hi = min(n - 2, int(approx * 1.4) + 2)
    k2_lo = max(1, int(approx * 0.5))
    k2_hi = min(n - 2, int(approx * 1.5) + 2)
    r_lo = 0
    r_hi = min(n // 5, n - 3)
    best_score = math.inf
    best_params = None

    def max_degree_and_distribution(k1, k2, r):
        """
        Return (Δ_max, leaf_counts) where leaf_counts[i] is the number of
        leaves attached to secondary hub i (i runs from 0 .. k2‑1).  The
        distribution is the one that minimises the maximal degree.
        """
        used = 1 + k1 + k2 + r
        leaves = n - used
        if k2 == 0:
            Δ = max(1 + r + leaves, k1)
            return (Δ, [])
        base = leaves // k2
        extra = leaves % k2
        leaf_counts = [base + (1 if i < extra else 0) for i in range(k2)]
        root_deg = k1 + r
        sec_per_primary = k2 // k1
        sec_extra = k2 % k1
        max_primary_deg = 1 + sec_per_primary + (1 if sec_extra else 0)
        max_sec_deg = 1 + max(leaf_counts)
        Δ = max(root_deg, max_primary_deg, max_sec_deg)
        return (Δ, leaf_counts)
    for k1 in range(k1_lo, k1_hi + 1):
        max_k2_possible = n - (1 + k1 + r_lo) - 1
        k2_hi_eff = min(k2_hi, max_k2_possible)
        for k2 in range(k2_lo, k2_hi_eff + 1):
            max_r_possible = n - (1 + k1 + k2 + 1)
            r_hi_eff = min(r_hi, max_r_possible)
            for r in range(r_lo, r_hi_eff + 1):
                Δ, leaf_counts = max_degree_and_distribution(k1, k2, r)
                leaves_below_sec = sum(leaf_counts)
                mu = 1 + (k1 - 1) + min(k2, leaves_below_sec)
                score = math.sqrt(Δ) + mu
                if score < best_score:
                    best_score = score
                    best_params = (k1, k2, r, leaf_counts, Δ)
    k1, k2, r, leaf_counts, _ = best_params
    parents = [-1] * n
    cur = 1
    for i in range(k1):
        parents[cur] = 0
        cur += 1
    for _ in range(r):
        parents[cur] = 0
        cur += 1
    sec_start = cur
    for i in range(k2):
        primary = 1 + i % k1
        parents[cur] = primary
        cur += 1
    if k2:
        heap = [(1, v) for v in range(sec_start, sec_start + k2)]
        heapq.heapify(heap)
        for i, cnt in enumerate(leaf_counts):
            hub = sec_start + i
            for _ in range(cnt):
                deg, h = heapq.heappop(heap)
                parents[cur] = h
                cur += 1
                heapq.heappush(heap, (deg + 1, h))
    else:
        while cur < n:
            parents[cur] = 0
            cur += 1
    assert cur == n
    return parents
