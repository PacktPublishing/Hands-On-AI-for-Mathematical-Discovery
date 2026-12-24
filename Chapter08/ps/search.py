"""The loop: choose an island and two of its programs, ask the model
for a better version, run it in the sandbox, score it, and keep it
if it is valid. Every sample is logged, accepted or not, so a run
can be audited afterwards and resumed after an interruption."""

import hashlib
import json
import random
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path

from . import sandbox
from .database import Database
from .evaluate import SIZES, evaluate
from .prompt import build, extract


@dataclass
class Config:
    samples: int = 2000       # completions to request in total
    islands: int = 4
    batch: int = 32           # completions per round
    strict: bool = True       # the evaluator; False: the weak one
    seed: int = 0
    reset_every: int = 400
    seconds: int = 10         # CPU limit per program run


def signature(values):
    """Programs with the same values on all sizes form a cluster."""
    key = json.dumps({n: round(v, 9) for n, v in values.items()})
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def score_code(code, cfg):
    """Run and score one program: a dict for the log."""
    if code is None:
        return {"status": "no code in reply"}
    outputs, error, wall = sandbox.run(code, SIZES,
                                       seconds=cfg.seconds)
    if error:
        return {"status": error, "seconds": round(wall, 2)}
    r = evaluate(outputs, SIZES, strict=cfg.strict)
    return {"status": r.status, "seconds": round(wall, 2),
            "values": r.values, "score": r.score}


def replay(log_path, db):
    """Register the valid samples of an interrupted run and drop a
    last line that was cut off; returns the number of samples."""
    recs = []
    for line in log_path.read_text().splitlines():
        try:
            recs.append(json.loads(line))
        except ValueError:  # cut off by the interruption
            break
    log_path.write_text("".join(json.dumps(r) + "\n"
                                for r in recs))
    for done, rec in enumerate(recs, 1):
        if rec.get("score") is not None:
            values = {int(n): v for n, v in rec["values"].items()}
            db.register(rec["island"], signature(values),
                        rec["score"], rec["code"])
        db.maybe_reset(done)
    return len(recs)


def run(cfg, complete, seed_code, out):
    """complete(prompts, seeds) -> [(reply, tokens)]; seed_code is
    the first program of every island; out is the run's folder."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "config.json").write_text(json.dumps(asdict(cfg)))
    rng = random.Random(cfg.seed)
    db = Database(cfg.islands, rng, reset_every=cfg.reset_every)
    first = score_code(seed_code, cfg)
    db.seed(signature(first["values"]), first["score"], seed_code)
    log_path = out / "samples.jsonl"
    done = replay(log_path, db) if log_path.exists() else 0
    with open(log_path, "a") as log, ThreadPoolExecutor(8) as pool:
        while done < cfg.samples:
            k = min(cfg.batch, cfg.samples - done)
            jobs = [db.prompt() for _ in range(k)]
            prompts = [build(progs) for _, progs in jobs]
            seeds = [cfg.seed * 10**6 + done + j
                     for j in range(len(jobs))]
            t0 = time.time()
            replies = complete(prompts, seeds)
            if not any(tokens for _, tokens in replies):
                raise RuntimeError("no replies; is the server up?")
            codes = [extract(reply, len(progs)) for (_, progs),
                     (reply, _) in zip(jobs, replies)]
            results = list(pool.map(lambda c: score_code(c, cfg),
                                    codes))
            for (i, progs), (_, tokens), code, res in zip(
                    jobs, replies, codes, results):
                done += 1
                if res.get("score") is not None:
                    db.register(i, signature(res["values"]),
                                res["score"], code)
                rec = {"sample": done, "island": i,
                       "parents": [s for s, _ in progs],
                       "tokens": tokens, "code": code, **res,
                       "start": round(t0, 1),
                       "time": round(time.time() - t0, 1)}
                log.write(json.dumps(rec) + "\n")
                db.maybe_reset(done)
            log.flush()
    return db
