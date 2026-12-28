"""python -m blind.recheck runs/main/tools.jsonl

Give every accepted program in a log to the judge once more."""

import json
import sys

from .cases import cases
from .gate import judge
from .talk import program

levels = {c.name: c.levels for c in cases()}
good = bad = 0
with open(sys.argv[1], encoding="utf-8") as log:
    for row in map(json.loads, log):
        last = row["turns"][-1]
        if last.get("accepted"):
            code = program(last["reply"])
            if judge(code, levels[row["case"]])[0]:
                good += 1
            else:
                bad += 1
                print("not confirmed:", row["case"], row["chain"])
print(f"{good} confirmed, {bad} not")
