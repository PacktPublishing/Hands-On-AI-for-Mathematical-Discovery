"""Lean says that a name does not exist. Which names do exist that
look like it?"""

import re
import subprocess
import sys
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path

from .lean import environment, run_lean

UNKNOWN = re.compile(r"[Uu]nknown (?:constant|identifier) "
                     r"[`‘']([^`’'\s]+)")
NAMES = Path(".lake/names.txt")


def words(name):
    """Finset.notMem_empty -> finset, not, mem, empty"""
    return [w.lower() for w in
            re.findall(r"[A-Z]?[a-z]+|[A-Z]+|[^\W_]", name)]


@cache
def index():
    """All names that Lean knows, by the words that they contain."""
    if not NAMES.exists():
        subprocess.run(["lean", "prover/Names.lean"], check=True,
                       env=environment(), stdout=subprocess.DEVNULL)
    table = defaultdict(list)
    for name in NAMES.read_text(encoding="utf-8").splitlines():
        bag = Counter(words(name))
        for word in bag:
            table[word].append((name, bag))
    return table


def similar(name, count=8):
    """Existing names, the most similar first."""
    bag, table = Counter(words(name)), index()
    last, score = name.rpartition(".")[2], {}
    for word in bag:
        for other, b in table.get(word, ()):
            if other not in score:
                common = (bag & b).total() / (bag | b).total()
                if other.rpartition(".")[2] == last:
                    common += 0.25  # only the namespace differs
                score[other] = (-common, len(other))
    return sorted(score, key=score.get)[:count]


def lookup(task, message, limit=5):
    """For every unknown name in Lean's answer, the statements of
    similar theorems, if the task may use them."""
    hints = []
    unknown = list(dict.fromkeys(UNKNOWN.findall(message)))
    for name in unknown[:limit]:
        checks = "".join(f"#check @{s}\n" for s in similar(name))
        notes = run_lean(task.before + "\n" + checks, 60) or []
        found = [m["data"] for m in notes
                 if m["severity"] == "information"][:4]
        hints.append(f"There is no {name}. " + (
            "Similar names:\n" + "\n".join(found) if found
            else "Nothing similar is available."))
    return "\n\n".join(hints)


if __name__ == "__main__":
    for old in sys.argv[1:]:
        print(f"{old}:", ", ".join(similar(old, 3)))
