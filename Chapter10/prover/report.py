"""python -m prover.report repair.jsonl fresh.jsonl"""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

KINDS = [
    ("unknown name", ("Unknown identifier", "Unknown constant",
                      "unknown identifier", "unknown constant",
                      "Invalid field", "does not contain")),
    ("syntax", ("unexpected", "expected token", "Invalid `⟨")),
    ("type mismatch", ("ype mismatch", "failed to synthesize")),
    ("unsolved goals", ("unsolved goals",)),
    ("rewrite failed", ("did not find", "motive is not",
                        "rewrite")),
    ("arithmetic failed", ("linarith failed", "omega could not",
                           "ring failed")),
    ("time limit", ("timeout", "maximum recursion")),
]


def kind(row):
    """Name the first error of an attempt."""
    if row["status"] != "error":
        return row["status"]
    first = row["message"].split("\nline ")[0]
    for name, signs in KINDS:
        if any(s in first for s in signs):
            return name
    return "other"


def read(path):
    chains = defaultdict(list)
    for line in open(path):
        row = json.loads(line)
        chains[row["task"], row["chain"]].append(row)
    for rows in chains.values():
        rows.sort(key=lambda r: r["round"])
    return chains


logs = [read(p) for p in sys.argv[1:]]
names = list(dict.fromkeys(t for log in logs for t, _ in log))
print((f"{'theorem':24}" + "".join(
    f"{Path(p).stem:15}" for p in sys.argv[1:])).rstrip())
for name in names:
    cells = ""
    for log in logs:
        runs = [rows for (t, _), rows in log.items() if t == name]
        won = sorted(r[-1]["round"] for r in runs
                     if r[-1]["status"] == "proved")
        cells += f"{len(won)}/{len(runs)}  " + \
            f"{' '.join(map(str, won)):10}"
    print(f"{name:24}{cells}".rstrip())
for path, log in zip(sys.argv[1:], logs):
    rows = [r for rows in log.values() for r in rows]
    won = {t for (t, _), c in log.items()
           if c[-1]["status"] == "proved"}
    print(f"\n{path}: {len(won)} theorems proved, {len(rows)} "
          f"replies, {sum(r['tokens'] for r in rows):,} tokens")
    for name, count in Counter(map(kind, rows)).most_common():
        print(f"  {count:5}  {name}")
