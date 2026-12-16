"""Ask a language model for lower bounds on lambda_1^2 in n and mu,
given the same data as the genetic program, and test every answer.
Needs an OpenAI-compatible server, e.g. vLLM (slurm/ch7_llm.sbatch)."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, ".")
import numpy as np
import sympy as sp

from cg.expr import ParseError, parse, to_sympy
from cg.llm import ask, bounds, prompt
from cg.record import Conjecture, gaps, save, test
from cg.table import cached_table, columns, pair_minima

ap = argparse.ArgumentParser()
ap.add_argument("--url", default="http://localhost:8000/v1")
ap.add_argument("--model", default="openai/gpt-oss-120b")
ap.add_argument("--samples", type=int, default=5)
ap.add_argument("--out", default="runs/llm")
args = ap.parse_args()
out = Path(args.out)
out.mkdir(parents=True, exist_ok=True)

small, large = cached_table(16), cached_table(20, 17)
cols = pair_minima(small)
text = prompt(zip(cols["n"].astype(int), cols["mu"].astype(int),
                  cols["lambda1"] ** 2))
(out / "prompt.txt").write_text(text)
params = {"temperature": 1.0, "top_p": 1.0, "max_tokens": 16384}
n, mu = sp.symbols("n mu")
known = (n + 2 * mu - 3) / mu  # the bound of the genetic program
tally, records, distinct = Counter(), [], {}
for seed in range(args.samples):
    reply, raw = ask(args.url, args.model, text, seed, params)
    with open(out / "replies.jsonl", "a") as f:
        f.write(json.dumps({"seed": seed, "reply": reply,
                            "usage": raw.get("usage")}) + "\n")
    try:
        proposals = bounds(reply)
    except Exception:
        tally["reply without readable JSON"] += 1
        continue
    for f in proposals:
        tally["proposed"] += 1
        try:
            tree = parse(f, names=("n", "mu"))
        except ParseError:
            tally["outside the grammar"] += 1
            continue
        c = Conjecture("lambda1^2", ">=", f, args.model,
                       "minima over trees, n <= 16")
        g = gaps(c, cols)
        c.touch = int(np.sum(np.abs(g) <= 1e-9))
        if not np.all(g >= -1e-9):
            c.status = "false on the data it was given"
        else:
            test(c, large, "all trees, 17 <= n <= 20")
        tally[c.status.split(" (")[0]] += 1
        expr = sp.simplify(to_sympy(tree))
        if sp.simplify(expr - known) == 0:
            tally["equal to (n + 2*mu - 3)/mu"] += 1
        records.append(c)
        distinct.setdefault(str(expr), c)
save(records, out / "conjectures.jsonl")
for key, count in tally.items():
    print(f"{count:>4}  {key}")
print(f"{len(distinct):>4}  distinct readable bounds; the sharpest:")
for c in sorted(distinct.values(), key=lambda c: -c.touch)[:5]:
    print(f"{c.rhs:<34} pairs touched {c.touch:>2}  {c.status}")
