"""Random graphs, random trees, and the cross-entropy loop, each
looking for a counterexample on 19 vertices."""

import sys
import time

sys.path.insert(0, ".")
import networkx as nx

from cx.census import exact_verdict
from cx.kernel import census
from cx.minimize import canonical
from cx.search import cem, random_graphs, random_trees
from cx.trees import edges, first_tree

n = 19
connected, best = random_graphs(n, 0.15, 10_000, seed=1)
print(f"G(19, 0.15): {connected:,} connected of 10,000, "
      f"best score {best:+.4f}")
print(f"random labeled trees: 10,000, "
      f"best score {random_trees(n, 10_000, seed=1):+.4f}")

t0 = time.perf_counter()
step, par, s = cem(n, seed=1)
T = nx.Graph((int(par[i]), i) for i in range(1, n))
degrees = sorted((d for _, d in T.degree() if d > 1), reverse=True)
print(f"cross-entropy, seed 1: step {step}, score {s:+.6f}, "
      f"{time.perf_counter() - t0:.1f} s")
print(f"  inner vertices have degrees {degrees}")

# the exhaustive census of Section 4 knows every counterexample tree
_, found, _, _ = census(first_tree(n), 0, 0, 10**6, 16)
known = [canonical(nx.Graph(edges(L))) for L in found
         if exact_verdict(L) == "counterexample"]
print(f"  all trees on 19 vertices: {len(known)} counterexamples; "
      f"this is number {known.index(canonical(T)) + 1}")
