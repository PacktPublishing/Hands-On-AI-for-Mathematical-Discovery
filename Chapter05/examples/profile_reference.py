"""Profile the reference census, then count loop iterations per
start for the reference, the label table, and the jump table."""

import cProfile
import pstats
import sys

sys.path.insert(0, ".")
import numpy as np

from basins.maps import jump, jump_table
from basins.reference import count_basins, cycle_index

profile = cProfile.Profile()
profile.runcall(count_basins, 3, -1, (1, 5, 17), 1, 200_000)
stats = pstats.Stats(profile).stats
total = sum(s[2] for s in stats.values())
print("function                  calls   own time")
for (file, line, name), s in sorted(stats.items(),
                                    key=lambda i: -i[1][2])[:4]:
    print(f"{name[:22]:<22} {s[1]:>9}   {s[2] / total:>7.1%}")

lo, hi = 1 << 30, (1 << 30) + 20_000
size = 1 << 20  # the label table of the fast versions
index = cycle_index(3, -1, (1, 5, 17))
tables = {k: jump_table(3, -1, k) for k in (1, 16)}


def iterations(n, k, until):
    """Loop iterations for n, in steps (k = 1) or jumps of k."""
    count, x = 0, n
    while not until(x):
        x = jump(*tables[k], k, x)
        count += 1
    return count


ways = {
    "reference: until a cycle": (1, lambda x: x in index),
    "label table, single steps": (1, lambda x: x <= size),
    "label table, jumps of 16": (16, lambda x: x <= size),
}
print("\nloop iterations per start near 2^30")
for name, (k, until) in ways.items():
    mean = np.mean([iterations(n, k, until) for n in range(lo, hi)])
    print(f"{name:<27} {mean:>6.1f}")
