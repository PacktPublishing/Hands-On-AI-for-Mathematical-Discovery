"""The benchmark run: every claim of Chapter 7 and the conjecture of
Aouchiche and Hansen, through the whole system, scored against the
oracle. Usage: python examples/bench.py ROOT [CONFIG]"""

import json
import sys
import time
from collections import Counter

from common import HERE, system

from bench.evaluate import score
from dsys.human import export

root = sys.argv[1]
config = sys.argv[2] if len(sys.argv) > 2 else "configs/bench.json"
t0 = time.perf_counter()
o = system(root, config=config)
rows = o.run()
seconds = time.perf_counter() - t0
reviews = Counter(e["out"]["verdict"] for e in o.ledger.entries
                  if e["step"] == "review")
print(f"{sum(reviews.values())} proposals: " + ", ".join(
    f"{n} {v}" for v, n in sorted(reviews.items())))
levels = Counter((r["verdict"], r["level"]) for r in rows)
for (verdict, level), n in sorted(levels.items()):
    print(f"  {n:3d} {verdict} at level {level}")
print("cards: " + ", ".join(f"{n} {k}" for k, n in sorted(
    Counter(c["kind"] for c in o.cards).items())))
labels = json.loads((HERE / "bench" / "labels.json").read_text())
s = score(o, labels["labels"], labels["checked_to"])
reach = min(o.pol.search[1], labels["checked_to"])
print(f"oracle: {len(s['contradicted'])} records contradicted, "
      f"{s['refuted_of_those']} of {s['fail_in_reach']} claims\n"
      f"        that fail with n <= {reach} refuted")
for cid, n in s["missed"]:
    print(f"  missed {cid}: {o.claims[cid]['text']}"
          f" (first fails at n = {n})")
print(f"{seconds:.0f} s, last hash {o.ledger.prev[:16]}")
out = HERE / root
(out / "table.json").write_text(json.dumps(rows, indent=1))
(out / "score.json").write_text(json.dumps(s, indent=1,
                                           default=str))
export(o.cards, o.decided, out / "cards.md")
