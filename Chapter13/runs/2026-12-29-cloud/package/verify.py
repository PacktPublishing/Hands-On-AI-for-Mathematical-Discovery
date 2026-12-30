"""Check a discovery package without the system that made it: the
ledger's hash chain, every artifact against its name, every
counterexample certificate with the checker, and, given the Lean
project of Chapter 10, every formal proof. A census cannot be
checked from a file; the script says how many need recomputing.
Usage: python verify.py [--lean PATH_TO_CHAPTER10]"""

import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "checker"))

from trees_check import check  # noqa: E402


def digest(obj):
    text = json.dumps(obj, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def artifact(h):
    return json.loads((HERE / "artifacts" / h[:2]
                       / f"{h[2:]}.json").read_text())


def chain():
    prev, entries = "0" * 64, []
    for line in (HERE / "ledger.jsonl").read_text().splitlines():
        e = json.loads(line)
        body = {k: v for k, v in e.items()
                if k not in ("hash", "meter")}
        if e["prev"] != prev or digest(body) != e["hash"]:
            raise SystemExit(f"ledger broken at entry {e['seq']}")
        prev = e["hash"]
        entries.append(e)
    return entries


def lean(source, project):
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "Check.lean"
        f.write_text(source)
        r = subprocess.run(["lake", "env", "lean", str(f)],
                           cwd=project, capture_output=True,
                           text=True)
    out = r.stdout + r.stderr
    used = re.search(r"depends on axioms: \[([^\]]*)\]", out)
    ok = r.returncode == 0 and "error" not in out and used and {
        a.strip() for a in used.group(1).split(",")} <= {
        "propext", "Classical.choice", "Quot.sound"}
    return bool(ok)


def main():
    entries = chain()
    print(f"ledger: {len(entries)} entries, chain intact")
    files = list((HERE / "artifacts").glob("*/*.json"))
    for f in files:
        if digest(json.loads(f.read_text())) != \
                f.parent.name + f.stem:
            raise SystemExit(f"artifact {f.name} was changed")
    print(f"artifacts: {len(files)}, every one matches its name")
    certs = [e for e in entries if e["step"] == "certify-witness"
             and e["out"].get("evidence")]
    bad = [e["claim"] for e in certs
           if check(artifact(e["out"]["cert"])["claim"],
                    artifact(e["out"]["cert"]))[0] != "fails"]
    print(f"counterexamples: {len(certs) - len(bad)} of "
          f"{len(certs)} certificates confirmed by the checker")
    proofs = [e for e in entries if e["step"] == "formal"
              and e["out"]["result"] == "checked"]
    if "--lean" in sys.argv:
        project = sys.argv[sys.argv.index("--lean") + 1]
        ok = sum(lean(artifact(e["out"]["artifact"])["source"],
                      project) for e in proofs)
        print(f"Lean: {ok} of {len(proofs)} proofs checked again")
    else:
        print(f"Lean: {len(proofs)} proofs not checked "
              "(pass --lean PATH_TO_CHAPTER10)")
    census = [e for e in entries if e["step"] == "certify-census"
              and e["out"].get("evidence")]
    print(f"census: {len(census)} certified censuses, to be checked "
          "by\n        recomputing them; a file cannot prove them")
    for e in entries:
        if e["step"] == "decide":
            d = e["out"]["decision"]
            d = d if isinstance(d, str) else f"{len(d)} tags"
            print(f"decision: {e['out']['card']} "
                  f"{e['out']['kind']} -> {d} by {e['actor'][6:]}")
    if bad:
        raise SystemExit(f"certificates that fail: {bad}")


if __name__ == "__main__":
    main()
