"""The conversation with the model, alone or with Python."""

import json
import re

from .cases import SHOWN
from .gate import judge
from .sandbox import run, screen

TASK = """A solid body in three dimensions vibrates with its surface
held fixed. These are the {shown} lowest eigenvalues of minus the
Laplacian with Dirichlet conditions, in increasing order, with
repetitions:

{levels}

Which body is it, and how large? It may be an ellipsoid with three
different semi-axes, but it may also be another simple body. The
list comes from a solver, which may have overlooked one level.
"""

ALONE = """
Answer with one JSON object in a ```json code block:
{"body": "...", "size": [...], "missing": [...]}
"size" lists semi-axes, or sides, or a radius, or a radius and a
height, whatever describes your body. "missing" lists the positions,
counted from 1 in the complete spectrum, of levels that are missing
in the list; usually it is empty."""

TOOLS = """
You can run Python: reply with one ```python code block. It runs as
a program of its own, with numpy and scipy, for at most two minutes,
and you will see what it prints. The list LEVELS and a function
ellipsoid(axes, count) are defined: the first `count` eigenvalues of
the ellipsoid with these three semi-axes, to seven digits. Write
functions for other bodies yourself.

When you are sure, reply with a program that defines
  final_levels(count)  the first `count` levels of your body,
                       complete, from its geometry alone,
  BODY, SIZE           its name and a list of its dimensions,
  MISSING              a list with the position, counted from 1 in
                       the complete spectrum, of the level that is
                       missing in LEVELS, or an empty list.
It is accepted if it also predicts the {hidden} levels that follow
those that you see. You have {replies} replies in total."""

PLAIN = {0x2010: "-", 0x2011: "-", 0xa0: " ", 0x202f: " "}
NO_PROGRAM = "I found no ```python code block in your reply."


def first_prompt(case, tools, replies):
    levels = "\n".join(
        "  ".join(f"{x:.6f}" for x in case.levels[i:i + 5])
        for i in range(0, SHOWN, 5))
    text = TASK.format(shown=SHOWN, levels=levels)
    return text + (TOOLS.format(hidden=SHOWN, replies=replies)
                   if tools else ALONE)


def program(reply):
    """The program in a reply. Models like to add blocks with usage
    or with the output that they expect, so the last block will not
    do: a submission goes first, then the longest Python block."""
    blocks = re.findall(r"```([^`\n]*)\n(.*?)(?:```|\Z)",
                        reply.translate(PLAIN), re.S)
    python = [b for label, b in blocks
              if label.strip().lower().startswith("py")]
    return max(python or [b for _, b in blocks], default=None,
               key=lambda b: ("def final_levels" in b, len(b)))


def alone(case, complete, seed):
    """One reply without tools."""
    reply, tokens = complete([{
        "role": "user", "content": first_prompt(case, False, 1)}],
        seed)
    try:
        claim = json.loads(program(reply) or reply)
    except ValueError:
        claim = None
    return [{"reply": reply, "tokens": tokens, "claim": claim}]


def with_tools(case, complete, seed, replies=12):
    """The model experiments and submits until the judge accepts."""
    talk = [{"role": "user",
             "content": first_prompt(case, True, replies)}]
    turns = []
    for r in range(replies):
        reply, tokens = complete(talk, seed + r)
        code, claim, accepted = program(reply), None, None
        if code is None:
            kind, answer = "no program", NO_PROGRAM
        else:
            problems, submits = screen(code)
            kind = "submission" if submits else "experiment"
            if problems:
                answer = "Not run: " + "; ".join(problems[:3])
            elif submits:
                accepted, answer, claim = judge(code, case.levels)
            else:
                out, error = run(code, case.levels[:SHOWN])
                answer = f"Output:\n{out[:4000]}\n{error}".strip()
        turns.append({
            "reply": reply, "tokens": tokens, "kind": kind,
            "answer": answer, "claim": claim, "accepted": accepted})
        if accepted:
            break
        left = replies - 1 - r
        talk += [
            {"role": "assistant", "content": reply or "(empty)"},
            {"role": "user",
             "content": f"{answer}\n\n{left} replies left."}]
    return turns
