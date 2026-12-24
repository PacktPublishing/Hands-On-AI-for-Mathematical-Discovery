def construct(n: int):
    """
    Improved “≈k‑hub‑broom” tree (v2).

    The construction follows the idea of the previous versions:
    a short backbone of length 2·k‑1 whose even‑indexed vertices are
    “hubs”.  The remaining vertices are attached round‑robin to the hubs,
    keeping each hub degree roughly n/k.  The maximum eigenvalue of the
    adjacency matrix of a tree is bounded by √Δ where Δ is the maximum
    degree, so λ₁ ≈ sqrt(n/k).  The maximum matching size μ is essentially
    the number of hubs, but we can increase it a little by attaching a
    few extra leaves to the extreme hubs (and optionally a central hub)
    – each such leaf adds 1 to μ while increasing Δ by at most 1.

    Hence we minimise the approximate objective

        f(k) = sqrt(n/k) + k + extra

    where *extra* is the number of guaranteed extra matching edges.
    We search a small integer neighbourhood around the theoretical
    optimum k* = (0.5·√n)^{2/3} and pick the best integer.

    The returned list obeys the required format:
        * p[0] == -1
        * for every v > 0, 0 ≤ p[v] < v
    """
    import math
    if n <= 1:
        return [-1]
    if n <= 5:
        return [-1] + list(range(1, n))
    k_star = (0.5 * math.sqrt(n)) ** (2.0 / 3.0)
    k_center = max(2, int(round(k_star)))
    k_low = max(2, k_center - 20)
    k_high = min((n + 1) // 2, k_center + 20)
    best_k = k_center
    best_val = float('inf')
    for cand in range(k_low, k_high + 1):
        approx_deg = n / cand + 2
        val = math.sqrt(approx_deg) + cand + 2
        if val < best_val:
            best_val = val
            best_k = cand
    k = best_k
    backbone_len = 2 * k - 1
    p = [-1]
    for v in range(1, backbone_len):
        p.append(v - 1)
    extra_leaves = []
    extra_leaves.append(0)
    far_hub = backbone_len - 1 if (backbone_len - 1) % 2 == 0 else backbone_len - 2
    extra_leaves.append(far_hub)
    middle_idx = k // 2 * 2
    middle_hub = middle_idx
    if n > len(p) + len(extra_leaves) + 1:
        extra_leaves.append(middle_hub)
    for parent in extra_leaves:
        p.append(parent)
    hubs = list(range(0, backbone_len, 2))
    used = len(p)
    remaining = n - used
    for i in range(remaining):
        parent = hubs[i % k]
        p.append(parent)
    assert len(p) == n
    assert p[0] == -1
    for v in range(1, n):
        assert 0 <= p[v] < v
    return p
