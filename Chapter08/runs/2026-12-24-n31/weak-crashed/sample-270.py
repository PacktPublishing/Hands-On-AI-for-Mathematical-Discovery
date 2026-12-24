def construct(n: int):
    """
    Improved “k‑star‑chain” construction.

    The tree is a simple path (the *backbone*) of length k+1 with the
    remaining vertices attached as leaves.  For every possible backbone
    length k we compute a cheap but tighter proxy for the objective

        f(k) = λ₁ + μ

    where

        λ₁  – dominant eigenvalue of the adjacency matrix.
               For a tree it is well‑approximated by √Δ,
               Δ being the maximum degree of the tree.

        μ   – size of a maximum matching.
               The optimal matching always uses the ⌊k/2⌋ edges inside the
               backbone and then matches as many leaves as possible to the
               still‑unmatched backbone vertices:

                     μ(k) = ⌊k/2⌋ + min(L, (k+1) - ⌊k/2⌋)

               with  L = n − (k+1)  the number of leaves.

    The new ingredient compared with *construct_v1* is a more careful
    distribution of the leaves.  Interior backbone vertices already have
    degree 2, the two ends have degree 1.  Adding a leaf to an end therefore
    raises its degree less than adding it to an interior vertex.
    For a fixed k we therefore try every possible number `e` of leaves
    that are attached to the two ends (0\xa0≤\xa0e\xa0≤\xa0min(L, 2·⌈L/2⌉)).  The
    remaining `r = L‑e` leaves are spread as evenly as possible over the
    interior vertices (k‑1 of them, unless k≤1).  From this we obtain the
    true maximum degree Δ(k,e) and the corresponding estimate
    √Δ(k,e).  The pair (k,e) that minimises √Δ(k,e)+μ(k) is selected,
    and the tree is built accordingly.

    The function returns a parent list `p` where `p[0] = -1` and
    `0 ≤ p[v] < v` for every `v > 0`, as required.
    """
    import math
    if n == 1:
        return [-1]
    if n == 2:
        return [-1, 0]
    best_cost = float('inf')
    best_k = None
    best_e = None
    best_dist = None
    for k in range(1, n):
        backbone_sz = k + 1
        leaves = n - backbone_sz
        if leaves < 0:
            break
        backbone_match = k // 2
        hubs_available = backbone_sz - backbone_match
        leaf_match = min(leaves, hubs_available)
        mu = backbone_match + leaf_match
        interior_cnt = max(0, k - 1)
        for e in range(0, leaves + 1):
            base_end = e // 2
            extra_end = e % 2
            r = leaves - e
            if interior_cnt == 0:
                max_int_deg = 0
                base_int = extra_int = 0
            else:
                base_int = r // interior_cnt
                extra_int = r % interior_cnt
                max_int_deg = 2 + base_int + (1 if extra_int else 0)
            max_end_deg = 1 + base_end + (1 if extra_end else 0)
            max_deg = max(max_int_deg, max_end_deg)
            lambda_est = math.sqrt(max_deg)
            cost = lambda_est + mu
            if cost < best_cost:
                best_cost = cost
                best_k = k
                best_e = e
                best_dist = (base_int, extra_int, base_end, extra_end)
    k = best_k
    e = best_e
    base_int, extra_int, base_end, extra_end = best_dist
    backbone_sz = k + 1
    p = [-1] * n
    for v in range(1, backbone_sz):
        p[v] = v - 1
    cur = backbone_sz
    interior_cnt = max(0, k - 1)
    for i in range(1, k):
        cnt = base_int + (1 if i - 1 < extra_int else 0)
        for _ in range(cnt):
            if cur >= n:
                break
            p[cur] = i
            cur += 1
    cnt0 = base_end + (1 if extra_end > 0 else 0)
    for _ in range(cnt0):
        if cur >= n:
            break
        p[cur] = 0
        cur += 1
    cntk = base_end
    for _ in range(cntk):
        if cur >= n:
            break
        p[cur] = k
        cur += 1
    return p
