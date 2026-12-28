"""python -m blind.habits tools.jsonl: how does the model work?"""

import re
import sys

from .report import CASES, body_of, read
from .talk import program

VERB = (r"(match\w*|coincid\w*|agree\w*|reproduc\w*|appear\w*"
        r"|identical)")
DIGITS = (r"((six|seven|eight|full|all|[6-9])[\s-]*"
          r"((displayed|quoted|printed|given|shown) )?"
          r"(decimals?|digits?|dp|figures?)\b)")
CLAIM = re.compile(rf"{VERB}[^.\n]{{0,110}}{DIGITS}"
                   rf"|{DIGITS}[^.\n]{{0,60}}{VERB}", re.I)
PLAIN = {0x2010: "-", 0x2011: "-", 0xa0: " ", 0x202f: " ",
         ord("*"): None, ord("\n"): " "}


def prose(reply):
    """The text around the programs."""
    return re.sub(r"```.*?(```|\Z)", "", reply,
                  flags=re.S).translate(PLAIN)


def calls_ellipsoid(turn):
    code = program(turn["reply"]) or ""
    return "ellipsoid(" in re.sub(r"def ellipsoid\(|#.*", "", code)


if __name__ == "__main__":
    talks = read(sys.argv[1])
    turns = [t for r in talks for t in r["turns"]]
    sent = [t for t in turns if t["kind"] == "submission"]
    print(f"{len(turns)} replies, {len(sent)} submissions, "
          f"{sum(bool(t['accepted']) for t in sent)} accepted")
    print("first reply is a submission:",
          sum(r["turns"][0]["kind"] == "submission" for r in talks),
          "of", len(talks), "conversations")
    print("no experiment at all:", sum(
        all(t["kind"] != "experiment" for t in r["turns"])
        for r in talks), "of", len(talks))
    far = [t for t in sent if not t["accepted"]
           and (t["claim"] or {}).get("error", [0])[0] > 0.01]
    bold = [t for t in far if CLAIM.search(prose(t["reply"]))]
    print("rejected bodies that are off by more than 1 %:",
          len(far))
    print("  with a text that claims six digits or more:",
          len(bold))
    again = 0
    for r in talks:
        errors = [round(t["claim"]["error"][0], 6)
                  for t in r["turns"]
                  if "error" in (t["claim"] or {})]
        again += sum(a == b for a, b in zip(errors, errors[1:]))
    print("a rejected body submitted again, unchanged:", again)
    mine = [r for r in talks
            if CASES[r["case"]].body == "ellipsoid"]
    print(f"{len(mine)} conversations about ellipsoids")
    print("  with a program that calls ellipsoid():",
          sum(any(map(calls_ellipsoid, r["turns"])) for r in mine))
    print("  with an ellipsoid submitted and judged:", sum(any(
        t["kind"] == "submission"
        and body_of((t["claim"] or {}).get("body")) == "ellipsoid"
        for t in r["turns"]) for r in mine))
    solved = {r["case"] for r in talks
              if r["turns"][-1]["accepted"]}
    print("solved at least once:", ", ".join(
        f"{sum(CASES[c].body == b for c in solved)} of "
        f"{sum(c.body == b for c in CASES.values())} {b}"
        for b in ("box", "cylinder", "half ball")))
