"""Class number 1 or 3: which features carry the signal?"""

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

from common import load, rows
from arith.fields import PRIMES, chi, coefficients
from arith.stats import balanced

data = load("real")
data = rows(data, np.isin(data["h"], (1, 3)) & (data["D"] > 1e5))
data = rows(data, balanced(data["D"], data["h"]))
D, h, R = data["D"], data["h"], data["R"]
train = D < 5_000_000
print(f"{train.sum()} fields for training, {(~train).sum()} for "
      f"testing, half h = 3")

a = coefficients(D)
euler = sum(-np.log(1 - chi(D, p) / p) for p in PRIMES)
formula = np.sqrt(D) * np.exp(euler) / (2 * R)  # h by Dirichlet
features = {
    "a_p": a,
    "a_p, n, p1, p2": np.c_[a, data["n"], data["p1"], data["p2"]],
    "a_p, log D": np.c_[a, np.log(D)],
    "a_p, log R": np.c_[a, np.log(R)],
    "log D, log R": np.c_[np.log(D), np.log(R)],
    "a_p, log D, log R": np.c_[a, np.log(D), np.log(R)],
}
print("features                accuracy")
for name, X in features.items():
    model = HistGradientBoostingClassifier(random_state=0)
    model.fit(X[train], h[train])
    right = model.predict(X[~train]) == h[~train]
    print(f"{name:22}{right.mean():10.4f}")
right = np.where(formula < 2, 1, 3) == h
print(f"{'no model: Dirichlet':22}{right[~train].mean():10.4f}")
