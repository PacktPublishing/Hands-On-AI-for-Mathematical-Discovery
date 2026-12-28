"""Recover ellipsoids from their first three levels, and see how an
error in the levels spreads to the axes."""

import numpy as np

from common import AXES
from hearing.galerkin import lowest
from hearing.inverse import ear, hear

levels = lowest(AXES, 3)[0]
print("levels", *(f"{x:.8f}" for x in levels))
for start in ((1, 1.2, 1.4), (1.5, 2, 2.5), (0.7, 1, 3)):
    axes = hear(levels, start)
    print("start", start, "->", *(f"{a:.10f}" for a in axes))

rng = np.random.default_rng(11)
same = other = lost = 0
for _ in range(200):
    axes = np.sort(np.exp(rng.uniform(0, 1.1, 3)))
    levels = lowest(axes, 3)[0]
    for _ in range(5):
        start = np.sort(axes * np.exp(rng.normal(0, 0.3, 3)))
        found = hear(levels, start)
        if found is None:
            lost += 1
        elif np.allclose(found, axes, rtol=1e-6):
            same += 1
        else:
            other += 1
print(f"200 random ellipsoids, 5 starts each: {same} times the "
      f"same axes,\n{other} times others, {lost} times "
      "no convergence")

print("\nerror of the axes for errors of 1e-4 in the levels")
print("levels used" + "".join(f"{n:9}" for n in (3, 4, 6, 10, 20)))
for axes in ((1, 1.3, 1.6), AXES, (1, 1.5, 3.5)):
    row = []
    for n in (3, 4, 6, 10, 20):
        slope = ear(axes, range(1, n + 1))[1]
        cov = np.linalg.inv(slope.T @ slope)
        row.append(1e-4 * np.sqrt(np.trace(cov)))
    print(f"{str(axes):13}" + "".join(f"{x:9.0e}" for x in row)[2:])
