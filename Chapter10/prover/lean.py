"""Ask Lean about a proof. The answer is a Verdict, and the only way
to the status "proved" leads through Lean's own list of axioms."""

import json
import os
import re
import subprocess
import tempfile
import textwrap
from dataclasses import dataclass
from functools import cache
from pathlib import Path

AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
# A proof is a block of tactics. These words start something else.
FORBIDDEN = re.compile(
    r"\b(sorry|admit|axiom|native_decide|import|theorem|lemma|def|"
    r"abbrev|instance|macro|macro_rules|syntax|notation|elab|"
    r"run_tac|run_cmd|unsafe|set_option|attribute|namespace|end)\b"
    r"|#|«")


@dataclass(frozen=True)
class Verdict:
    status: str   # "proved", "error", "forbidden", or "timeout"
    message: str
    line: int = 0   # of the first error in the proof


@cache
def environment():
    """The search path that Lake would set, asked for only once."""
    out = subprocess.run(["lake", "env", "printenv", "LEAN_PATH"],
                         capture_output=True, text=True, check=True)
    return {**os.environ, "LEAN_PATH": out.stdout.strip()}


def strip_comments(text):
    return re.sub(r"/-.*?-/|--[^\n]*", "", text, flags=re.S)


def layouts(proof):
    """The proof as Lean has to see it: the tactics below ":= by".
    Models often repeat the "by", or indent all lines but the first.
    The latter can also be one long tactic, so we try both."""
    proof = re.sub(r"\A\s*by\b[ \t]*\n?", "", proof)
    proof = textwrap.dedent(proof.strip("\n"))
    yield proof
    first, _, rest = proof.partition("\n")
    flat = textwrap.dedent(rest)
    if first[:1].strip() and rest.strip() and flat != rest:
        yield first + "\n" + flat


def check(task, proof, seconds=180):
    word = FORBIDDEN.search(strip_comments(proof))
    if word:
        return Verdict("forbidden", f"not allowed: {word.group()}")
    verdicts = []
    for text in layouts(proof):
        verdicts.append(compile_proof(task, text, seconds))
        if verdicts[-1].status == "proved":
            return verdicts[-1]
    # report the attempt that Lean could follow the furthest
    return max(verdicts, key=lambda v: v.line)


def run_lean(source, seconds):
    """Lean's messages about a file, or None after `seconds`."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder, "Attempt.lean")
        path.write_text(source, encoding="utf-8")
        try:
            run = subprocess.run(
                ["lean", "--json", str(path)], env=environment(),
                capture_output=True, text=True, timeout=seconds)
        except subprocess.TimeoutExpired:
            return None
    return [json.loads(x) for x in run.stdout.splitlines()
            if x.startswith("{")]


def compile_proof(task, proof, seconds):
    head = task.before + task.statement
    notes = run_lean(head + textwrap.indent(proof, "  ") +
                     f"\n\n#print axioms {task.name}\n", seconds)
    if notes is None:
        return Verdict("timeout", f"no answer in {seconds} s")
    first = head.count("\n")
    errors = [(m["pos"]["line"] - first, m["data"])
              for m in notes if m["severity"] == "error"]
    # Lean blames the word "by", our line 0, for goals that are left
    # at the end. The cause is often an error further down.
    errors.sort(key=lambda e: (e[0] < 1, e[0]))
    if errors:
        return Verdict("error", "\n".join(
            f"line {n}: {text}" if n > 0 else f"whole proof: {text}"
            for n, text in errors), errors[0][0])
    return axioms(task.name, notes)


def axioms(name, notes):
    """Read the answer to #print axioms; no answer is no proof."""
    for m in notes:
        text = " ".join(m["data"].split())
        if text == f"'{name}' does not depend on any axioms":
            return Verdict("proved", "")
        found = re.fullmatch(
            rf"'{name}' depends on axioms: \[(.*)\]", text)
        if found:
            extra = set(found.group(1).split(", ")) - AXIOMS
            if extra:
                return Verdict("error", f"axioms: {sorted(extra)}")
            return Verdict("proved", "")
    return Verdict("error", "Lean did not list the axioms")
