"""The judge does not know the answer. It holds 30 levels that the
model has not seen, and a body is accepted if it predicts them."""

import json

import numpy as np

from .cases import HIDDEN, SHOWN
from .sandbox import run

TOLERANCE = 1e-4
NEEDED = SHOWN + HIDDEN + 1  # one more, as one may be missing


def judge(code, levels):
    """(accepted, message for the model, what was submitted)"""
    out, failed = run(code, levels[:SHOWN], NEEDED)
    if failed:
        return False, (f"{out[:4000]}\n\nThe program failed:\n"
                       f"{failed}").strip(), None
    printed, _, last = out.strip().rpartition("\n")
    ok, message, claim = verdict(json.loads(last), np.array(levels))
    return ok, f"{printed[:4000]}\n\n{message}".strip(), claim


def verdict(claim, levels):
    body = np.sort(claim["levels"])
    if len(body) < NEEDED:
        return False, (f"final_levels({NEEDED}) returned only "
                       f"{len(body)} levels."), claim
    gaps = [i for i in claim["missing"] if 0 < i <= SHOWN]
    if len(gaps) == 1:
        body = np.delete(body, gaps[0] - 1)
    error = np.abs(body[:len(levels)] / levels - 1)
    known, hidden = error[:SHOWN].max(), error[SHOWN:].max()
    claim["error"] = [float(known), float(hidden)]
    if len(gaps) < 2 and max(known, hidden) < TOLERANCE:
        return True, "Accepted.", claim
    note = (f"MISSING has {len(gaps)} positions, but at most one "
            "level is missing. It was ignored.\n"
            if len(gaps) > 1 else "")
    return False, (
        f"{note}Not accepted. The largest relative error of your "
        f"body is {known:.1e} on the levels that you know and "
        f"{hidden:.1e} on those that follow."), claim
