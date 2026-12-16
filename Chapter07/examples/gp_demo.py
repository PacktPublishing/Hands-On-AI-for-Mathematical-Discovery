"""Genetic programming for a lower bound on lambda_1^2 in terms of n
and mu, from the trees with at most 16 vertices; twenty seeds, and
a test of the winner on all trees with 17 to 20 vertices."""

import sys
import time
from collections import Counter

sys.path.insert(0, ".")
import sympy as sp

from cg.expr import to_sympy
from cg.gp import evolve
from cg.record import Conjecture, test
from cg.table import cached_table, pair_minima


small = cached_table(16)
cols = pair_minima(small)
target = cols["lambda1"] ** 2
t0 = time.time()
results = Counter()
for seed in range(20):
    (_, touch, _, _), tree = evolve(cols, target,
                                    ["n", "mu", 1.0, 2.0, 3.0], seed)
    expr = sp.factor(to_sympy(tree))
    results[(str(expr), touch)] += 1
print(f"{len(target)} pairs (n, mu), 20 runs in {time.time() - t0:.0f} s")
print("runs  best bound                          pairs touched")
for (expr, touch), runs in results.most_common():
    print(f"{runs:>4}  lambda1^2 >= {expr:<26} {touch:>5}")

best, touch = max(results, key=lambda r: r[1])
c = Conjecture("lambda1^2", ">=", best.replace("**", "^"), "gp",
               "pair minima, n <= 16", touch)
test(c, cached_table(20, 17), "all trees, 17 <= n <= 20")
print(c.statement(), "|", c.status)
