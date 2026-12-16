"""Symbolic regression on the double brooms D(a, b) of Chapter 6:
find the polynomial relation between t = lambda_1^2, a and b from
floating-point eigenvalues, then prove it with SymPy."""

import sys

sys.path.insert(0, ".")
import networkx as nx
import numpy as np
import sympy as sp

from cg.regress import relation


def broom(a, b):
    """Centers 0 and 2 with a and b leaves, joined through vertex 1."""
    G = nx.path_graph(3)
    G.add_edges_from((0, 3 + i) for i in range(a))
    G.add_edges_from((2, 3 + a + i) for i in range(b))
    return G


points = [(np.linalg.eigvalsh(nx.to_numpy_array(broom(a, b)))[-1] ** 2,
           a, b) for a in range(1, 13) for b in range(1, a + 1)]
t, a, b, x = sp.symbols("t a b x")
monomials = [t**2, t*a, t*b, t, a**2, a*b, b**2, a, b, sp.S.One]
coeffs, s = relation(points, {m: sp.lambdify((t, a, b), m)
                              for m in monomials})
print(f"{len(points)} brooms; smallest singular values:",
      np.array2string(s[-3:], precision=1))
found = sum(c * m for m, c in coeffs.items())
print("relation:", found, "= 0")
print("largest root: t =", max(sp.solve(found, t), key=lambda r:
                                r.subs({a: 1, b: 1})))
# quotient matrix of the partition: center, its leaves, link,
# other center, its leaves
B = sp.Matrix([[0, a, 1, 0, 0], [1, 0, 0, 0, 0], [1, 0, 0, 1, 0],
               [0, 0, 1, 0, b], [0, 0, 0, 1, 0]])
proof = sp.expand(B.charpoly(x).as_expr() / x)
print("charpoly / x:", proof)
print("same relation:", sp.expand(proof + found.subs(t, x**2)) == 0)
