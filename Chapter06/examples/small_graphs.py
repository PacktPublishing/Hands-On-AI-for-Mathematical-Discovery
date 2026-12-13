"""Every connected graph with 3 to 7 vertices, from the graph atlas,
against the number of labeled graphs a naive search would visit."""

import sys
from math import comb

sys.path.insert(0, ".")
from cx.search import all_small_graphs

print(" n    labeled  connected, up to isomorphism  verdicts")
for n, tally in sorted(all_small_graphs(7).items()):
    verdicts = ", ".join(f"{v} {k}"
                         for k, v in sorted(tally.items()))
    print(f"{n:>2}  {2**comb(n, 2):>9,}  {sum(tally.values()):>28,}"
          f"  {verdicts}")
