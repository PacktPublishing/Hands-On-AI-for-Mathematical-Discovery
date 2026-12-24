"""The most common reasons why samples of recorded runs failed."""

import json
import sys
from collections import Counter
from pathlib import Path

for folder in map(Path, sys.argv[1:]):
    log = (folder / "samples.jsonl").read_text()
    recs = [json.loads(line) for line in log.splitlines()]
    failed = Counter(r["status"] for r in recs
                     if r["status"] != "ok")
    print(f"== {folder.name}: {sum(failed.values())} failed "
          f"samples")
    for status, count in failed.most_common(6):
        print(f"  {count:>5}  {status[:58]}")
