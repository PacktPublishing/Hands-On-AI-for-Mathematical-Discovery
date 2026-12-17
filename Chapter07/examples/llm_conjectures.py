"""Ask a language model for lower bounds on lambda_1^2 in n and mu,
given the same data as the genetic program, and test every answer.
Needs an OpenAI-compatible server, e.g. vLLM (slurm/ch7_llm.sbatch).
With --replay FOLDER, the replies saved by an earlier run are
evaluated again, without a server."""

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
from cg.table import cached_table, pair_minima

ap = argparse.ArgumentParser()
ap.add_argument("--url", default="http://localhost:8000/v1")
ap.add_argument("--model", default="openai/gpt-oss-120b")
ap.add_argument("--samples", type=int, default=5)
ap.add_argument("--out", default="runs/llm")
ap.add_argument("--replay", help="folder with replies.jsonl")
args = ap.parse_args()
out = Path(args.replay or args.out)
out.mkdir(parents=True, exist_ok=True)

small, large = cached_table(16), cached_table(20, 17)
cols = pair_minima(small)
text = prompt(zip(cols["n"].astype(int), cols["mu"].astype(int),
                  cols["lambda1"] ** 2))
if args.replay:
    replies = [json.loads(line)
               for line in open(out / "replies.jsonl")]
else:
    (out / "prompt.txt").write_text(text)
    params = {"temperature": 1.0, "top_p": 1.0, "max_tokens": 16384}
    replies = []
    for seed in range(args.samples):
        reply, raw = ask(args.url, args.model, text, seed, params)
        replies.append({"seed": seed, "reply": reply,
                        "usage": raw.get("usage")})
        with open(out / "replies.jsonl", "a") as f:
            f.write(json.dumps(replies[-1]) + "\n")

n, mu = sp.symbols("n mu")
known = (n + 2 * mu - 3) / mu  # the bound of the genetic program
tally, records, rejected = Counter(), [], []
for r in replies:
    try:
        proposals = bounds(r["reply"])
    except Exception:
        tally["replies without readable JSON"] += 1
        continue
    for f in proposals:
        tally["bounds proposed"] += 1
        try:
            tree = parse(f, names=("n", "mu"))
        except ParseError:
            rejected.append(f)
            continue
        c = Conjecture("lambda1^2", ">=", f, args.model,
                       "minima over trees, n <= 16")
        g = gaps(c, cols)
        c.touch = int(np.sum(np.abs(g) <= 1e-9))
        if not np.all(g >= -1e-9):
            c.status = "false on the data in the prompt"
        else:
            test(c, large, "all trees, 17 <= n <= 20")
        tally[c.status.split(" (")[0]] += 1
        if sp.simplify(to_sympy(tree) - known) == 0:
            tally["equal to (n + 2*mu - 3)/mu"] += 1
        records.append(c)
save(records, out / "conjectures.jsonl")

tokens = [r["usage"]["completion_tokens"] for r in replies]
print(f"{len(replies)} replies, {sum(tokens):,} completion tokens")
tally["outside the grammar"] = len(rejected)
tally.setdefault("equal to (n + 2*mu - 3)/mu", 0)
for key, count in tally.items():
    print(f"{count:>4}  {key}")
print("outside the grammar:")
for f in rejected:
    print(f"  {f}")
for label, keep in (("hold", True), ("are false", False)):
    print(f"bounds that {label}, most pairs touched first:")
    seen = {}
    for c in sorted(records, key=lambda c: -c.touch):
        if c.status.startswith("holds") == keep:
            seen.setdefault(c.rhs.replace(" ", ""), c)
    for c in list(seen.values())[:3]:
        print(f"  lambda1^2 >= {c.rhs:<28} {c.touch:>3}")
