"""Graffiti on trees: mine upper and lower bounds for every
invariant from all trees with at most 16 vertices."""

import sys
import time

sys.path.insert(0, ".")
from cg.invariants import NAMES
from cg.miner import mine
from cg.table import cached_table

table = cached_table(16)
data = "all trees, 3 <= n <= 16"
t0 = time.time()
found = [c for target in NAMES[1:] for sense in ("<=", ">=")
         for c in mine(table, target, sense, data)]
print(f"{len(found)} accepted bounds in {time.time() - t0:.1f} s")
for c in found:
    if c.lhs in ("mu", "gamma", "lambda1"):
        print(f"{c.statement():<34} touch {c.touch:>6,}")
