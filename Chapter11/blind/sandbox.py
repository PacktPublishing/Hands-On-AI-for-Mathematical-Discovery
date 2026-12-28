"""Run a program of the model in a separate process, as in
Chapter 8: screened first, with limits on time and memory. They
protect the test from runaway programs and are no security
boundary."""

import ast
import json
import subprocess
import sys
import tempfile
from pathlib import Path

IMPORTS = {"math", "cmath", "itertools", "functools", "collections",
           "numpy", "scipy", "mpmath", "sympy", "warnings", "time",
           "fractions", "heapq", "typing", "dataclasses", "sys",
           "bisect", "operator", "random", "statistics", "string",
           "decimal", "textwrap", "pprint", "__future__"}
NAMES = {"open", "exec", "eval", "compile", "__import__", "vars",
         "getattr", "setattr", "delattr", "input", "breakpoint"}
SUBMIT = "final_levels"

RUNNER = r"""
import json, resource, sys
job = json.loads(sys.stdin.read())
cpu, memory = job["seconds"], job["megabytes"] << 20
resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
resource.setrlimit(resource.RLIMIT_AS, (memory, memory))
sys.path.insert(0, job["path"])
from hearing.galerkin import lowest
space = {"LEVELS": job["levels"], "__name__": "__main__",
         "ellipsoid": lambda axes, count: lowest(
             tuple(axes), int(count), 28)[0]}
exec(compile(job["code"], "program", "exec"), space)
if job["count"]:
    out = space["final_levels"](job["count"])
    try:
        gaps = space.get("MISSING", [])
        claim = {"levels": [float(x) for x in out],
                 "missing": [int(i) for i in gaps],
                 "body": str(space.get("BODY", "")),
                 "size": str(space.get("SIZE", ""))}
    except (TypeError, ValueError):
        sys.exit("final_levels must return a list of numbers, and "
                 "MISSING must be a list of positions.")
    print("\n" + json.dumps(claim))
"""


def screen(code):
    """(reasons not to run the program, is it a submission?)"""
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return [f"line {e.lineno}: {e.msg}"], False
    problems = []
    for node in ast.walk(tree):
        names = []
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [node.module or "."]
        problems += [f"import {n} is not allowed" for n in names
                     if n.split(".")[0] not in IMPORTS]
        if isinstance(node, ast.Name) and node.id in NAMES:
            problems.append(f"{node.id} is not allowed")
        if (isinstance(node, ast.Attribute)
                and node.attr.startswith("__")):
            problems.append(f"{node.attr} is not allowed")
    functions = [d.name for d in tree.body
                 if isinstance(d, ast.FunctionDef)]
    return problems, SUBMIT in functions


def run(code, levels, count=0, seconds=120, megabytes=4096):
    """(output, error) of the program. With a count, the last line
    of the output holds the submission."""
    job = {"code": code, "levels": list(levels), "count": count,
           "seconds": seconds, "megabytes": megabytes,
           "path": str(Path(__file__).resolve().parents[1])}
    with tempfile.TemporaryDirectory() as folder:
        try:
            r = subprocess.run(
                [sys.executable, "-I", "-c", RUNNER], cwd=folder,
                input=json.dumps(job), capture_output=True,
                text=True, timeout=2 * seconds,
                env={"OMP_NUM_THREADS": "1", "MPLBACKEND": "Agg",
                     "OPENBLAS_NUM_THREADS": "1"})
        except subprocess.TimeoutExpired:
            return "", "the program took too long"
    if r.returncode:
        last = (r.stderr.strip().splitlines() or [
            f"killed after {seconds} s of computing time, or for "
            f"more than {megabytes} MB of memory"])[-4:]
        return r.stdout, "\n".join(last)
    return r.stdout, ""
