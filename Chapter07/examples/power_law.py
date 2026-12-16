"""How fast does min(lambda_1 + mu) grow? Upper bounds from chains
of stars up to a billion vertices, the exponent from local slopes,
and an attempt to name the constant."""

import sys
import time

sys.path.insert(0, ".")
import mpmath
import numpy as np

from cg.chains import best_chain, lower_bound
from cg.regress import local_slopes

t0 = time.time()
ns = [10**e for e in range(2, 10)]
best = [best_chain(n) for n in ns]
values = np.array([v for v, _ in best])
print(f"{'n':>13} {'k':>4} {'chain':>12} {'ratio':>9} {'/ n^(1/3)':>11}")
for n, (v, leaves) in zip(ns, best):
    print(f"{n:>13,} {len(leaves):>4} {v:>12.4f} "
          f"{v / lower_bound(n):>9.6f} {v / n ** (1 / 3):>11.8f}")
slopes = local_slopes(ns, values)
print("slopes:", np.array2string(slopes, precision=5))
print("identify(slope):", mpmath.identify(slopes[-1], tol=1e-4))
C = values[-1] / ns[-1] ** (1 / 3)
print("identify(C):    ", mpmath.identify(C, tol=1e-6))
print("identify(C^3):  ", mpmath.identify(C ** 3, tol=1e-5))
print(f"{time.time() - t0:.1f} s")
