"""Run code written by a language model. The code is screened first:
only a few imports, no file or process access by name. Then it runs
in a separate Python process, which limits its own CPU time and
memory before it runs the code; only the return values come back,
as JSON. The limits protect the search from runaway programs; they
are not a security boundary, so run the search on a machine and
account where that is acceptable."""

import ast
import json
import subprocess
import sys
import tempfile
import time

ALLOWED_IMPORTS = {"math", "itertools", "functools", "collections",
                   "heapq", "numpy"}
FORBIDDEN_NAMES = {"open", "exec", "eval", "compile", "__import__",
                   "globals", "locals", "vars", "getattr",
                   "setattr", "delattr", "input", "breakpoint",
                   "exit", "quit"}

RUNNER = r"""
import json, resource, sys
job = json.loads(sys.stdin.read())
cpu, mem = job["seconds"], job["megabytes"] * 2**20
resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
resource.setrlimit(resource.RLIMIT_AS, (mem, mem))
space = {}
exec(job["code"], space)
out = {}
for n in job["sizes"]:
    p = space[job["name"]](n)
    out[n] = [x.item() if hasattr(x, "item") else x for x in p]
print(json.dumps(out))
"""


def screen(code, name="construct"):
    """Reasons to reject the code; an empty list lets it run."""
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return [f"syntax error: {e.msg}"]
    problems = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            mods = [node.module or ""]
        else:
            mods = []
        problems += [f"import {m}" for m in mods
                     if m.split(".")[0] not in ALLOWED_IMPORTS]
        is_name = isinstance(node, ast.Name)
        if is_name and node.id in FORBIDDEN_NAMES:
            problems.append(f"name {node.id}")
        is_attr = isinstance(node, ast.Attribute)
        if is_attr and node.attr.startswith("__"):
            problems.append(f"attribute {node.attr}")
    if not any(isinstance(d, ast.FunctionDef) and d.name == name
               for d in tree.body):
        problems.append(f"no function {name}")
    return problems


def run(code, sizes, name="construct", seconds=10, megabytes=2048):
    """(outputs, error, wall seconds): outputs maps each n to the
    list the function returned; error is None or why it failed."""
    problems = screen(code, name)
    if problems:
        return None, "rejected: " + "; ".join(problems[:3]), 0.0
    job = json.dumps({"code": code, "name": name,
                      "sizes": list(sizes), "seconds": seconds,
                      "megabytes": megabytes})
    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        try:
            r = subprocess.run(
                [sys.executable, "-I", "-c", RUNNER], input=job,
                capture_output=True, text=True, cwd=tmp,
                env={"OMP_NUM_THREADS": "1"}, timeout=2 * seconds)
        except subprocess.TimeoutExpired:
            return None, "timeout", time.perf_counter() - t0
    wall = time.perf_counter() - t0
    if r.returncode != 0:
        last = (r.stderr.strip().splitlines() or ["killed"])[-1]
        return None, "error: " + last[:120], wall
    try:  # the last line is ours; the program may print as well
        raw = json.loads(r.stdout.strip().splitlines()[-1])
    except (IndexError, ValueError):
        return None, "unreadable output", wall
    return {int(n): p for n, p in raw.items()}, None, wall
