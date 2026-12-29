"""A model for the root number, trained on one range of conductors
and tested on another."""

import numpy as np
from sklearn.linear_model import LogisticRegression

from common import load
from arith.curves import PRIMES


def features(M):
    """a_p / sqrt(p) at the good primes p < 1000, and w."""
    d = load(f"curves-{M}")
    bad = d["N"][:, None] % np.array(PRIMES) == 0
    return np.where(bad, 0, d["a"]) / np.sqrt(PRIMES), d["w"]


def fit(X, w):
    return LogisticRegression(max_iter=3000).fit(X, w)


def accuracy(train, test):
    return (fit(*train).predict(test[0]) == test[1]).mean()


if __name__ == "__main__":
    small, large = features(2048), features(8192)
    half = load("curves-8192")["N"] <= 12288
    X, w = large
    first = X[half], w[half]
    second = X[~half], w[~half]
    print(f"2^13 < N <= 2^14, both halves: "
          f"{accuracy(first, second):.4f}")
    print(f"from 2^11 < N <= 2^12 to 2^13 < N <= 2^14: "
          f"{accuracy(small, large):.4f}")
    print(f"from 2^13 < N <= 2^14 to 2^11 < N <= 2^12: "
          f"{accuracy(large, small):.4f}")
