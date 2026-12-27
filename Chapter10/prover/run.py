"""python -m prover.run --mode repair --out runs/x/repair.jsonl"""

import argparse

from .model import client
from .repair import run
from .tasks import tasks

ap = argparse.ArgumentParser()
ap.add_argument("--url", default="http://localhost:8000/v1")
ap.add_argument("--model", default="openai/gpt-oss-120b")
ap.add_argument("--chains", type=int, default=4)
ap.add_argument("--rounds", type=int, default=6)
ap.add_argument("--mode", default="repair",
                choices=["fresh", "repair", "lookup"])
ap.add_argument("--workers", type=int, default=16)
ap.add_argument("--only", nargs="*", help="names of theorems")
ap.add_argument("--out", required=True)
args = ap.parse_args()

complete = client(args.url, args.model, {
    "temperature": 1.0, "max_tokens": 16384,
    "reasoning_effort": "medium"})
chosen = [t for t in tasks()
          if not args.only or t.name in args.only]
run(chosen, complete, args.out, args.chains, args.rounds,
    args.mode, args.workers)
