"""A discovery package: everything a reader needs to check a run's
results without the generator, the model, or a GPU. Usage:
python -m package.make RUN OUT"""

import json
import platform
import shutil
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from dsys import book
from dsys.ledger import Ledger, Store

HERE = Path(__file__).resolve().parent
VENDOR = {"cg/__init__.py": "Chapter07", "cg/expr.py": "Chapter07",
          "cg/invariants.py": "Chapter07",
          "cert/check.py": "Chapter09",
          "trees_check.py": "Chapter13/problems"}
PACKAGES = ("numpy", "sympy", "python-flint", "numba", "scipy")


def environment():
    found = {}
    for name in PACKAGES:
        try:
            found[name] = version(name)
        except PackageNotFoundError:
            pass
    return {"python": platform.python_version(),
            "platform": platform.platform(), "packages": found}


def build(run, out):
    run, out = Path(run), Path(out)
    ledger, store = Ledger(run), Store(run)
    if out.exists():
        shutil.rmtree(out)
    (out / "checker").mkdir(parents=True)
    shutil.copy(ledger.path, out / "ledger.jsonl")
    wanted = set()
    for e in ledger.entries:  # every artifact the ledger names
        text = json.dumps(e["out"])
        wanted |= {h for h in store.root.glob("*/*.json")
                   if h.parent.name + h.stem in text}
    for f in wanted:
        dest = out / "artifacts" / f.parent.name / f.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(f, dest)
    for rel, chapter in VENDOR.items():
        dest = out / "checker" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(book.ROOT / chapter / rel, dest)
    shutil.copy(HERE / "verify.py", out / "verify.py")
    start = ledger.entries[0]["out"]
    manifest = {"policy": start["policy"], "book": start["book"],
                "environment": environment(),
                "last_hash": ledger.prev}
    (out / "manifest.json").write_text(json.dumps(manifest,
                                                  indent=1))
    table = run / "table.json"
    if table.exists():
        shutil.copy(table, out / "claims.json")
    return len(wanted)


if __name__ == "__main__":
    n = build(sys.argv[1], sys.argv[2])
    print(f"{n} artifacts packed into {sys.argv[2]}")
