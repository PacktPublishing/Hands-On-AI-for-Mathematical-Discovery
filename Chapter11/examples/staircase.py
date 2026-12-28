"""One missing level among 2050: the mean distance between the
staircase and Weyl's law, in blocks of 200 levels."""

import numpy as np

from common import AXES, load
from hearing.bodies import geometry, weyl


def distance(levels):
    n = np.arange(1, len(levels) + 1) - 0.5
    return n - weyl(levels, *geometry(AXES))


full = load("reference")
print("levels  " + "".join(
    f"{i + 200:6}" for i in range(0, 2000, 200)))
coarse = load("published/slicing_h006")
for name, levels in (("complete", full),
                     ("with gap", np.delete(full, 699)),
                     ("h = 0.06", coarse)):
    d = distance(levels)
    print(f"{name:8}" + "".join(
        f"{d[i:i + 200].mean():6.1f}" for i in range(0, 2000, 200)))
print(f"single levels scatter by {distance(full).std():.1f}")
