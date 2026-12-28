"""All levels of the ellipsoid (1, 1.5, 2.3) up to 449.12, the bound
of the published benchmark, with three bases. The best one is stored
as the reference for the other examples. Takes five minutes."""

import time

import numpy as np

from common import AXES, HERE, TOP
from hearing.galerkin import spectrum

runs = {}
for degree in (48, 56, 64):
    t = time.perf_counter()
    runs[degree] = spectrum(AXES, degree, TOP)
    print(f"degree {degree}: {len(runs[degree])} levels in "
          f"{time.perf_counter() - t:.0f} s", flush=True)
best = runs.pop(64)
for degree, levels in runs.items():
    change = levels / best - 1
    print(f"degree {degree} against 64: "
          f"median {np.median(change):.0e}, "
          f"largest {change.max():.0e}")
np.savetxt(HERE / "data/reference.txt", best, fmt="%.14g")
