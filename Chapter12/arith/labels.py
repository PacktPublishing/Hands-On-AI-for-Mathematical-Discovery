"""Independent checks of the labels: PARI's class numbers assume the
GRH, Cremona's ranks come from other programs."""

import numpy as np

from arith.fields import pari


def certified(D):
    """PARI's check of the class group of Q(sqrt(D)), without
    the GRH."""
    x = pari("x")
    poly = x**2 - x - (D - 1) // 4 if D % 4 == 1 else x**2 - D // 4
    return int(pari.bnfcertify(pari.bnfinit(poly, 1))) == 1


def forms(D):
    """The number of reduced primitive forms (a, b, c) with
    b^2 - 4ac = D < 0, which is h for D < -4."""
    count = 0
    for a in range(1, int((-D / 3) ** 0.5) + 1):
        b = np.arange(-a + 1, a + 1)
        b = b[(b - D) % 2 == 0]
        top = b * b - D
        fits = top % (4 * a) == 0
        b, c = b[fits], top[fits] // (4 * a)
        ok = (c >= a) & ~((c == a) & (b < 0))
        g = np.gcd(np.gcd(a, b[ok]), c[ok])
        count += int((g == 1).sum())
    return count
