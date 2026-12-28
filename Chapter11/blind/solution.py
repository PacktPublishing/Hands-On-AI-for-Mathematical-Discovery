"""Can the ellipsoids be solved with what the model has? One program
with nothing but LEVELS, ellipsoid(), numpy, and scipy. It goes
through the same sandbox and the same judge."""

import time

from .cases import cases
from .gate import judge

PROGRAM = '''
import numpy as np
from scipy.optimize import least_squares

LEVELS = np.array(LEVELS)


def explain(start, first):
    """Fit three levels, then compare the whole list. `first` holds
    the positions of the first three known levels."""
    pick = np.array(first) - 1
    fit = least_squares(
        lambda p: np.log(
            ellipsoid(np.exp(p), 4)[pick] / LEVELS[:3]),
        np.log(start), xtol=1e-12, ftol=1e-15, gtol=1e-12)
    axes = np.sort(np.exp(fit.x))
    full = ellipsoid(axes, 31)
    for gap in range(31):
        rest = np.delete(full, gap - 1) if gap else full[:30]
        if np.abs(rest / LEVELS - 1).max() < 1e-4:
            return axes, gap


size = np.pi / LEVELS[0]**0.5
found = None
for first in ((1, 2, 3), (1, 2, 4), (1, 3, 4), (2, 3, 4)):
    for shape in ((1, 1.1, 1.2), (1, 1.1, 1.8), (1, 1.7, 1.8),
                  (1, 1.4, 2.2)):
        found = found or explain(size * np.array(shape), first)

axes, gap = found
BODY, SIZE, MISSING = "ellipsoid", list(axes), [gap] if gap else []
print(axes.round(3), "missing", MISSING)


def final_levels(count):
    return ellipsoid(SIZE, count)
'''

if __name__ == "__main__":
    for case in cases():
        if case.body not in ("ellipsoid", "ball"):
            continue
        t = time.perf_counter()
        ok, message, _ = judge(PROGRAM, case.levels)
        print(f"{case.name} {'accepted' if ok else 'rejected'}"
              f"{time.perf_counter() - t:5.0f} s  "
              f"{message.splitlines()[0]}", flush=True)
