"""One run of the evolutionary search against an OpenAI-compatible
server. Resumes if the run folder already has samples.jsonl."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, ".")
from ps.llm import client
from ps.search import Config, run

ap = argparse.ArgumentParser()
ap.add_argument("--url", default="http://localhost:8000/v1")
ap.add_argument("--model", default="openai/gpt-oss-120b")
ap.add_argument("--samples", type=int, default=2000)
ap.add_argument("--islands", type=int, default=4)
ap.add_argument("--weak", action="store_true",
                help="score with the weak evaluator")
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--out", required=True)
args = ap.parse_args()

cfg = Config(samples=args.samples, islands=args.islands,
             strict=not args.weak, seed=args.seed)
params = {"temperature": 1.0, "max_tokens": 4096,
          "reasoning_effort": "low"}
complete = client(args.url, args.model, params)
seed_code = Path("programs/star.py").read_text()
db = run(cfg, complete, seed_code, args.out)
score, code = db.best()
print(f"best score {score:.6f}\n{code}")
