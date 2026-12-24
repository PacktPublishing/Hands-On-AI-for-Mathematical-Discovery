def construct(n):
    """A chain of k stars, centers joined through one vertex each,
    with two more leaves at each end star (Chapter 7), and k near
    (n/4)^(1/3)."""
    k = max(1, round((n / 4) ** (1 / 3)))
    if k == 1:
        return [-1] + [0] * (n - 1)
    extra = [2] + [0] * (k - 2) + [2]
    q, r = divmod(n - 2 * k + 1 - 4, k)
    leaves = [q + e + (i < r) for i, e in enumerate(extra)]
    p = [-1]
    for i, a in enumerate(leaves):
        center = len(p) - 1
        p += [center] * a
        if i < k - 1:
            p.append(center)          # the link vertex
            p.append(len(p) - 1)      # the next center
    return p
