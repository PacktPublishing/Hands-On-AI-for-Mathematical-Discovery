"""Schur numbers: can 1..n be colored with k colors so that no color
class contains x, y, x + y? A coloring is a counterexample to the
claim "every k-coloring of 1..n has a monochromatic x + y = z"."""

import itertools

import z3
from pysat.formula import CNF
from pysat.solvers import Solver


def schur_z3(n, k):
    """The constraints as they read on paper."""
    c = [z3.Int(f"c{i}") for i in range(n + 1)]  # c[0] unused
    s = z3.Solver()
    s.add([z3.And(0 <= c[i], c[i] < k) for i in range(1, n + 1)])
    for x in range(1, n + 1):
        for y in range(x, n + 1 - x):
            s.add(z3.Not(z3.And(c[x] == c[y], c[y] == c[x + y])))
    if s.check() == z3.sat:
        m = s.model()
        return [m[c[i]].as_long() for i in range(1, n + 1)]
    return None


def schur_cnf(n, k, symmetry=2):
    """Boolean variables v(i, j): number i has color j."""
    v = lambda i, j: (i - 1) * k + j + 1
    F = CNF()
    for i in range(1, n + 1):
        F.append([v(i, j) for j in range(k)])
    for j, x in itertools.product(range(k), range(1, n + 1)):
        for y in range(x, n + 1 - x):
            F.append([-v(x, j), -v(y, j), -v(x + y, j)])
    # colors are interchangeable: 1 may take color 0, and 2 = 1 + 1,
    # which needs another color, may take color 1
    for i in range(1, symmetry + 1):
        F.append([v(i, i - 1)])
    return F


def solve(F, n, k, proof=None):
    """A coloring, or None with a DRAT proof written to `proof`."""
    with Solver(name="cadical195", bootstrap_with=F.clauses,
                with_proof=proof is not None) as s:
        if s.solve():
            true = {lit for lit in s.get_model() if lit > 0}
            return [next(j for j in range(k)
                         if (i - 1) * k + j + 1 in true)
                    for i in range(1, n + 1)]
        if proof:
            with open(proof, "w") as f:
                f.write("\n".join(s.get_proof()) + "\n")
        return None


def is_schur_coloring(colors):
    """The independent check: no x + y = z inside one color."""
    n = len(colors)
    return all(colors[x - 1] != colors[y - 1] or
               colors[y - 1] != colors[x + y - 1]
               for x in range(1, n + 1)
               for y in range(x, n + 1 - x))
