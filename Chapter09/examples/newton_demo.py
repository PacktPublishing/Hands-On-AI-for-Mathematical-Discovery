"""All eigenvalues of the chain of stars with 1000 vertices, from
the characteristic polynomial of its 17 x 17 quotient matrix. The
same polynomial is isolated in three forms, and the largest zero is
refined to more than 50 digits."""

import sys

from flint import arb, ctx, fmpz_mat, fmpz_poly

sys.path.insert(0, ".")
sys.path.insert(0, "examples")
from ch8trees import trees
from cert.balls import show
from cert.certificates import perron_vector
from cert.check import collatz_wielandt
from cert.newton import (distinct_zeros, isolate, refine,
                         with_slope)
from cert.quotient import is_equitable, leaf_partition

n = 1000
par = trees("chain", [n])[n]
cells, Q = leaf_partition(par)
assert is_equitable(par, cells, Q)
p = fmpz_mat(Q).charpoly()


def report(name, f, a, b, tol):
    balls, undecided, pieces = isolate(f, a, b, tol)
    print(f"{name:<23} {len(balls)} proven, {len(undecided):>5} "
          f"undecided, {pieces:>6} pieces")
    return balls


# p(x) = x^k q(x^2); s is the mean of the zeros of q, rounded down
k = next(i for i, c in enumerate(p.coeffs()) if c != 0)
q = fmpz_poly(p.coeffs()[k::2])
s = -int(q.coeffs()[-2]) // q.degree()
r = q(fmpz_poly([s, 1]))
print(f"p has degree {p.degree()}, a zero of order {k} at 0, and")
print(f"q({s} + x) = {r}")
report("p(x) on [-14, 14]", with_slope(p), -14, 14, 1e-3)
report("q(t) on [0, 200]", with_slope(q), 0, 200, 1e-3)
balls = report(f"q({s} + x), same range", with_slope(r),
               -s, 200 - s, 1e-3)
for tol in (1e-3, 1e-6, 1e-9):
    report(f"p near 0, tol {tol:.0e}", with_slope(p), -1, 1.1, tol)
report("p / gcd(p, p') near 0", with_slope(distinct_zeros(p)),
       -1, 1.1, 1e-3)

print("the zeros of q:")
for N in sorted(balls, key=lambda N: float(N.mid())):
    print(f"  {show(s + refine(with_slope(r), N, 53)[-1], 10)}")

top = max(balls, key=lambda N: float(N.mid()))
steps = refine(with_slope(r), top, 200)
print("radius of the largest, step by step:")
print("  " + ", ".join(f"{float(X.rad()):.0e}" for X in steps))
ctx.prec = 200
lam = (s + steps[-1]).sqrt()
print(f"lambda_1 in {show(lam, 22)}")
lo, hi = collatz_wielandt(par, perron_vector(par)[1])
print(f"inside the Collatz-Wielandt bounds: {lo < lam < hi}")
