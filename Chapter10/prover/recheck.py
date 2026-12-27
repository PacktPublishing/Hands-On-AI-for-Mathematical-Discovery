"""python -m prover.recheck runs/.../repair.jsonl

Give every proof in a log to Lean once more. No model is needed."""

import json
import sys

from .lean import check
from .tasks import tasks

by_name = {t.name: t for t in tasks()}
good = bad = 0
for path in sys.argv[1:]:
    for line in open(path):
        row = json.loads(line)
        if row["status"] == "proved":
            verdict = check(by_name[row["task"]], row["proof"])
            if verdict.status == "proved":
                good += 1
            else:
                bad += 1
                print(row["task"], row["chain"], verdict)
print(f"{good} proofs confirmed, {bad} not")
sys.exit(bad > 0)
