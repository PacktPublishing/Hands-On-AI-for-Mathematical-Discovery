"""How many levels does a polynomial basis get right? The ball has
the answer in closed form."""

import time

import numpy as np

import common  # noqa: F401
from hearing.bodies import ball
from hearing.galerkin import spectrum

exact = ball(5000)
print("degree  functions  seconds  levels right to 1e-6   1e-10")
for degree in (12, 18, 24, 30, 36, 42, 48):
    t = time.perf_counter()
    levels = spectrum((1, 1, 1), degree)
    t = time.perf_counter() - t
    n = min(len(levels), len(exact))
    error = np.abs(levels[:n] / exact[:n] - 1)
    good = [np.argmax(np.append(error, 1) > tol)
            for tol in (1e-6, 1e-10)]
    print(f"{degree:6}{len(levels):11}{t:9.1f}{good[0]:21}"
          f"{good[1]:8}")
