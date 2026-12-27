"""python -m prover.show LOG THEOREM [CHAIN ROUND]

Print the first proof of a theorem in a log, or the message that
Lean gave for one attempt."""

import json
import sys

path, name, *which = sys.argv[1:]
rows = [json.loads(x) for x in open(path, encoding="utf-8")]
rows = [r for r in rows if r["task"] == name]
if which:
    chain, number = map(int, which)
    print(next(r["message"] for r in rows
               if (r["chain"], r["round"]) == (chain, number)))
else:
    print(next(r["proof"] for r in rows if r["status"] == "proved"))
