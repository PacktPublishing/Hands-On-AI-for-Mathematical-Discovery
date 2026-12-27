"""Three ways to spend the same number of replies on a theorem.

fresh:  every attempt starts from the statement alone
repair: the model sees its last attempt and Lean's answer
lookup: like repair, and unknown names come with similar ones"""

import json
import re
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .lean import check
from .names import index, lookup

TASK = """Prove a theorem in Lean 4.37.1 with Mathlib v4.37.1.
This is the file so far:

```lean
{before}{statement}  -- your proof
```

Reply with the tactics that belong after ":= by" and nothing else,
in one ```lean code block. Do not repeat the statement or the "by".
Start every tactic of the outer level in the first column. Do not
use sorry, axioms, native_decide, or further declarations. No
library contains this theorem, so it cannot be cited.
"""

REPAIR = """
Your last attempt was:

```lean
{proof}
```

Lean rejects it. Line 1 is the first line of your proof:

{message}
{hints}
Find the cause and reply with a complete corrected proof."""


def extract(reply):
    """The last code block, without the statement if it is there."""
    blocks = re.findall(r"```(?:lean4?)?[ \t]*\n(.*?)```", reply,
                        re.S)
    proof = blocks[-1] if blocks else ""
    # a comment and the statement may come first
    if re.match(r"\s*(/-.*?-/\s*)?theorem\b", proof, re.S):
        proof = proof.partition(":= by")[2]
    return proof.strip("\n")


def ask_once(task, complete, seed, last=None):
    """One reply and its verdict; `last` is what to repair."""
    prompt = TASK.format(before=task.before,
                         statement=task.statement)
    if last is not None:
        prompt += REPAIR.format(proof=last["proof"],
                                message=last["message"][:3000],
                                hints=last["hints"])
    reply, tokens = complete(prompt, seed)
    proof = extract(reply)
    if not proof:
        status, message = "empty", "no code block in the reply"
    else:
        verdict = check(task, proof)
        status, message = verdict.status, verdict.message
    return {"task": task.name, "seed": seed, "tokens": tokens,
            "status": status, "message": message, "proof": proof,
            "hints": ""}


def chain(task, complete, number, rounds, mode):
    """Up to `rounds` replies; stops at the first proof."""
    last = None
    for r in range(rounds):
        seed = 1000 * number + r
        last = ask_once(task, complete, seed,
                        None if mode == "fresh" else last)
        if mode == "lookup" and r + 1 < rounds:
            last["hints"] = lookup(task, last["message"])
        yield {"chain": number, "round": r + 1, **last}
        if last["status"] == "proved":
            return


def run(tasks, complete, out, chains=4, rounds=6, mode="repair",
        workers=16):
    """Run all chains at once and log every reply. Chains that the
    log has up to their end are not run again."""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(x) for x in out.read_text().splitlines()] \
        if out.exists() else []
    done = {(r["task"], r["chain"]) for r in rows
            if r["status"] == "proved" or r["round"] == rounds}
    rows = [r for r in rows if (r["task"], r["chain"]) in done]
    with out.open("w") as log:
        log.writelines(json.dumps(r) + "\n" for r in rows)

    jobs = [(t, c) for c in range(chains) for t in tasks
            if (t.name, c) not in done]
    if mode == "lookup":
        index()  # once, before the threads start
    lock = threading.Lock()
    with ThreadPoolExecutor(workers) as pool, out.open("a") as log:
        def one(job):
            task, number = job
            for row in chain(task, complete, number, rounds, mode):
                with lock:
                    log.write(json.dumps(row) + "\n")
                    log.flush()
        list(pool.map(one, jobs))
