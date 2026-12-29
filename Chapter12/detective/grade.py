"""Grade the answers of the leak detective:

    python -m detective.grade LOG
"""

import json
import sys
from collections import Counter

from .cards import CARDS


DASHES = dict.fromkeys(map(ord, "\u2010\u2011\u2012\u2013\u2014"),
                       "-")


def named(reply):
    """What the last THEOREM line names, without markdown and with
    plain hyphens, or None if there is no such line."""
    text = reply.translate(DASHES).replace("*", "").replace("`", "")
    lines = [s for s in text.splitlines()
             if s.strip().upper().startswith("THEOREM:")]
    return lines[-1].split(":", 1)[1].strip() if lines else None


def verdict(reply, card):
    """'right', 'wrong' or 'no line', by the last THEOREM line."""
    name = named(reply)
    if name is None:
        return "no line"
    name = name.lower().replace("-", " ")
    right = any(w in name for w in card.accept)
    return "right" if right else "wrong"


if __name__ == "__main__":
    log = [json.loads(s) for s in open(sys.argv[1])]
    cards = {c.name: c for c in CARDS}
    print("card       right  wrong  no line  most frequent name")
    for name, card in cards.items():
        mine = [r for r in log if r["card"] == name]
        v = Counter(verdict(r["reply"], card) for r in mine)
        top = Counter((named(r["reply"]) or "").lower()[:24]
                      for r in mine)
        names = top.most_common(1)[0][0] if top else ""
        print(f"{name:10}{v['right']:6}{v['wrong']:7}"
              f"{v['no line']:9}  {names}")
