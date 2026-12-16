"""Chains of stars, the trees D(a, b, ...) of Chapter 6: stars
with a, b, ... leaves whose centers are joined in a row, each pair
through one extra vertex. The centers cover every edge and each
center can be matched to a leaf, so the matching number is the
number of stars.

In the Perron vector, a leaf carries x_c / lambda and a link vertex
(x_c + x_c') / lambda, where x_c are the values at the centers.
Substituting both into the eigenvalue equations of the centers
leaves a k x k problem for t = lambda^2: t is the largest
eigenvalue of the tridiagonal matrix with diagonal a_i + l_i (l_i
links at center i) and ones beside the diagonal."""

import numpy as np


def order(leaves):
    k = len(leaves)
    return sum(leaves) + k + (k - 1)


def links(k):
    return [min(i, 1) + min(k - 1 - i, 1) for i in range(k)]


def lambda1(leaves):
    k = len(leaves)
    T = np.diag([a + l for a, l in zip(leaves, links(k))]) * 1.0
    T += np.eye(k, k=1) + np.eye(k, k=-1)
    return float(np.sqrt(np.linalg.eigvalsh(T)[-1]))


def spread(n, k):
    """Leaves for k stars on n vertices that make the vector of ones
    as close as possible to an eigenvector of the matrix above: two
    leaves more at each end than inside, the rest to the ends first,
    then inwards."""
    if k == 1:
        return [n - 1]
    extra = [2] + [0] * (k - 2) + [2]
    q, r = divmod(n - 2 * k + 1 - 4, k)
    leaves = [q + e for e in extra]
    for j in range(r):
        leaves[j // 2 if j % 2 == 0 else k - 1 - j // 2] += 1
    return leaves


def best_chain(n):
    """The smallest value of lambda_1 + mu over the chains
    spread(n, k) with k near (n/4)^(1/3), and the best leaves."""
    k0 = round((n / 4) ** (1 / 3))
    best = None
    for k in range(max(1, k0 - 3), k0 + 4):
        leaves = spread(n, k)
        if min(leaves) < 1:
            continue
        value = lambda1(leaves) + k
        if best is None or value < best[0]:
            best = (value, leaves)
    return best


def lower_bound(n):
    """lambda_1 + mu >= 3 ((n - 1)/4)^(1/3) for every tree, from
    lambda_1 >= sqrt(Delta) and mu * Delta >= n - 1."""
    return 3 * ((n - 1) / 4) ** (1 / 3)


def broom_counterexamples(n):
    """The double brooms D(a, b), a >= b >= 1, a + b = n - 3, with
    lambda_1 + mu < sqrt(n - 1) + 1. With lambda_1^2 from the
    relation t^2 - (a + b + 2) t + ab + a + b = 0 and d = a - b,
    this is sqrt(d^2 + 4) < n + 1 - 4 sqrt(n - 1), in integers."""
    out = []
    if (n + 1) ** 2 <= 16 * (n - 1):  # right-hand side <= 0
        return out
    for b in range(1, (n - 3) // 2 + 1):
        a = n - 3 - b
        R = (n + 1) ** 2 + 16 * (n - 1) - (a - b) ** 2 - 4
        if R > 0 and 64 * (n + 1) ** 2 * (n - 1) < R * R:
            out.append((a, b))
    return out
