"""Label the claims of any run with the oracle and score the run:
soundness and completeness as for the benchmark. The labels go to
OUT. Usage: python examples/score_run.py RUN OUT [TOP]"""

import json
import sys
import tempfile

from common import HERE, system

from bench.evaluate import score
from bench.oracle import labels

run, out = sys.argv[1], HERE / sys.argv[2]
top = int(sys.argv[3]) if len(sys.argv) > 3 else 22
o = system(run, config="configs/live.json", formal=False)
texts = sorted({k["text"] for k in o.claims.values()})
with tempfile.TemporaryDirectory() as tmp:
    lab = labels(texts, top, tmp)
out.mkdir(parents=True, exist_ok=True)
(out / "labels.json").write_text(json.dumps(
    {"checked_to": top, "labels": lab}, indent=1, sort_keys=True))
s = score(o, lab, top)
print(f"oracle: {len(s['contradicted'])} records contradicted, "
      f"{s['refuted_of_those']} of {s['fail_in_reach']} claims\n"
      f"        that fail with n <= {min(o.pol.search[1], top)} "
      "refuted")
for cid, n in s["missed"]:
    print(f"  missed {cid}: {o.claims[cid]['text']}"
          f" (first fails at n = {n})")
