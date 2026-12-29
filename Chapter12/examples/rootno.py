"""The root number w of an elliptic curve from its a_p, p < 1000:
with or without the bad primes, and a sum without a model."""

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

from common import load
from arith.curves import PRIMES

data = load("curves-8192")      # all classes with 8192 < N <= 16384
N, w, semi = data["N"], data["w"], data["semi"]
a = data["a"].astype(float) / np.sqrt(PRIMES)
bad = np.array([[n % p == 0 for p in PRIMES] for n in N])
seen = semi & (np.array([n // np.prod(PRIMES, where=b, initial=1)
                         for n, b in zip(N, bad)]) == 1)
train = N <= 12288
print(f"{len(N)} isogeny classes, {(w == 1).mean():.1%} with "
      f"w = +1")
print(f"{seen.mean():.1%} semistable with all bad p < 1000")

sign = np.where(bad, -data["a"], 1).prod(axis=1)  # prod of -a_p
features = {
    "a_p, all p < 1000": a,
    "a_p, bad p only": np.where(bad, a, 0),
    "a_p, good p only": np.where(bad, 0, a),
    "all a_p and prod(-a_p)": np.c_[a, sign],
}
print("features                     accuracy   those")
for name, X in features.items():
    model = HistGradientBoostingClassifier(random_state=0)
    model.fit(X[train], w[train])
    right = model.predict(X[~train]) == w[~train]
    those = right[seen[~train]].mean()
    print(f"{name:27}{right.mean():9.4f}{those:9.4f}")

local = data["local"]
print(f"{'no model: -prod(-a_p)':27}{'':9}"
      f"{(local == w)[seen & ~train].mean():9.4f}")
small = np.array(PRIMES) < 100
good = np.where(bad, 0, data["a"])
S = -(good * np.log(PRIMES) / PRIMES)[:, small].sum(axis=1)
cut = np.median(S[train])
guess = np.where(S > cut, -1, 1)
right = (guess == w)[~train].mean()
print(f"{'no model: sum, p < 100':27}{right:9.4f}")
