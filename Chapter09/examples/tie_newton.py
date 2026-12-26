"""The ties of tie.py, proven a third time: a ball that contains
exactly one zero, and an integer in it at which the polynomial is
exactly zero."""

import sys

from flint import fmpz_mat, fmpz_poly

sys.path.insert(0, ".")
sys.path.insert(0, "examples")
from ch8trees import trees
from cert.newton import distinct_zeros, isolate, with_slope
from cert.quotient import is_equitable, leaf_partition

for n, d in ((777, 131), (3000, 335)):
    for name in ("chain", "islands1"):
        par = trees(name, [n])[n]
        cells, Q = leaf_partition(par)
        assert is_equitable(par, cells, Q)
        p = fmpz_mat(Q).charpoly()
        k = next(i for i, c in enumerate(p.coeffs()) if c != 0)
        q = fmpz_poly(p.coeffs()[k::2])
        r = distinct_zeros(q)(fmpz_poly([d, 1]))  # shifted by d
        balls, undecided, _ = isolate(with_slope(r),
                                      -d, d + 1, 1e-6)
        assert len(balls) == r.degree() and not undecided
        top = max(balls, key=lambda N: float(N.mid()))
        rest = [N for N in balls if N is not top]
        print(f"n = {n}, {name}: q has degree {q.degree()}, "
              f"{r.degree()} distinct zeros, all found")
        print(f"  the largest lies in {d} + {top.str(2)}, "
              f"others below: {all(N < top for N in rest)}")
        print(f"  this ball contains {d}: {top.contains(0)}, "
              f"q({d}) = {q(d)}")
