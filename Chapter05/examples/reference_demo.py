"""The reference census of 3x - 1 for all starts below 10^6."""

import sys

sys.path.insert(0, ".")
from basins.reference import count_basins

counts = count_basins(3, -1, (1, 5, 17), 1, 10**6)
for basin in (1, 5, 17):
    n = counts[basin]
    print(f"{basin:>3} {n:>7} {n / (10**6 - 1):.4f}")
print(f"other {sum(counts.values()) - 10**6 + 1}")
