"""python -m detective.run --out runs/main/detective.jsonl"""

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .cards import CARDS, QUESTION
from .model import client


def ask(complete, card, seed):
    """One answer to one card."""
    text, tokens = complete([{"role": "user", "content":
                              card.text + "\n\n" + QUESTION}], seed)
    return {"card": card.name, "seed": seed, "reply": text,
            "tokens": tokens}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:8000/v1")
    ap.add_argument("--model", default="openai/gpt-oss-120b")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    complete = client(args.url, args.model, {
        "temperature": 1.0, "max_tokens": 16384,
        "reasoning_effort": "medium"})
    jobs = [(c, s) for c in CARDS for s in range(args.samples)]
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(32) as pool, open(args.out, "w") as log:
        for row in pool.map(lambda j: ask(complete, *j), jobs):
            log.write(json.dumps(row) + "\n")
