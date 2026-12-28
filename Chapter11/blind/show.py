"""python -m blind.show LOG CASE CHAIN: read one conversation."""

import json
import sys

path, case, chain = sys.argv[1:]
with open(path, encoding="utf-8") as log:
    row = next(r for r in map(json.loads, log)
               if (r["case"], r["chain"]) == (case, int(chain)))
for i, turn in enumerate(row["turns"], start=1):
    print(f"--- reply {i}: {turn.get('kind', 'answer')}, "
          f"{turn['tokens']} tokens\n{turn['reply']}")
    if "answer" in turn:
        print(f"--- answer\n{turn['answer']}")
