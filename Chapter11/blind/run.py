"""python -m blind.run --mode tools --out runs/main/tools.jsonl"""

import argparse
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .cases import cases
from .model import client
from .talk import alone, with_tools


def campaign(ask, chosen, out, chains, workers):
    """Run all conversations at once and log each when it is over.
    Conversations that the log holds are not repeated."""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = {(r["case"], r["chain"]) for r in map(
        json.loads, out.read_text().splitlines())} \
        if out.exists() else set()
    jobs = [(c, n) for n in range(chains) for c in chosen
            if (c.name, n) not in done]
    lock = threading.Lock()
    with ThreadPoolExecutor(workers) as pool, out.open("a") as log:
        def one(job):
            case, n = job
            turns = ask(case, 1000 * n)
            with lock:
                log.write(json.dumps({"case": case.name, "chain": n,
                                      "turns": turns}) + "\n")
                log.flush()
        list(pool.map(one, jobs))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:8000/v1")
    ap.add_argument("--model", default="openai/gpt-oss-120b")
    ap.add_argument("--mode", choices=["alone", "tools"],
                    default="tools")
    ap.add_argument("--chains", type=int, default=4)
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--only", nargs="*", help="names of cases")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    complete = client(args.url, args.model, {
        "temperature": 1.0, "max_tokens": 16384,
        "reasoning_effort": "medium"})
    talk = alone if args.mode == "alone" else with_tools
    campaign(lambda case, seed: talk(case, complete, seed),
             [c for c in cases()
              if not args.only or c.name in args.only],
             args.out, args.chains, args.workers)
