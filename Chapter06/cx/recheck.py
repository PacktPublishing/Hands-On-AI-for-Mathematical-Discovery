"""An independent check of a single tree or graph. It shares no
code with cx.kernel or cx.exact: the matching comes from NetworkX,
the eigenvalue bound from SymPy's exact root counting."""

from fractions import Fraction

import networkx as nx
import numpy as np
import sympy as sp


def recheck(G):
    """Exact verdict with a certificate a reader can verify."""
    n = G.number_of_nodes()
    mu = len(nx.max_weight_matching(G, maxcardinality=True))
    A = nx.to_numpy_array(G, dtype=int)
    x = sp.Symbol("x")
    p = sp.Matrix(A).charpoly(x)
    lam = np.linalg.eigvalsh(A)[-1]
    t = float(np.sqrt(n - 1) + 1 - mu)
    # a rational r between lambda_1 and t, if the floats see a gap
    r = Fraction((lam + t) / 2).limit_denominator(10**6)
    above_r = p.count_roots(sp.Rational(r.numerator, r.denominator))
    s = r - 1 + mu  # r < t  <=>  s < sqrt(n - 1)
    r_below_t = s < 0 or s * s < n - 1
    return {"n": n, "mu": mu, "charpoly": str(p.as_expr()),
            "r": str(r), "roots >= r": above_r,
            "r < sqrt(n-1) + 1 - mu": r_below_t,
            "counterexample": above_r == 0 and r_below_t}
