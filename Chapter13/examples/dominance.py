"""Which surviving bounds lambda1^2 >= f(n, mu) follow from another
survivor? A bound follows from g if f(n, mu) <= g(n, mu) on every
pair that trees have (1 <= mu <= n/2), checked here for n <= 2000;
a numerical check, not a proof. Usage: python examples/dominance.py
RUN"""

import json
import sys

import numpy as np

from common import HERE

from cg.expr import evaluate, parse

rows = json.loads((HERE / sys.argv[1] / "table.json").read_text())
alive = [r for r in rows if r["verdict"] == "holds"]
n = np.concatenate([np.full(k // 2, k) for k in range(3, 2001)])
mu = np.concatenate([np.arange(1, k // 2 + 1)
                     for k in range(3, 2001)])
cols = {"n": n.astype(float), "mu": mu.astype(float)}
f = {r["id"]: evaluate(parse(r["claim"].split(">=", 1)[1]), cols)
     for r in alive}
implied = {a: [b for b in f if b != a
               and np.all(f[a] <= f[b] + 1e-12)
               and not np.all(f[b] <= f[a] + 1e-12)] for a in f}
top = [a for a in f if not implied[a]]
print(f"{len(alive)} survivors; {len(f) - len(top)} follow from "
      f"another survivor, {len(top)} do not,\nlambda1^2 >= ...")
for a in top:
    claim = next(r["claim"] for r in alive if r["id"] == a)
    weaker = sum(a in implied[b] for b in f)
    print(f"  {a} {claim.split('>=', 1)[1].strip():36s} "
          f"implies {weaker}")
