"""The tree test in exact arithmetic: numbers a + b*sqrt(d) with
rational a and b, and the full algorithm of Jacobs and Trevisan,
including the rule for zeros that the floating-point kernel
skips."""

from fractions import Fraction
from math import isqrt


class Surd:
    """a + b*sqrt(d) for a fixed integer d >= 0."""

    def __init__(self, a, b=0, d=0):
        a, b = Fraction(a), Fraction(b)
        r = isqrt(d)
        if r * r == d:  # sqrt(d) is rational
            a, b = a + b * r, Fraction(0)
        self.a, self.b, self.d = a, b, d

    def __sub__(self, other):
        return Surd(self.a - other.a, self.b - other.b, self.d)

    def inverse(self):
        norm = self.a * self.a - self.b * self.b * self.d
        return Surd(self.a / norm, -self.b / norm, self.d)

    def sign(self):
        sa = (self.a > 0) - (self.a < 0)
        sb = (self.b > 0) - (self.b < 0)
        if sb == 0 or sa == sb:
            return sb if sa == 0 else sa
        if sa == 0:
            return sb
        c = self.a * self.a - self.b * self.b * self.d
        return sa if c > 0 else sb


def eigen_counts(par, x):
    """Numbers of eigenvalues of the tree above, at, and below x
    (Jacobs and Trevisan, with exact arithmetic)."""
    n = len(par)
    a = [Surd(-x.a, -x.b, x.d) for _ in range(n)]
    zero_child = [None] * n
    for v in range(n - 1, -1, -1):  # children before parents
        if zero_child[v] is not None:  # the rule for zeros
            a[v], a[zero_child[v]] = Surd(Fraction(-1, 2)), Surd(2)
            continue  # and v is cut off from its parent
        p = par[v]
        if p < 0:
            continue
        if a[v].sign() == 0:
            zero_child[p] = v
        else:
            a[p] = a[p] - a[v].inverse()
    signs = [s.sign() for s in a]
    return signs.count(1), signs.count(0), signs.count(-1)


def decide(par, mu):
    """Exact verdict for a tree with matching number mu."""
    n = len(par)
    t = Surd(1 - mu, 1, n - 1)  # sqrt(n - 1) + 1 - mu
    above, at, _ = eigen_counts(par, t)
    if above:
        return "holds"
    return "holds with equality" if at else "counterexample"
