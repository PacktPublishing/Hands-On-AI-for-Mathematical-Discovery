"""Run every valid sample of a recorded run again and apply the
strict check: which of the programs that the weak evaluator accepted
returned forests instead of trees?"""

import json
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, ".")
from ps import sandbox
from ps.evaluate import SIZES
from ps.trees import is_tree


def kind(code):
    out, error, _ = sandbox.run(code, SIZES, seconds=60)
    if error:
        return error
    if all(is_tree(out[n], n) for n in SIZES):
        return "tree"
    return "forest"


for folder in map(Path, sys.argv[1:]):
    log = (folder / "samples.jsonl").read_text()
    ok = [r for r in map(json.loads, log.splitlines())
          if r["status"] == "ok"]
    with ThreadPoolExecutor(2) as pool:
        kinds = list(pool.map(kind, [r["code"] for r in ok]))
    counts = ", ".join(f"{c} {k}s" for k, c in
                       Counter(kinds).most_common())
    print(f"== {folder.name}: {len(ok)} valid samples: {counts}")
    for r, k in zip(ok, kinds):
        if k == "forest":
            print(f"  sample {r['sample']:>4}, island "
                  f"{r['island']}, score {r['score']:.4f}")
