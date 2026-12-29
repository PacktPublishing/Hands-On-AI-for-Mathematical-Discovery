"""Quadratic fields: class groups from PARI, and the local data
that a model sees."""

import numpy as np
from cypari2 import Pari

pari = Pari(size=64 * 2**20, sizemax=2**31)
PRIMES = [int(p) for p in pari.primes(168)]  # the primes below 1000


def squarefree(lo, hi):
    """free[i] says whether lo + i is squarefree (0 < lo < hi)."""
    free = np.ones(hi - lo, bool)
    for p in pari.primes([2, int(hi**0.5) + 1]):
        q = int(p)**2
        free[-lo % q::q] = False
    return free


def fundamental(lo, hi, sign=1):
    """The fundamental discriminants D with lo <= |D| < hi and the
    given sign, in increasing order of |D|."""
    n = np.arange(max(lo, 3), hi)
    free = squarefree(max(lo, 3), hi)
    m = n // 4
    quarter = np.zeros(len(n), bool)
    four = n % 4 == 0
    sub = squarefree(max(1, m[four].min()), m[four].max() + 1) \
        if four.any() else None
    if sub is not None:
        quarter[four] = sub[m[four] - max(1, m[four].min())]
    odd = 1 if sign > 0 else 3       # D = 1 mod 4
    even = (2, 3) if sign > 0 else (1, 2)  # D/4 = 2, 3 mod 4
    keep = (n % 4 == odd) & free \
        | four & np.isin(m % 4, even) & quarter
    return sign * n[keep]


def class_group(D):
    """h, the 3-rank of the class group, and the regulator (0 for
    D < 0). PARI assumes the generalized Riemann hypothesis here."""
    h, cyc, _, R = pari.quadclassunit(int(D))[:4]
    rank3 = sum(int(c) % 3 == 0 for c in cyc)
    return int(h), rank3, float(R) if D > 0 else 0.0


def ramified(D):
    """The primes that divide D, in increasing order."""
    return [int(p) for p in pari.factor(abs(int(D)))[0]]


def chi(D, p):
    """The Kronecker symbol (D/p) for an array of discriminants."""
    D = np.asarray(D, np.int64)
    if p == 2:
        return np.where(D % 2 == 0, 0, np.where(D % 8 == 1, 1, -1))
    square = np.full(p, -1, np.int8)
    square[np.arange(1, p)**2 % p] = 1
    square[0] = 0
    return square[D % p]


def coefficients(D, primes=PRIMES):
    """a_p = 1 + (D/p) for every field and prime: 0 if p is inert,
    1 if it ramifies, 2 if it splits."""
    return np.stack([1 + chi(D, p) for p in primes], axis=1) \
        .astype(np.int8)
