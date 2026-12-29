"""Constants from theorems that the data can be checked against."""

import mpmath as mp
import numpy as np

from arith.fields import pari


def bst_constant(top=10**6):
    """The c in mean |Cl(3)| = 4/3 - c D^(-1/6) for real quadratic
    fields, from the second-order term of Bhargava, Shankar, and
    Tsimerman: sum over 0 < D < X of |Cl(3)| = 4/3 #{D < X}
    + K X^(5/6) + ..., with 3/pi^2 fields per unit of D."""
    p = np.array([int(q) for q in pari.primes([2, top])], float)
    terms = np.log1p(-(p**(1 / 3) + 1) / (p * (p + 1)))
    euler = np.exp(terms.sum())
    K = 8 * mp.zeta(1 / 3) / (5 * mp.gamma(2 / 3) ** 3) * euler
    return float(-K * 5 / 6 * mp.pi**2 / 3)
