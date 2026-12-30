"""The Lean gate: write the source, let the kernel of Lean check it
inside the project of Chapter 10, and keep what Lean printed."""

import os
import re
import subprocess
import tempfile
from pathlib import Path

from .book import ROOT

PROJECT = ROOT / "Chapter10"
AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def check(source, name, timeout=600):
    """'checked' if Lean reports no error and the refutation rests
    on the three standard axioms only; else 'failed' or 'timeout'.
    Lean's output is kept: warnings are recorded, not judged."""
    env = os.environ | {"MATHLIB_NO_CACHE_ON_UPDATE": "1"}
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / f"{name}.lean"
        f.write_text(source)
        try:
            r = subprocess.run(["lake", "env", "lean", str(f)],
                               cwd=PROJECT, env=env,
                               timeout=timeout,
                               capture_output=True, text=True)
        except subprocess.TimeoutExpired:
            return "timeout", ""
        out = (r.stdout + r.stderr).strip().replace(str(f), f.name)
    used = re.search(r"depends on axioms: \[([^\]]*)\]", out)
    axioms = {a.strip() for a in used.group(1).split(",")} \
        if used else None
    bad = (r.returncode != 0 or "error" in out or axioms is None
           or not axioms <= AXIOMS)
    return ("failed" if bad else "checked"), out


def gate(formalize):
    """A function (claim, certificate, id) -> result for the
    orchestrator, from a problem's formalizer."""
    def run(c, cert, cid):
        res = formalize(c, cert, cid)
        if "source" not in res:
            return res
        res["status"], res["output"] = check(res["source"], cid)
        return res
    return run
