"""The large run: does it show what predictions.json says?"""

import hashlib
import json
import os
from collections import Counter

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

from common import ROOT, load, rows
from murmur import compare, curve
from transfer import accuracy, features
from arith.fields import coefficients
from arith.genus import forbidden, odd_by_genus
from arith.labels import certified
from arith.stats import balanced, cells

path = ROOT / "predictions" / "predictions.json"
print("predictions.json, SHA-256",
      hashlib.sha256(path.read_bytes()).hexdigest()[:16])
pred = json.loads(path.read_text())
NEW = float(os.environ.get("CH12_NEW", 1e7))  # first unseen D


def report(name, ok, text):
    print(f"{'PASS' if ok else 'FAIL'}  {name:9} {text}")


data = load("real")
new = rows(data, data["D"] > NEW)
D, h = new["D"], new["h"]
parity = (odd_by_genus(new["n"], new["p1"], new["p2"])
          == (h % 2 == 1)).mean()
report("parity", parity == 1, f"{parity:.4%} of {len(D)} fields")
rng = np.random.default_rng(2)
ok = sum(certified(int(d)) for d in rng.choice(D, 2000, False))
report("certify", ok == 2000, f"{ok} of 2000 by bnfcertify")

SMALL = [2, 3, 5, 7, 11, 13]
keys = [tuple(int(a) for a in r) for r in coefficients(D, SMALL)]
bad = sum(forbidden(k, SMALL, int(d)) for k, d, x in
          zip(keys, D, h) if x % 2)
kind = Counter((k, "one" if x == 1 else "odd") for k, x in
               zip(keys, h) if x % 2)
gap = sum(1 for (k, t), n in kind.items()
          if t == "odd" and n >= 20 and kind[k, "one"] == 0)
report("zones", bad == 0 and gap == 0,
       f"odd h in a forced zone: {bad}, patterns without h = 1:"
       f" {gap}")

t3 = 3.0 ** new["rank3"]
p, m = pred["torsion"], t3.mean()
se = t3.std() / np.sqrt(len(t3))
report("torsion", abs(m - p["mean"]) <= p["tolerance"],
       f"mean |Cl(3)| = {m:.4f} +- {se:.4f}, predicted {p['mean']}")
ps = [cells(D, t3, D > 0)[1],
      cells(D, h == 3, np.isin(h, (1, 3)))[1]]
report("cells", min(ps) >= 0.01,
       "p = " + ", ".join(f"{q:.2f}" for q in ps))

old = rows(data, np.isin(data["h"], (1, 3)) & (data["D"] > 1e5))
both = rows(old, balanced(old["D"], old["h"]))
train = both["D"] < NEW
X = coefficients(both["D"])
model = HistGradientBoostingClassifier(random_state=0)
model.fit(X[train], both["h"][train])
acc = (model.predict(X[~train]) == both["h"][~train]).mean()
q = pred["onethree"]
report("onethree", abs(acc - q["accuracy"]) <= q["tolerance"],
       f"a_p alone: {acc:.4f} on {(~train).sum()} fields")

q = pred["murmur"]
M = int(os.environ.get("CH12_M", q["M"]))
m, _ = curve(M)
corr, scale, dev = compare(m, np.array(q["curve"]))
report("murmur", corr >= q["correlation"] and q["scale"][0] <= scale
       <= q["scale"][1] and dev <= q["deviation"],
       f"correlation {corr:.3f}, scale {scale:.3f}, "
       f"deviation {dev:.2f}")

big = load(f"curves-{M}")
semi = big["semi"]
right = (big["local"] == big["w"])[semi].mean()
report("rootno", right == 1, f"w = -prod(-a_p) for {right:.2%} of "
       f"{semi.sum()} semistable")
acc = accuracy(features(8192), features(M))
report("transfer", acc < pred["rootno"]["transfer below"],
       f"from 2^13 < N <= 2^14 to 2^{M.bit_length() - 1} < N <= "
       f"2^{M.bit_length()}: {acc:.4f}")
