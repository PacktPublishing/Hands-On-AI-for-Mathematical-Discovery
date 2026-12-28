"""The same 24 cases without a language model: fit an ellipsoid,
allow one missing level, and give up otherwise."""

import time
from itertools import combinations

import numpy as np

from hearing.galerkin import lowest
from hearing.inverse import hear

from .cases import HIDDEN, SHOWN, cases
from .gate import TOLERANCE

STARTS = [(1, 1.1, 1.2), (1, 1.1, 1.8),
          (1, 1.7, 1.8), (1, 1.4, 2.2)]


def fit(levels):
    """(axes, missing position or 0) that explain the list, or
    None. One of the first four levels may be the missing one."""
    levels = np.array(levels)
    for which in combinations((1, 2, 3, 4), 3):
        for start in STARTS:
            scale = np.sqrt(9.87 / levels[0])
            axes = hear(levels[:3], scale * np.array(start), which)
            if axes is None:
                continue
            full = lowest(axes, len(levels) + 1, 24)[0]
            for gap in range(len(levels) + 1):
                rest = (np.delete(full, gap - 1) if gap
                        else full[:-1])
                if np.abs(rest / levels - 1).max() < TOLERANCE:
                    return axes, gap
    return None


if __name__ == "__main__":
    right = {}
    for case in cases():
        t = time.perf_counter()
        found = fit(case.levels[:SHOWN])
        verdict = "no ellipsoid"
        if found:
            axes, gap = found
            levels = lowest(axes, SHOWN + HIDDEN + 1, 24)[0]
            if gap:
                levels = np.delete(levels, gap - 1)
            error = np.abs(levels[:SHOWN + HIDDEN]
                           / np.array(case.levels) - 1).max()
            verdict = (" ".join(f"{a:.3f}" for a in axes)
                       + (f", level {gap} missing" if gap else ""))
            ok = error < TOLERANCE
            right[case.body] = right.get(case.body, 0) + ok
        print(f"{case.name} {case.body:10}{verdict:36}"
              f"{time.perf_counter() - t:5.1f} s", flush=True)
    print(right)
