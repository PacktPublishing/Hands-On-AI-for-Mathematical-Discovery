"""Rational certificates for the levels of the two ellipsoids that
share levels 1, 2, and 4."""

import time
from fractions import Fraction

from flint import fmpq

import common  # noqa: F401
from hearing.certificate import candidate, enclose
from hearing.galerkin import lowest
from pair import FIRST, twin


def rational(x):
    return fmpq(round(float(x) * 10**12), 10**12)


def interval(axes, near, odd, degree=18):
    exact = tuple(rational(a) for a in axes)
    lam, r = enclose(candidate(exact, odd, near, degree), exact)
    lam = Fraction(int(lam.p), int(lam.q))
    return lam - r, lam + r


if __name__ == "__main__":
    ends = []
    for axes in (FIRST, twin(FIRST)):
        print("semi-axes", *(f"{a:.12f}" for a in axes))
        levels, _, odd = lowest(axes, 4)
        for k in range(4):
            t = time.perf_counter()
            low, high = interval(axes, levels[k], odd[k])
            ends.append((low, high))
            middle, r = float((low + high) / 2), (high - low) / 2
            print(f"  an eigenvalue in {middle:.12f} +- "
                  f"{float(r):.0e}   "
                  f"({time.perf_counter() - t:.0f} s)", flush=True)
    for k in (0, 1, 3):
        (a, b), (c, d) = ends[k], ends[k + 4]
        print(f"levels {k + 1} differ by at most "
              f"{float(max(d - a, b - c)):.0e}")
