"""What a census process spends per tree: walking alone (a shard
that starts after the last tree) and walking with the bound."""

import sys
import time

sys.path.insert(0, ".")
import networkx as nx

from cx.kernel import census
from cx.trees import first_tree

census(first_tree(8), 0, 0, 23, 8)  # compile first
n = 24
T = nx.number_of_nonisomorphic_trees(n)
for label, lo in (("walk only", T), ("walk and bound", 0)):
    t0 = time.perf_counter()
    census(first_tree(n), 0, lo, T, 64)
    ns = (time.perf_counter() - t0) / T * 1e9
    print(f"n = {n}, {label:<14}: {ns:5.0f} ns per tree")
