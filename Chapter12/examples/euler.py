"""Imaginary quadratic fields: a linear model for log h learns the
Euler factors of L(1, chi), that is, Dirichlet's formula."""

import numpy as np

from common import load, rows
from arith.fields import PRIMES, chi

data = load("imaginary")
data = rows(data, data["D"] < -4)
D, h = data["D"], data["h"]
y = np.log(h) - np.log(-D) / 2 + np.log(np.pi)  # log L(1, chi)
primes = PRIMES[:25]                              # p < 100
c = np.stack([chi(D, p) for p in primes], axis=1)
X = np.hstack([np.ones((len(D), 1)), c, c**2])
w, *_ = np.linalg.lstsq(X, y, rcond=None)
r2 = 1 - np.var(y - X @ w) / np.var(y)
print(f"{len(D)} fields with -1e6 < D < -4, R^2 = {r2:.3f}")
print(" p  chi(p): fit  atanh(1/p) chi(p)^2: fit -log(1-p^-2)/2")
for i, p in enumerate(primes[:8]):
    a, b = w[1 + i], w[1 + len(primes) + i]
    print(f"{p:2}{a:14.4f}{np.arctanh(1 / p):12.4f}"
          f"{b:14.4f}{-np.log(1 - p**-2) / 2:15.4f}")
