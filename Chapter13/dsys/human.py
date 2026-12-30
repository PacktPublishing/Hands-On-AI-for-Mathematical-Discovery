"""Escalation to a person. A card says what to decide and what
the evidence is; a decision is a ledger entry like any other."""

import json
import textwrap
from pathlib import Path

QUESTIONS = {
    "statement": "Does the Lean statement say what the claim says?"
                 " (approve / reject)",
    "template": "Do statements from this template say what their"
                " claims say? (approve / reject)",
    "library": "Does the cited result settle the claim? (holds /"
               " fails / no)",
    "disagreement": "Two checks disagree. What went wrong?"
                    " (note)",
    "alert": "The run noticed something it cannot judge. (note)",
    "promotion": "May this evidence enter the claim's record?"
                 " (approve / reject)",
    "survivors": "For each claim: open, known, trivial, or"
                 " pursue?"}


def card(kind, number, claim=None, **facts):
    return {"id": f"K{number:03d}", "kind": kind, "claim": claim,
            "question": QUESTIONS[kind], "facts": facts}


def export(cards, decided, path):
    """The open cards as Markdown for the reviewer, and as JSON."""
    todo = [k for k in cards if k["id"] not in decided]
    lines = [f"# {len(todo)} cards to review\n"]
    for k in todo:
        about = f", claim {k['claim']}" if k["claim"] else ""
        lines.append(f"## {k['id']}: {k['kind']}{about}")
        lines.append("\n" + textwrap.fill(k["question"], 68) + "\n")
        for name, value in k["facts"].items():
            if isinstance(value, str) and "\n" in value:
                lines.append(f"{name}:\n\n```\n{value}\n```\n")
            elif len(f"- {name}: {value}") > 68:
                lines.append(f"- {name}:\n  {value}")
            else:
                lines.append(f"- {name}: {value}")
        lines.append("")
    Path(path).write_text("\n".join(lines))
    Path(path).with_suffix(".json").write_text(
        json.dumps(todo, indent=1))
    return len(todo)
