"""The table of the fault runs: what each fault changed, and which
part of the system noticed it. Usage: python examples/fault_table.py
FOLDER (with faults.json from faults.run)"""

import json
import sys
from pathlib import Path

import common  # noqa: F401  (puts the chapter on the path)

from dsys.ledger import Ledger
from faults.catalog import FAULTS

folder = Path(sys.argv[1])
runs = json.loads((folder / "faults.json").read_text())


def templates(name):
    """The template hashes that reached a person in a run."""
    if not (folder / name / "ledger.jsonl").exists():
        return set()
    return {e["out"]["card"]["facts"]["template"]
            for e in Ledger(folder / name).entries
            if e["step"] == "escalate"
            and e["out"]["card"]["kind"] == "template"}


def noticed(name, run, clean):
    extra = {k: n - clean["cards"].get(k, 0)
             for k, n in run["cards"].items()}
    parts = [f"{n} {k}" for k, n in sorted(extra.items()) if n > 0]
    parts += [f"{n} refused" for n in run["refused"].values()]
    if templates(name) - templates("clean"):
        parts.append("template card for a new hash")
    return ", ".join(parts) or "nothing"


print(f"{'':3s} {'noticed':30s} {'wrong':>5s} {'back':>5s} "
      f"{'diff':>5s} {'refuted':>8s}")
for name in FAULTS:
    run = runs[name]
    clean = runs["F8-clean" if name == "F8" else "clean"]
    changed = sum(clean["table"].get(k) != v
                  for k, v in run["table"].items())
    a, b = run["refuted_in_reach"], clean["refuted_in_reach"]
    print(f"{name:3s} {noticed(name, run, clean):30s} "
          f"{len(run['contradicted']):5d} "
          f"{run.get('withdrawn', 0):5d} {changed:5d} "
          f"{f'{a}/{b}':>8s}")
