"""Intervals that provably contain an eigenvalue of an ellipsoid
with rational semi-axes, in rational arithmetic from end to end.

If u vanishes on the boundary, some eigenvalue lies within
|-Laplace u - lam u| / |u| of any number lam. For a polynomial u
with rational coefficients, the squares of both norms are rational
up to a common factor.
Polynomials are dictionaries from exponents to coefficients, on the
unit ball, as in galerkin.py; no other code is shared."""

import math
from fractions import Fraction
from functools import lru_cache
from itertools import product

from flint import arb_mat, ctx, fmpq


def odd_factorial(n):
    return math.prod(range(n, 0, -2))


@lru_cache(maxsize=None)
def moment(i, j, k):
    """The mean of x^i y^j z^k over the unit ball."""
    if i % 2 or j % 2 or k % 2:
        return fmpq(0)
    top = 3 * math.prod(odd_factorial(n - 1) for n in (i, j, k))
    return fmpq(top, odd_factorial(i + j + k + 3))


def mean(p, q):
    """The mean of the product of two polynomials."""
    return sum((s * t * moment(a + d, b + e, c + f)
                for (a, b, c), s in p.items()
                for (d, e, f), t in q.items()), fmpq(0))


def minus_laplace(p, axes):
    """-Laplace u on the ellipsoid, in coordinates of the ball."""
    out = {}
    for e, s in p.items():
        for i in range(3):
            if e[i] > 1:
                f = e[:i] + (e[i] - 2,) + e[i + 1:]
                out[f] = (out.get(f, fmpq(0))
                          - s * e[i] * (e[i] - 1) / axes[i]**2)
    return out


def combine(coefficients, polynomials):
    out = {}
    for c, p in zip(coefficients, polynomials):
        for e, s in p.items():
            out[e] = out.get(e, fmpq(0)) + c * s
    return out


def enclose(u, axes):
    """(lam, r): an eigenvalue lies in [lam - r, lam + r]. This is
    the part that has to be right."""
    Lu, size = minus_laplace(u, axes), mean(u, u)
    lam = mean(Lu, u) / size
    square = mean(Lu, Lu) / size - lam**2  # of the residual
    ratio = Fraction(int(square.p), int(square.q))
    return lam, Fraction(math.isqrt(
        ratio.numerator * 10**80 // ratio.denominator) + 1, 10**40)


def candidate(axes, odd, near, degree):
    """A polynomial close to the eigenfunction with an eigenvalue
    close to `near`, by inverse iteration. It needs no proof."""
    basis = []
    for e in product(range(degree // 2 + 1), repeat=3):
        x = tuple(2 * i + o for i, o in zip(e, odd))
        if sum(x) <= degree:
            u = {x: fmpq(1)}  # times 1 - x^2 - y^2 - z^2
            for i in range(3):
                u[x[:i] + (x[i] + 2,) + x[i + 1:]] = fmpq(-1)
            basis.append(u)
    ctx.prec = 600
    images = [minus_laplace(u, axes) for u in basis]
    n, shift = len(basis), fmpq(round(near * 10**6), 10**6)
    M = [[mean(u, v) for v in basis] for u in basis]
    A = [[mean(w, v) for v in basis] for w in images]
    H = arb_mat(n, n, [A[i][j] - shift * M[i][j]
                       for i in range(n) for j in range(n)])
    M = arb_mat(n, n, [x for row in M for x in row])
    v = arb_mat(n, 1, [1] * n)
    for _ in range(4):
        v = H.solve(M * v)
        largest = max((abs(v[i, 0]) for i in range(n)), key=float)
        v = v * (1 / largest)
    exact = [fmpq((v[i, 0] * 10**60).mid().floor().unique_fmpz(),
                  10**60) for i in range(n)]
    return combine(exact, basis)
