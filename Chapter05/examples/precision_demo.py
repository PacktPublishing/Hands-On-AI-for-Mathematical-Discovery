"""Two ways to lose exactness without an error message, and the
guard that prevents the second one."""

import sys

sys.path.insert(0, ".")
import numpy as np

from basins.kernels import Kernel
from basins.maps import step
from basins.reference import basin, cycle_index

q, c, cycles = 3, -1, (1, 5, 17)
index = cycle_index(q, c, cycles)


def float_basin(n, max_steps=10**5):
    """The same orbit in floating point, as it is often written."""
    x = float(n)
    for _ in range(max_steps):
        if x in index:
            return index[x]
        x = (3 * x - 1) / 2 if x % 2 == 1 else x / 2
    return "unlabeled"


starts = range(2**53 + 1, 2**53 + 401, 2)
wrong = sum(float_basin(n) != basin(q, c, n, index)
            for n in starts)
n = 2**53 + 1
print(f"float64: {wrong} of {len(starts)} odd starts above 2^53 "
      f"land in the wrong basin")
print(f"  2^53 + 1: exact basin {basin(q, c, n, index)}, "
      f"float basin {float_basin(n)}")

n, x, top = 2672464025, 2672464025, 0
while x not in index:
    x = step(q, c, x)
    top = max(top, x)
print(f"int64: the orbit of {n} reaches {top} > 2^64")
v, first, tail = np.array([n], dtype=np.int64), None, []
for i in range(1, 2001):
    v = np.where(v & 1, (3 * v - 1) // 2, v // 2)
    if first is None and v[0] < 0:
        first = i
    tail.append(int(v[0]))
print(f"  NumPy: negative after step {first}, ends in the cycle "
      f"{sorted(set(tail[-4:]))}; no warning")
print(f"  exact basin {basin(q, c, n, index)}")

kernel = Kernel(q, c, cycles)
counts, redone = kernel.count(n, n + 1)
label = {code: m for m, code in kernel.codes.items()}
basins = [label[i] for i in np.flatnonzero(counts)]
print(f"  guarded kernel: basin {basins}, {redone} start redone "
      f"with exact integers")
