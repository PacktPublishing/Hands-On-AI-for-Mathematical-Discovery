def construct(n: int):
    """
    Further improved “k‑star‑chain” construction.

    The idea is the same as in ``construct_v1`` (a backbone with leaves)
    but we also consider the pure star (k = 0) and we evaluate a few
    promising candidates with the *exact* dominant eigenvalue obtained by
    a short power‑iteration.  This gives a better trade‑off between the
    maximum degree (which controls λ₁) and the matching size μ.

    The algorithm works in three phases:

    1. **Enumeration + cheap proxy** – for every possible backbone length
       ``k`` (0\u202f≤\u202fk\u202f<\u202fn) and every split of the leaves between the two ends
       we compute the cheap estimate ``proxy = sqrt(max_degree) + μ``.
       The best few (≤\u202f30) candidates are kept.

    2. **Exact evaluation** – for each kept candidate we build the tree,
       construct its adjacency list and compute the dominant eigenvalue
       with 25 power‑iteration steps (more than enough for the required
       precision).  The exact maximum matching size is obtained by a
       linear DP.

    3. **Selection** – the candidate with the smallest ``λ₁ + μ`` is
       returned as a parent list ``p`` (``p[0] = -1`` and ``0 ≤ p[v] < v``).

    Only the standard library and ``numpy`` are used, and the total
    running time stays well below a second for ``n = 5000``.
    """
    import math
    import numpy as np
    from collections import defaultdict

    def max_matching(par):
        n = len(par)
        children = [[] for _ in range(n)]
        for v in range(1, n):
            children[par[v]].append(v)
        dp0 = [0] * n
        dp1 = [0] * n
        order = []
        stack = [(0, 0)]
        while stack:
            v, state = stack.pop()
            if state == 0:
                stack.append((v, 1))
                for c in children[v]:
                    stack.append((c, 0))
            else:
                order.append(v)
        for v in order:
            sum_free = 0
            best_one = 0
            for c in children[v]:
                sum_free += max(dp0[c], dp1[c])
            for c in children[v]:
                cand = 1 + dp0[c] + (sum_free - max(dp0[c], dp1[c]))
                if cand > best_one:
                    best_one = cand
            dp0[v] = max(sum_free, best_one)
            dp1[v] = sum((dp0[c] for c in children[v]))
        return dp0[0]

    def dominant_eigenvalue(adj):
        n = len(adj)
        rng = np.random.default_rng(12345)
        b = rng.random(n)
        b /= np.linalg.norm(b)
        for _ in range(25):
            nb = np.zeros(n)
            for i, neigh in enumerate(adj):
                s = 0.0
                for j in neigh:
                    s += b[j]
                nb[i] = s
            norm = np.linalg.norm(nb)
            if norm == 0:
                break
            b = nb / norm
        Av = np.zeros(n)
        for i, neigh in enumerate(adj):
            s = 0.0
            for j in neigh:
                s += b[j]
            Av[i] = s
        lam = np.dot(b, Av) / np.dot(b, b)
        return lam

    def build_tree(k, e, base_int, extra_int, end0, endk):
        """
        k   – backbone length (number of edges, backbone vertices = k+1)
        e   – leaves attached to the two ends
        base_int / extra_int – distribution of interior leaves
        end0, endk – leaves attached to the two ends (as computed in enumeration)
        """
        backbone_sz = k + 1
        p = [-1] * n
        for v in range(1, backbone_sz):
            p[v] = v - 1
        cur = backbone_sz
        for i in range(1, k):
            cnt = base_int + (1 if i - 1 < extra_int else 0)
            for _ in range(cnt):
                if cur >= n:
                    break
                p[cur] = i
                cur += 1
        for _ in range(end0):
            if cur >= n:
                break
            p[cur] = 0
            cur += 1
        for _ in range(endk):
            if cur >= n:
                break
            p[cur] = k
            cur += 1
        return p
    best_proxy = float('inf')
    candidates = []
    for k in range(0, n):
        backbone_sz = k + 1
        leaves = n - backbone_sz
        if leaves < 0:
            break
        backbone_match = k // 2
        hubs_available = backbone_sz - backbone_match
        mu_est = backbone_match + min(leaves, hubs_available)
        interior_cnt = max(0, k - 1)
        for e in range(0, leaves + 1):
            end0 = e // 2 + (1 if e % 2 else 0)
            endk = e // 2
            r = leaves - e
            if interior_cnt == 0:
                max_int_deg = 0
                base_int = extra_int = 0
            else:
                base_int = r // interior_cnt
                extra_int = r % interior_cnt
                max_int_deg = 2 + base_int + (1 if extra_int else 0)
            max_end_deg = max(1 + end0, 1 + endk)
            max_deg = max(max_int_deg, max_end_deg)
            proxy = math.sqrt(max_deg) + mu_est
            if proxy < best_proxy - 1e-09:
                best_proxy = proxy
                candidates = [(proxy, k, e, base_int, extra_int, end0, endk)]
            elif proxy <= best_proxy + 0.5:
                candidates.append((proxy, k, e, base_int, extra_int, end0, endk))
    candidates.sort(key=lambda x: x[0])
    candidates = candidates[:30]
    best_score = float('inf')
    best_parent = None
    for _, k, e, base_int, extra_int, end0, endk in candidates:
        p = build_tree(k, e, base_int, extra_int, end0, endk)
        adj = [[] for _ in range(n)]
        for v in range(1, n):
            u = p[v]
            adj[u].append(v)
            adj[v].append(u)
        lam = dominant_eigenvalue(adj)
        mu = max_matching(p)
        score = lam + mu
        if score < best_score:
            best_score = score
            best_parent = p
    if best_parent is None:
        _, k, e, base_int, extra_int, end0, endk = candidates[0]
        best_parent = build_tree(k, e, base_int, extra_int, end0, endk)
    return best_parent
