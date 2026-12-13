"""Four trees where floating point is not enough: three where the
conjecture holds with equality and the smallest counterexample."""

import sys

sys.path.insert(0, ".")
import networkx as nx
import numpy as np
import sympy as sp

from cx.exact import decide
from cx.recheck import recheck
from cx.wagner import score


def double_broom(a, b):
    """Stars with a and b leaves whose centers share a neighbor."""
    G = nx.Graph([(0, 1), (0, 2)])
    G.add_edges_from((1, 3 + i) for i in range(a))
    G.add_edges_from((2, 3 + a + i) for i in range(b))
    return G


def double_star(a, b):
    """Stars with a and b leaves whose centers are adjacent."""
    G = nx.Graph([(0, 1)])
    G.add_edges_from((0, 2 + i) for i in range(a))
    G.add_edges_from((1, 2 + a + i) for i in range(b))
    return G


cases = {"path P_3": nx.path_graph(3),
         "double broom D(7,7)": double_broom(7, 7),
         "double star S(12,12)": double_star(12, 12),
         "double broom D(8,7)": double_broom(8, 7)}
for name, G in cases.items():
    T = nx.bfs_tree(G, 0)  # parents before children
    order = list(nx.topological_sort(T))
    pos = {v: i for i, v in enumerate(order)}
    par = [-1] + [pos[next(T.predecessors(v))] for v in order[1:]]
    mu = len(nx.max_weight_matching(G, maxcardinality=True))
    r = recheck(G)
    print(f"{name} (n = {G.number_of_nodes()}): "
          f"float score {score(G):+.1e}")
    other = "counterexample" if r["counterexample"] else "holds"
    print(f"  exact: {decide(par, mu)}")
    print(f"  independent: {other}")
    print(f"  characteristic polynomial "
          f"{sp.factor(sp.sympify(r['charpoly']))}")
