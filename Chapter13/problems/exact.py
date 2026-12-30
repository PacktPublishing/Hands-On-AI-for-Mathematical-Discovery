"""Exact decisions for the rows that intervals cannot decide: the
claim is sharp there, or nearly so. lambda_1 becomes the largest
root of the characteristic polynomial, everything else an
integer, and SymPy decides the sign of the gap."""

import sympy as sp

from cg.expr import parse, to_sympy
from cg.invariants import NAMES

X = sp.Symbol("x")


def lambda1(par):
    """lambda_1 of a tree as an exact algebraic number."""
    n = len(par)
    A = sp.zeros(n, n)
    for v in range(1, n):
        A[v, par[v]] = A[par[v], v] = 1
    return sp.real_roots(A.charpoly(X).as_expr(), X)[-1]


def sign(e):
    """-1, 0 or 1. Zero only if e simplifies to 0 or its minimal
    polynomial is x; otherwise the sign of a 60-digit value."""
    if e == 0:
        return 0
    if not e.is_Rational:
        if sp.minimal_polynomial(e, X) == X:
            return 0
    v = sp.N(e, 60)
    if abs(v) < sp.Float(10) ** -50:
        raise ArithmeticError("too close to zero to decide")
    return 1 if v > 0 else -1


def gap_sign(c, values, par):
    """Sign of the gap of claim c on one tree; values maps the
    integer invariants to their values."""
    env = {sp.Symbol(x): sp.Integer(int(values[x]))
           for x in NAMES if x != "lambda1"}
    lhs = to_sympy(parse(c.lhs))
    rhs = to_sympy(parse(c.rhs))
    gap = lhs - rhs if c.sense == ">=" else rhs - lhs
    gap = gap.subs(env)
    if gap.has(sp.Symbol("lambda1")):
        gap = gap.subs(sp.Symbol("lambda1"), lambda1(par))
    return sign(gap)
