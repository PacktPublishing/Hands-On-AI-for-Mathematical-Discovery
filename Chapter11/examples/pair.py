"""Two different ellipsoids with the same levels 1, 2, and 4."""

import numpy as np

import common  # noqa: F401
from hearing.galerkin import lowest
from hearing.inverse import hear, orientation

WHICH = (1, 2, 4)
FIRST = np.array([1, 1.3, 1.69])


def twin(axes, which=WHICH, tries=40, seed=0):
    """Another ellipsoid with the same levels, if Newton finds one
    from random starts near the given one."""
    levels = lowest(axes, max(which))[0][np.array(which) - 1]
    rng = np.random.default_rng(seed)
    for _ in range(tries):
        start = np.sort(axes * np.exp(rng.normal(0, 0.15, 3)))
        found = hear(levels, start, which)
        if found is not None and not np.allclose(
                found, axes, rtol=1e-3):
            return found
    return None


if __name__ == "__main__":
    second = twin(FIRST)
    print("semi-axes", *(f"{a:.10f}" for a in FIRST))
    print("         ", *(f"{a:.10f}" for a in second))
    for degree in (20, 26, 32):
        print("degree", degree)
        for axes in (FIRST, second):
            print("  ", *(f"{x:.9f}" for x in lowest(
                axes, 4, degree)[0]))
    print("determinants", *(f"{orientation(a, WHICH):+.3f}"
                            for a in (FIRST, second)))
    print("volumes", *(f"{4 / 3 * np.pi * np.prod(a):.4f}"
                       for a in (FIRST, second)))
