"""Finite elements against the reference: flat and curved elements
on three meshes each, the first 20 levels."""

import time

import numpy as np

from common import AXES, load
from hearing import fem

reference = load("reference")[:20]
print("elements unknowns  width  seconds    first  median  largest")
for curved in (False, True):
    for refine in (2, 3, 4):
        t = time.perf_counter()
        K, M, h = fem.pencil(AXES, refine, curved)
        error = fem.lowest(K, M, 20) / reference - 1
        print(f"{'curved' if curved else 'flat':8}{K.shape[0]:10}"
              f"{h:7.2f}{time.perf_counter() - t:9.1f}"
              f"{error[0]:9.1e}{np.median(error):8.1e}"
              f"{error.max():9.1e}", flush=True)
