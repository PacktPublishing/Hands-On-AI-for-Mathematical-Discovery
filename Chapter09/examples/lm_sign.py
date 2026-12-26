"""which="LM" asks Lanczos for the eigenvalue of largest magnitude.
A tree is bipartite, so -lambda_1 has the same magnitude as
lambda_1, and the random start vector decides which one comes
back. Both are exact eigenpairs with tiny residuals; only the
certified enclosure tells them apart."""

import sys

import numpy as np
import scipy.sparse as sp
from flint import arb
from scipy.sparse.linalg import eigsh

sys.path.insert(0, ".")
sys.path.insert(0, "examples")
from ch8trees import trees
from cert.balls import show
from cert.certificates import perron_vector
from cert.check import collatz_wielandt

n = 1000
par = trees("chain", [n])[n]
lo, hi = collatz_wielandt(par, perron_vector(par)[1])
enclosure = lo.union(hi)
print(f"certified: lambda_1 in {show(enclosure, 12)}")
rows, cols = np.arange(1, n), np.array(par[1:])
A = sp.coo_matrix((np.ones(n - 1), (rows, cols)), (n, n))
A = (A + A.T).tocsr()
for seed in range(8):
    v0 = np.random.default_rng(seed).standard_normal(n)
    w, V = eigsh(A, k=1, which="LM", v0=v0, tol=0)
    w, v = w[0], V[:, 0]
    residual = np.linalg.norm(A @ v - w * v)
    inside = lo <= arb(w) <= hi
    print(f"seed {seed}: {w:+.12f}, residual {residual:.0e}, "
          f"{'inside' if inside else 'outside'}")
