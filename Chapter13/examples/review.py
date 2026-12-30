"""Apply a reviewer's decisions to a finished run and print what
changed. decisions.json: [{"card": "K003", "decision": "approve"},
...]; for a survivors card the decision maps claims to tags.
Usage: python examples/review.py ROOT DECISIONS BY [--lucky]"""

import json
import sys
from collections import Counter

from common import HERE, system

root, path, by = sys.argv[1], sys.argv[2], sys.argv[3]
if "--lucky" in sys.argv:
    from dsys.critic import Critic
    from dsys.generate import Recorded
    from dsys.orchestrator import Orchestrator
    from dsys.policy import Policy
    from problems.lucky import Problem
    p = Problem()
    o = Orchestrator(p, Recorded([]), Critic(p),
                     Policy.load(HERE / "configs" / "lucky.json"),
                     root)
else:
    o = system(root)
before = Counter((r["verdict"], r["level"]) for r in o.table())
for d in json.loads((HERE / path).read_text()):
    if d["card"] not in o.decided:
        o.decide(d["card"], d["decision"], by)
after = Counter((r["verdict"], r["level"]) for r in o.table())
for key in sorted(set(before) | set(after)):
    print(f"{key[0]:9s} level {key[1]}: {before[key]:3d} -> "
          f"{after[key]:3d}")
tags = Counter(t for k in o.claims.values() for t in k["tags"])
print("tags: " + ", ".join(f"{n} {t}" for t, n in sorted(
    tags.items())))
(HERE / root / "table.json").write_text(json.dumps(o.table(),
                                                   indent=1))
print(f"last hash {o.ledger.prev[:16]}")
