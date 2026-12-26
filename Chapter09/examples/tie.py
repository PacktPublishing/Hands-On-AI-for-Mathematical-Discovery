"""The two comparisons that ball arithmetic left open. More
precision does not decide them; exact arithmetic does."""

import sys
from collections import Counter

import sympy
from flint import fmpz_poly

sys.path.insert(0, ".")
sys.path.insert(0, "examples")
sys.path.insert(0, "../Chapter06")
sys.path.insert(0, "../Chapter08")
from ch8trees import trees
from cert.balls import decide_sign
from cert.certificates import matching_certificate, perron_vector
from cert.check import check_matching
from cert.quotient import is_equitable, leaf_partition
from cx.exact import Surd, eigen_counts
from ps.trees import lambda1, matching_number

x = sympy.Symbol("x")
for n, d in ((777, 131), (3000, 335)):
    roots = []
    for name in ("chain", "islands1"):
        par = trees(name, [n])[n]
        lam, _ = perron_vector(par)
        mu = check_matching(par, *matching_certificate(par))
        degree = Counter(par[1:]) + Counter(range(1, n))
        hubs = sorted(Counter(t for t in degree.values()
                              if t > 2).items())
        cells, Q = leaf_partition(par)
        p = sympy.Matrix(Q).charpoly(x).as_expr()
        factor = sympy.factor_list(p)[1]
        has = any(f == x**2 - d for f, _ in factor)
        coeffs = sympy.Poly(p, x).all_coeffs()[::-1]
        poly = fmpz_poly([int(c) for c in coeffs])
        rest = poly % fmpz_poly([-d, 0, 1])  # FLINT, not SymPy
        above, at, _ = eigen_counts(par, Surd(0, 1, d))
        print(f"n = {n}, {name}: mu = {mu}, "
              f"lambda_1^2 = {lam**2!r}")
        floats = lambda1(par) + matching_number(par)
        print(f"  Chapter 8's floats: lambda_1 + mu = {floats!r}")
        print("  hubs: " + ", ".join(f"{c} of degree {t}"
                                     for t, c in hubs))
        print(f"  quotient {len(Q)} x {len(Q)}, equitable "
              f"{is_equitable(par, cells, Q)}")
        print(f"  factor x**2 - {d} (SymPy): {has}, "
              f"remainder (FLINT): {rest}")
        print(f"  eigenvalues above sqrt({d}): {above}, at: {at}")
        roots.append(poly)

    def gap():
        top = [max(r.real for r, _ in poly.complex_roots())
               for poly in roots]
        return top[0] - top[1]

    sign, bits, ball = decide_sign(gap)
    print(f"lambda_1(chain) - lambda_1(islands1) at {bits} bits:")
    print(f"  {ball.str(3)}, sign {sign}")
