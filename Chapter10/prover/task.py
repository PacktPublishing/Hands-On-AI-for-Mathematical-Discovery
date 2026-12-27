"""Cut the proof of one theorem out of the Lean project. What is
left is the task: everything above the theorem and its statement."""

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Task:
    name: str
    before: str     # imports, definitions, and earlier theorems
    statement: str  # from "theorem" to ":= by"; never changed
    proof: str      # our own proof, never shown to the model


def cut(path, name):
    text = Path(path).read_text()
    start = re.search(rf"^theorem {re.escape(name)}\b", text, re.M)
    if start is None:
        raise ValueError(f"no theorem {name} in {path}")
    before, rest = text[:start.start()], text[start.start():]
    head, by, tail = rest.partition(" := by\n")
    if not by:
        raise ValueError(f"{name} is not proved by tactics")
    # the proof ends before the next line that is not indented
    lines = []
    for line in tail.splitlines():
        if line and not line.startswith(" "):
            break
        lines.append(line)
    return Task(name, before, head + " := by\n",
                "\n".join(lines).rstrip() + "\n")
