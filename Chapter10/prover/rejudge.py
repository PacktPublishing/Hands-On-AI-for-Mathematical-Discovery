"""python -m prover.rejudge runs/.../repair.jsonl

Judge every reply in a log again, for example after a change to the
judge, and count how the verdicts differ. The new verdicts go to
standard output as a log, the count to standard error."""

import json
import os
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from .lean import check
from .tasks import tasks

by_name = {t.name: t for t in tasks()}
rows = [json.loads(line) for path in sys.argv[1:]
        for line in open(path, encoding="utf-8")]
rows = [r for r in rows if r["proof"]]
with ThreadPoolExecutor(os.cpu_count()) as pool:
    new = list(pool.map(
        lambda r: check(by_name[r["task"]], r["proof"]), rows))
changes = Counter((r["status"], v.status)
                  for r, v in zip(rows, new))
for (before, after), count in changes.most_common():
    print(f"{count:5}  {before} -> {after}", file=sys.stderr)
for r, v in zip(rows, new):
    print(json.dumps({**r, "status": v.status,
                      "message": v.message}))
