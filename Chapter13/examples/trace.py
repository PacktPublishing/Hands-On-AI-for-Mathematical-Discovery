"""Observability from the ledger alone: where the time went, how
much was checked, and what reached a person.
Usage: python examples/trace.py RUN"""

import sys
from collections import defaultdict

from common import HERE

from dsys.ledger import Ledger

entries = Ledger(HERE / sys.argv[1]).entries
seconds, count = defaultdict(float), defaultdict(int)
for e in entries:
    seconds[e["step"]] += e["meter"].get("s", 0.0)
    count[e["step"]] += 1
total = sum(seconds.values())
print(f"{'step':16s} {'entries':>7s} {'seconds':>8s} {'share':>6s}")
for step in sorted(seconds, key=seconds.get, reverse=True):
    print(f"{step:16s} {count[step]:7d} {seconds[step]:8.1f} "
          f"{seconds[step] / total:6.1%}")
rows = sum(e["out"].get("rows", 0) for e in entries
           if e["step"] in ("support", "census"))
seen = sum(e["out"].get("rows", 0) for e in entries
           if e["step"] == "search")
print(f"trees: {rows:,} in censuses, {seen:,} candidates"
      " in searches")
refused = sum(len(e["out"].get("refused", [])) for e in entries)
cards = sum(e["step"] == "escalate" for e in entries)
print(f"evidence refused by a gate: {refused}; cards: {cards}")
