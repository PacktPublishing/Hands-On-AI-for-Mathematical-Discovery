"""python -m blind.report alone.jsonl tools.jsonl"""

import json
import sys

import numpy as np

from .cases import SHOWN, cases

CASES = {c.name: c for c in cases()}
WORDS = {"half ball": ("half", "hemi"), "cylinder": ("cylinder",),
         "box": ("box", "cuboid", "cube", "prism", "parallelep"),
         "ball": ("ball", "sphere"),
         "ellipsoid": ("ellipsoid", "spheroid")}


def body_of(name):
    """'rectangular box (cuboid)' -> 'box'"""
    name = str(name).lower()
    return next((body for body, words in WORDS.items()
                 if any(w in name for w in words)), "?")


def group(case):
    return case.body + (", gap" if case.missing else "")


def right(claim, case):
    """Is a claim without a proof correct? Sizes within 1 %. A gap
    after the last known level is no gap in the list."""
    try:
        body = body_of(claim["body"])
        size = np.atleast_1d(np.array(claim["size"], float))
        gaps = [int(i) for i in claim.get("missing") or []
                if int(i) <= SHOWN]
    except (TypeError, KeyError, ValueError):
        return "unreadable"
    true = np.array(case.size)
    if {body, case.body} == {"ball", "ellipsoid"}:
        body = case.body  # a ball is an ellipsoid
    if body in ("ball", "ellipsoid"):
        size, true = (np.sort(np.resize(x, 3))
                      for x in (size, true))
    elif body == "box":
        size = np.sort(size)
    if body != case.body:
        return "wrong body"
    if (len(size) != len(true)
            or np.abs(size / true - 1).max() > 0.01):
        return "wrong size"
    return ("right" if bool(gaps) == bool(case.missing)
            and len(gaps) < 2 else "wrong gap")


def read(path):
    with open(path, encoding="utf-8") as log:
        return [json.loads(line) for line in log]


def table(alone, tools):
    names = list(dict.fromkeys(group(c) for c in CASES.values()))
    print("                   alone     with Python and judge")
    print("body               right     accepted  at once  replies")
    total = np.zeros(5)
    for name in names:
        a = [right(r["turns"][0]["claim"], CASES[r["case"]])
             == "right" for r in alone
             if group(CASES[r["case"]]) == name]
        t = [r["turns"] for r in tools
             if group(CASES[r["case"]]) == name]
        won = [x for x in t if x[-1]["accepted"]]
        once = sum([s["kind"] for s in x].count("submission") == 1
                   for x in won)
        used = np.mean([len(x) for x in t]) if t else 0
        row = [sum(a), len(a), len(won), len(t), once]
        total += row
        print(f"{name:15}{row[0]:6}/{row[1]:<3}"
              f"{row[2]:9}/{row[3]:<3}{row[4]:8}{used:9.1f}")
    a, b, c, d, e = total.astype(int)
    print(f"{'all':15}{a:6}/{b:<3}{c:9}/{d:<3}{e:8}")


def details(alone, tools):
    verdicts = {}
    for r in alone:
        v = right(r["turns"][0]["claim"], CASES[r["case"]])
        verdicts[v] = verdicts.get(v, 0) + 1
    print("\nalone:", verdicts)
    rejected = [(r["case"], s) for r in tools for s in r["turns"]
                if s["kind"] == "submission" and not s["accepted"]]
    print(f"with tools: {len(rejected)} submissions not accepted")
    close = sum(bool(s["claim"]) and "error" in s["claim"]
                and s["claim"]["error"][0] < 1e-2
                for _, s in rejected)
    print(f"  {close} of them within 1 % on the levels it knew")
    turns = [s for r in tools for s in r["turns"]]
    idle = sum(s["answer"].startswith("Not run") for s in turns)
    empty = sum(s["kind"] == "no program" for s in turns)
    print(f"  {len(turns)} replies: {idle} with a program that "
          f"could not run, {empty} without a program")
    for name, rows in (("alone", alone), ("tools", tools)):
        turns = [s for r in rows for s in r["turns"]]
        tokens = [s["tokens"] for s in turns]
        print(f"{name}: {len(rows)} conversations, {len(turns)} "
              f"replies, {sum(tokens):,} tokens, "
              f"{tokens.count(0)} failed requests")


if __name__ == "__main__":
    logs = [read(p) for p in sys.argv[1:3]]
    table(*logs)
    details(*logs)
