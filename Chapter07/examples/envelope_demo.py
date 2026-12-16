"""The AutoGraphiX step: extremal values of lambda_1 + mu per n, a
formula in n that fits them, and what happens to the formula when
the data grow."""

import sys

sys.path.insert(0, ".")
from cg.envelope import census_minima, fit, table_minima
from cg.record import Conjecture
from cg.table import cached_table, columns, tree_at

table = cached_table(16)
print(f"{len(table):,} trees with 3 to 16 vertices")
minima = table_minima(columns(table),
                      lambda c: c["lambda1"] + c["mu"])
for n in (4, 10):
    value, row = minima[n]
    print(f"n = {n:>2}: min {value:.6f} at {tree_at(table, row)}")
small = {n: v for n, (v, _) in minima.items()}
print("formulas that match every n <= 16:",
      [label for label, bad in fit(small) if bad is None])
c = Conjecture("lambda1 + mu", ">=", "sqrt(n - 1) + 1", "envelope fit",
               "minima over all trees, 3 <= n <= 16", touch=14)
large = small | census_minima()
print("formulas that match every n <= 30:",
      [label for label, bad in fit(large) if bad is None])
label, bad = fit(large)[0]
print(f"longest match: {label}, first wrong at n = {bad}")
c.status = "fails at n = 18 (census of Chapter 6)"
print(c.statement())
print(f"  {c.source} | {c.data} | touch {c.touch}")
print(f"  {c.status}")
