"""The predicate on graphs whose values are known, and the score of
the star in floating point, where the conjecture is an equality."""

import math
import sys

sys.path.insert(0, ".")
import networkx as nx

from cx.wagner import lambda1, matching_number, score, verdict

graphs = {"path P_10": nx.path_graph(10),
          "cycle C_10": nx.cycle_graph(10),
          "complete K_10": nx.complete_graph(10),
          "star K_1,9": nx.star_graph(9)}
print(f"{'graph':<15}{'lambda_1':>9}{'mu':>4}{'bound':>8}  verdict")
for name, G in graphs.items():
    n = G.number_of_nodes()
    print(f"{name:<15}{lambda1(G):>9.4f}{matching_number(G):>4}"
          f"{math.sqrt(n - 1) + 1:>8.4f}  {verdict(G)}")

print("\nscore of the star K_1,n-1 in floating point:")
for n in range(3, 13):
    print(f"  n = {n:>2}: {score(nx.star_graph(n - 1)):+.1e}")
