"""Certify lambda_1 + mu for trees of Chapter 8: the producer
(Lanczos, greedy matching) and the checker (Collatz-Wielandt in
ball arithmetic, matching against cover), timed separately."""

import sys
import time

sys.path.insert(0, ".")
sys.path.insert(0, "examples")
from ch8trees import trees
from cert.balls import show
from cert.certificates import matching_certificate, perron_vector
from cert.check import check_matching, collatz_wielandt

for name, n in (("chain", 1000), ("islands4", 1000),
                ("chain", 10000)):
    par = trees(name, [n])[n]
    t0 = time.perf_counter()
    lam, x = perron_vector(par)
    m, c = matching_certificate(par)
    t1 = time.perf_counter()
    lo, hi = collatz_wielandt(par, x)
    mu = check_matching(par, m, c)
    t2 = time.perf_counter()
    print(f"{name}, n = {n}: Lanczos says {lam!r}")
    print(f"  lambda_1 in {show(lo.union(hi), 13)}")
    print(f"  mu = {mu}, width {float(hi - lo):.1e}, producer "
          f"{1000 * (t1 - t0):.0f} ms, checker "
          f"{1000 * (t2 - t1):.0f} ms")
