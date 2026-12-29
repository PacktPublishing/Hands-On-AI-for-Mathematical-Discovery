"""Grade the answers of the leak detective:

    python -m detective.grade LOG
"""

import json
import sys
from collections import Counter

from .cards import CARDS


def verdict(reply, card):
    """'right', 'wrong' or 'no line', by the last THEOREM line."""
    lines = [s for s in reply.splitlines()
             if s.strip().upper().startswith("THEOREM:")]
    if not lines:
        return "no line"
    named = lines[-1].split(":", 1)[1].strip().lower()
    right = any(w in named for w in card.accept)
    return "right" if right else "wrong"


def named(reply):
    """What the last THEOREM line names, or ''."""
    lines = [s for s in reply.splitlines()
             if s.strip().upper().startswith("THEOREM:")]
    return lines[-1].split(":", 1)[1].strip() if lines else ""


if __name__ == "__main__":
    log = [json.loads(s) for s in open(sys.argv[1])]
    cards = {c.name: c for c in CARDS}
    print("card       right  wrong  no line  most frequent name")
    for name, card in cards.items():
        mine = [r for r in log if r["card"] == name]
        v = Counter(verdict(r["reply"], card) for r in mine)
        top = Counter(named(r["reply"]).lower()[:24] for r in mine)
        names = top.most_common(1)[0][0] if top else ""
        print(f"{name:10}{v['right']:6}{v['wrong']:7}"
              f"{v['no line']:9}  {names}")
