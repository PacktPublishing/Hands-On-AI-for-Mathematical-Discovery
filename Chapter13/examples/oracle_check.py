"""The oracle against the system's table: the same number of trees
for every n, and the same invariants up to 1e-9, compared as sorted
rows (the two programs visit the trees in different orders). Then
the labels the oracle gives the benchmark."""

import json
import subprocess
import tempfile
from collections import Counter

import numpy as np

from common import HERE

from bench.oracle import compile_oracle
from problems.trees import COUNTS, Table

table = Table(3, 16, HERE / "data")
worst = 0.0
with tempfile.TemporaryDirectory() as tmp:
    exe = compile_oracle(tmp)
    for n in range(3, 17):
        rows = np.frombuffer(subprocess.run(
            [str(exe), str(n)], capture_output=True,
            check=True).stdout).reshape(-1, 9)
        mine = table.rows[table.rows[:, 0] == n]
        assert len(rows) == len(mine) == COUNTS[n]
        key = [np.lexsort(np.round(a, 9).T[::-1])
               for a in (rows, mine)]
        worst = max(worst, float(np.abs(rows[key[0]]
                                        - mine[key[1]]).max()))
print(f"n = 3..16: {len(table.rows):,} trees in both, largest "
      f"difference {worst:.1e}")
data = json.loads((HERE / "bench" / "labels.json").read_text())
first = Counter(v["first_fail"] for v in data["labels"].values())
bands = {"fail at n <= 16": sum(v for k, v in first.items()
                                if k and k <= 16),
         "fail at 17 <= n <= 20": sum(v for k, v in first.items()
                                      if k and 17 <= k <= 20),
         "fail at 21 <= n <= 22": sum(v for k, v in first.items()
                                      if k and 21 <= k <= 22),
         "hold for n <= 22": first[None]}
print(f"{len(data['labels'])} distinct claims labelled:")
for k, v in bands.items():
    print(f"  {v:2d} {k}")
