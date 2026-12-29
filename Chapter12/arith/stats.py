"""Statistical helpers shared by the examples and the check."""

import numpy as np
from scipy.stats import chi2

from arith.fields import chi


def balanced(D, h, classes=(1, 3), width=100_000, seed=0):
    """Indices with as many fields of each class as of the rarest
    one in every interval of D of the given width."""
    rng = np.random.default_rng(seed)
    order = np.argsort(D // width, kind="stable")
    cuts = np.flatnonzero(np.diff(D[order] // width)) + 1
    keep = []
    for part in np.split(order, cuts):
        groups = [part[h[part] == k] for k in classes]
        m = min(map(len, groups))
        keep += [i for g in groups for i in rng.choice(g, m, False)]
    return np.sort(keep)


def cells(D, value, pick, primes=(2, 3, 5, 7)):
    """Mean of value over the fields where pick holds, in every way
    the primes can split when none of them divides D, and the
    p-value of a chi-square test that all these means are equal."""
    split = np.stack([chi(D, p) for p in primes], axis=1)
    clean = pick & (split != 0).all(axis=1)
    _, cell = np.unique(split[clean], axis=0, return_inverse=True)
    v = value[clean]
    groups = [v[cell == i] for i in range(cell.max() + 1)]
    m = np.array([g.mean() for g in groups])
    e = np.array([g.std() / np.sqrt(len(g)) for g in groups])
    stat = (((m - np.average(m, weights=e**-2)) / e) ** 2).sum()
    return m, chi2.sf(stat, len(m) - 1)
