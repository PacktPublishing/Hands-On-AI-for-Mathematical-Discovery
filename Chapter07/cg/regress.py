"""Symbolic regression by linear algebra: if numbers satisfy a
polynomial relation with integer coefficients, the matrix of
monomial values has a null vector, and the singular value
decomposition finds it."""

from fractions import Fraction
from math import lcm

import numpy as np


def relation(points, monomials, max_den=100):
    """Integer coefficients c with sum c_j m_j(p) = 0 for every
    point p, and the singular values, smallest last: a gap of many
    orders of magnitude before the last one is the evidence."""
    M = np.array([[m(*p) for m in monomials.values()]
                  for p in points])
    scale = np.linalg.norm(M, axis=0)
    _, s, Vt = np.linalg.svd(M / scale)
    v = Vt[-1] / scale
    v /= v[np.argmax(np.abs(v))]
    fr = [Fraction(x).limit_denominator(max_den) for x in v]
    d = lcm(*(f.denominator for f in fr))
    coeffs = {name: int(f * d) for name, f in zip(monomials, fr)}
    return coeffs, s / s[0]


def local_slopes(ns, values):
    """d log(value) / d log(n) between neighbouring points: constant
    for a power law, so their trend shows the exponent."""
    x, y = np.log(np.asarray(ns, float)), np.log(values)
    return np.diff(y) / np.diff(x)
