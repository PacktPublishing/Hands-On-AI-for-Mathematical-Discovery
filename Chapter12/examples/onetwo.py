"""Class number 1 or 2: a model on the a_p, the formula of 2023,
and genus theory."""

import numpy as np
from sklearn.linear_model import LogisticRegression

from common import load, rows
from arith.fields import PRIMES, coefficients
from arith.genus import odd_by_genus

data = load("real")
data = rows(data, np.isin(data["h"], (1, 2)))
D, h, n, p1, p2 = (data[k] for k in ("D", "h", "n", "p1", "p2"))
seen = D < 2_000_000
print(f"{seen.sum()} fields with D < 2e6, {(~seen).sum()} above")

X = (coefficients(D) == 1).astype(float)  # which p < 1000 ramify
model = LogisticRegression(max_iter=2000).fit(X[seen], h[seen])


def rule_2023(p1, n, quarter=1.5703):
    """The symbolic classifier of Amir et al.: 1 below 1.5115."""
    score = 0.17257 * np.sin(quarter * p1) + 0.72004 * n
    return np.where(score < 1.5115, 1, 2)


rules = {"logistic regression, a_p": model.predict(X),
         "formula of 2023": rule_2023(p1, n),
         "same, with pi/2": rule_2023(p1, n, np.pi / 2),
         "genus theory": np.where(odd_by_genus(n, p1, p2), 1, 2)}
print("rule                         D < 2e6   D > 2e6")
for name, g in rules.items():
    a, b = ((g == h)[part].mean() for part in (seen, ~seen))
    print(f"{name:27}{a:9.4f}{b:10.4f}")

w = model.coef_[0]
for name, pick in (("p = 2", [0]),
                   ("p = 1 mod 4", [i for i, p in enumerate(PRIMES)
                                    if p % 4 == 1]),
                   ("p = 3 mod 4", [i for i, p in enumerate(PRIMES)
                                    if p % 4 == 3])):
    print(f"weight if {name:12} ramifies: mean "
          f"{w[pick].mean():6.2f}, from {w[pick].min():5.2f} to "
          f"{w[pick].max():5.2f}")
wrong = rules["same, with pi/2"] != h
eightq = wrong & (p1 == 2) & (n == 2) & (p2 % 4 == 1)
print(f"errors of the formula with pi/2: {wrong.sum()}")
print(f"  of them D = 8q with a prime q = 1 mod 4: {eightq.sum()}")
