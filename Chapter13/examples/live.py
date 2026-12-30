"""The live run: gpt-oss-120b proposes lower bounds on lambda_1^2,
round by round, and each prompt reports what the system found in
the rounds before. Needs an OpenAI-compatible server, e.g. vLLM
(slurm/ch13_live.sbatch). Lean is left for the replay."""

import argparse
import json

from common import MODEL, HERE, system

from cg.llm import ask, bounds
from dsys.generate import BoundReader, Model
from problems.trees import llm_prompt

ap = argparse.ArgumentParser()
ap.add_argument("--url", default="http://localhost:8000/v1")
ap.add_argument("--model", default=MODEL)
ap.add_argument("--root", default="runs/live")
args = ap.parse_args()
PARAMS = {"temperature": 1.0, "top_p": 1.0, "max_tokens": 16384}


def complete(messages, seed):
    reply, raw = ask(args.url, args.model,
                     messages[0]["content"], seed, PARAMS)
    return reply, (raw.get("usage") or {}).get(
        "completion_tokens", 0)


o = system(args.root, config="configs/live.json", formal=False)
o.gen = Model(complete, lambda fb: llm_prompt(o.p.table, fb, 16),
              BoundReader(bounds, args.model))
rows = o.run(model=args.model, params=PARAMS)
steps = o.ledger.entries
rounds = [e["out"] for e in steps if e["step"] == "round"]
gens = [e for e in steps if e["step"] == "generate"]
for e, r in zip(gens, rounds):
    out = e["out"]
    print(f"round {out['round']}: {len(out['proposals']):2d} "
          f"proposed, {out['tokens']:6,} tokens, "
          f"{r['new']:2d} new survivors")
print(f"stopped: {o.stopped}")
print(f"{len(rows)} claims; " + ", ".join(
    f"{v} {k}" for k, v in sorted(
        __import__("collections").Counter(
            r["verdict"] for r in rows).items())))
(HERE / args.root / "table.json").write_text(
    json.dumps(rows, indent=1))
