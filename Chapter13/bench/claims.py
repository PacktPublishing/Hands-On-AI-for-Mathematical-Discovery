"""The benchmark: every claim the book's generators produced in
Chapter 7, and the conjecture that started Chapter 6."""

import json

from dsys.book import ROOT

CH7 = ROOT / "Chapter07" / "runs"
MINED = CH7 / "2026-12-17-n12" / "mined.jsonl"
REPLIES = CH7 / "2026-12-18-n33" / "llm" / "replies.jsonl"
LITERATURE = [("lambda1 + mu >= sqrt(n - 1) + 1",
               "Aouchiche and Hansen 2010")]


def raw():
    """The generator's raw output for round 1: 61 mined bounds,
    the five replies of gpt-oss-120b, and one conjecture."""
    mined = [json.loads(line) for line in open(MINED)]
    items = [(f"{r['lhs']} {r['sense']} {r['rhs']}",
              "Chapter 7 miner") for r in mined]
    replies = [json.loads(line)["reply"] for line in open(REPLIES)]
    return {"items": items + LITERATURE, "replies": replies}
