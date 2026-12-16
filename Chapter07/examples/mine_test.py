"""Test every bound mined from the trees with at most 16 vertices
on all 1,313,516 trees with 17 to 20 vertices."""

import sys
import time
from collections import Counter

sys.path.insert(0, ".")
from cg.invariants import NAMES
from cg.miner import mine
from cg.record import save, test
from cg.table import cached_table

small = cached_table(16)
t0 = time.time()
large = cached_table(20, 17)
print(f"{len(large):,} trees with 17 to 20 vertices "
      f"({time.time() - t0:.0f} s)")
found = [c for target in NAMES[1:] for sense in ("<=", ">=")
         for c in mine(small, target, sense, "all trees, n <= 16")]
for c in found:
    test(c, large, "all trees, 17 <= n <= 20")
failed = [c for c in found if c.status.startswith("fails")]
print(f"{len(found)} bounds, {len(failed)} fail; first failures:",
      dict(sorted(Counter(int(c.status.split()[4])
                          for c in failed).items())))
print(f"{'bound':<30} touch  status")
for c in sorted(failed, key=lambda c: -c.touch)[:6]:
    print(f"{c.statement():<30} {c.touch:>5}  {c.status}")
c = next(c for c in failed if c.rhs == "sqrt(mu) + 1")
print("level sequence of the tree where it fails:")
print(c.witness)
if len(sys.argv) > 1:
    save(found, sys.argv[1])
