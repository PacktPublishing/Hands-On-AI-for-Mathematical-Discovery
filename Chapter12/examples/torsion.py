"""3-torsion: how far from 4/3, and does the splitting of 2, 3, 5,
7 tell anything about it?"""

import numpy as np
from scipy.optimize import curve_fit

from common import load
from arith.stats import cells
from arith.theory import bst_constant

data = load("real")
D, h, t3 = data["D"], data["h"], 3.0 ** data["rank3"]
edges = np.array([1e5, 2e5, 5e5, 1e6, 2e6, 5e6, 1e7])
mean, se, x = [], [], []
for lo, hi in zip(edges, edges[1:]):
    s = (D >= lo) & (D < hi)
    mean.append(t3[s].mean())
    se.append(t3[s].std() / np.sqrt(s.sum()))
    x.append(np.mean(D[s] ** (-1 / 6)))   # mean of D^(-1/6)


def deficit(x, c):
    return 4 / 3 - c * x


(fit,), _ = curve_fit(deficit, x, mean, sigma=se)
c = bst_constant()
print(f"c from the theorem: {c:.4f}, fitted to the data: {fit:.4f}")
print(" range of D       mean |Cl(3)|      theorem")
for lo, hi, m, s, xx in zip(edges, edges[1:], mean, se, x):
    print(f"{lo:8.0e} {hi:7.0e}{m:9.4f} +- {s:.4f}"
          f"{deficit(xx, c):9.4f}")

print(" range of D      statistic         16 classes        p")
for lo, hi in ((1e5, 1e6), (1e6, 1e7)):
    s = (D >= lo) & (D < hi)
    for name, value, pick in (
            ("mean |Cl(3)|", t3, s),
            ("share of h = 3", h == 3, s & np.isin(h, (1, 3)))):
        m, p = cells(D, value, pick)
        print(f"{lo:.0e} to {hi:.0e}  {name:16}{m.min():.4f} to "
              f"{m.max():.4f}  {p:.2f}")
