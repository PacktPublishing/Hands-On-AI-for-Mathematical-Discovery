"""Does the map from semi-axes to three levels fold? Look at the
sign of its determinant on 1600 shapes (1, b, b q)."""

import sys
from itertools import combinations, product

import numpy as np

import common  # noqa: F401
from hearing.inverse import ear, orientation

SHAPES = [(1, b, b * q) for b, q in product(
    np.linspace(1.01, 4, 40), np.linspace(1.01, 5, 40))]


def signs(triples, degree):
    """The shapes with a negative determinant, for each triple."""
    negative = {t: [] for t in triples}
    for axes in SHAPES:
        slope = ear(axes, range(1, 6), degree)[1]
        for t in triples:
            if np.linalg.det(slope[np.array(t) - 1]) < 0:
                negative[t].append(axes)
    return negative


if __name__ == "__main__":
    degrees = [int(d) for d in sys.argv[1:]] or [18, 26]
    triples = list(combinations(range(1, 6), 3))
    found = [signs(triples, d) for d in degrees]
    print("shapes with a negative determinant, of 1600")
    print("levels     degree " + "".join(f"{d:6}" for d in degrees))
    for t in triples:
        print(f"{t}" + " " * 9 + "".join(
            f"{len(f[t]):6}" for f in found))
    if found[0][1, 2, 3]:
        print("\nlevels (1, 2, 3), the shapes in question")
        print("     b       c      degree 18  degree 24  degree 30")
    for axes in found[0][1, 2, 3]:
        print(f"{axes[1]:7.3f}{axes[2]:8.3f}  " + "".join(
            f"{orientation(axes, degree=d):11.1e}"
            for d in (18, 24, 30)))
