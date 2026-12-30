"""Labels from the oracle: for every claim, the smallest n <= top
at which some tree violates it. The claims are evaluated through
SymPy and lambdify, not through the evaluator of Chapter 7 that
the system uses. Usage: python -m bench.oracle 22"""

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import sympy as sp

from dsys import book

book.use()

from cg.expr import parse, to_sympy  # noqa: E402
from cg.invariants import NAMES  # noqa: E402

HERE = Path(__file__).resolve().parent
TOL = 1e-9


def compile_oracle(folder):
    exe = Path(folder) / "oracle"
    subprocess.run(["gcc", "-O2", "-o", str(exe),
                    str(HERE / "oracle.c"), "-lm"], check=True)
    return exe


def gap_function(text):
    for sense in (">=", "<="):
        if sense in text:
            lhs, rhs = (to_sympy(parse(s.strip()))
                        for s in text.split(sense))
            gap = lhs - rhs if sense == ">=" else rhs - lhs
            syms = [sp.Symbol(x) for x in NAMES]
            return sp.lambdify(syms, gap, "numpy")
    raise ValueError(text)


def labels(texts, top, folder):
    exe = compile_oracle(folder)
    funcs = {t: gap_function(t) for t in texts}
    out = {t: {"first_fail": None, "count": 0} for t in texts}
    for n in range(3, top + 1):
        rows = np.frombuffer(subprocess.run(
            [str(exe), str(n)], capture_output=True,
            check=True).stdout).reshape(-1, 9)
        with np.errstate(all="ignore"):
            for t, f in funcs.items():
                if out[t]["first_fail"] is not None:
                    continue
                g = np.broadcast_to(f(*rows.T), (len(rows),))
                bad = int(np.sum(~(g >= -TOL)))
                if bad:
                    out[t] = {"first_fail": n, "count": bad}
        print(f"n = {n}: {len(rows):,} trees", flush=True)
    return out


def one_tree(par, folder):
    """The oracle's invariants of one tree, as a dict."""
    exe = compile_oracle(folder)
    text = " ".join(map(str, par))
    vals = subprocess.run([str(exe), "-"], input=text, text=True,
                          capture_output=True, check=True).stdout
    return dict(zip(NAMES, map(float, vals.split())))


def main(top):
    from bench.claims import raw
    from cg.llm import bounds
    from dsys.generate import BoundReader
    texts, _ = BoundReader(bounds, "").read(raw())
    good = []
    for t, _ in texts:
        try:
            gap_function(t)
            good.append(t)
        except Exception:  # outside the grammar: no label
            pass
    with tempfile.TemporaryDirectory() as tmp:
        result = labels(sorted(set(good)), top, tmp)
    data = {"checked_to": top, "labels": result}
    text = json.dumps(data, indent=1, sort_keys=True)
    (HERE / "labels.json").write_text(text + "\n")
    print("sha256", hashlib.sha256((text + "\n").encode())
          .hexdigest())


if __name__ == "__main__":
    main(int(sys.argv[1]))
