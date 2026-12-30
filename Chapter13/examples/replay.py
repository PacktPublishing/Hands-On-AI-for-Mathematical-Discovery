"""Replay a run from its ledger: the generator's stored output
round by round, every other step computed again. Prints whether
the verdicts, the levels and the last hash agree.
Usage: python examples/replay.py RUN NEW_ROOT [CONFIG] [--lean]"""

import json
import sys

from common import HERE, MODEL, system

from cg.llm import bounds
from dsys.generate import BoundReader, Replay, load_raws
from dsys.ledger import Ledger, Store

old, new = HERE / sys.argv[1], sys.argv[2]
config = next((a for a in sys.argv[3:] if a.endswith(".json")),
              "configs/live.json")
lean = "--lean" in sys.argv
first = Ledger(old)
gen = Replay(load_raws(Store(old), first.entries),
             BoundReader(bounds, MODEL))
o = system(new, config=config, formal=lean, generator=gen)
start = first.entries[0]["out"]
o.run(**{k: v for k, v in start.items()
         if k not in ("policy", "problem", "book")})
a = {r["claim"]: (r["verdict"], r["level"])
     for r in json.loads((old / "table.json").read_text())}
b = {r["claim"]: (r["verdict"], r["level"]) for r in o.table()}
same = sum(a.get(k) == v for k, v in b.items())
print(f"{len(a)} claims before, {len(b)} now, {same} with the same"
      " verdict and level")
print("last hash", "equal" if first.prev == o.ledger.prev
      else "different", f"({o.ledger.prev[:16]})")
(HERE / new / "table.json").write_text(json.dumps(o.table(),
                                                  indent=1))
