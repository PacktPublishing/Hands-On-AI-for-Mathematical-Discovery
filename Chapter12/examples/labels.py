"""Before learning anything: are the labels right?"""

import numpy as np

from common import load
from arith.genus import odd_by_genus
from arith.labels import certified, forms

rng = np.random.default_rng(1)
real = load("real")
odd = odd_by_genus(real["n"], real["p1"], real["p2"])
agree = (odd == (real["h"] % 2 == 1)).mean()
print(f"parity of h as genus theory says: {agree:.4%} of "
      f"{len(odd)} real fields")
sample = rng.choice(real["D"], 2000, replace=False)
ok = sum(certified(int(D)) for D in sample)
print(f"certified by bnfcertify: {ok} of {len(sample)} real fields")

imag = load("imaginary")
pick = rng.choice(np.flatnonzero(imag["D"] < -4), 1000, False)
same = sum(forms(int(imag["D"][i])) == imag["h"][i] for i in pick)
print(f"h = number of reduced forms: {same} of 1000 imaginary "
      f"fields")

for M in (2048, 4096, 8192):
    c = load(f"curves-{M}")
    same = (c["w"] == (-1) ** c["rank"]).mean()
    print(f"N in ({M}, {2 * M}]: w = (-1)^rank for {same:.2%} of "
          f"{c['count']} classes")
