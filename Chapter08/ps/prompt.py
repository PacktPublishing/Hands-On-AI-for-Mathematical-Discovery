"""Prompts in the style of FunSearch: the task, earlier versions of
the function with their scores, worst first, and the request for the
next version. The reply is data: only one Python code block is taken
from it, and only if it defines the requested function."""

import ast
import re

TASK = """\
You improve a Python function construct(n) that returns a tree on n
vertices as a parent list p: p[0] = -1 and 0 <= p[v] < v for every
other vertex v. The goal is a tree with lambda1 + mu as small as
possible, where lambda1 is the largest eigenvalue of the adjacency
matrix and mu is the size of a maximum matching. The function is run
for n = 200, 1000 and 5000. The score is lower_bound(n) / (lambda1 +
mu), averaged over these n; higher is better. You may import math,
itertools, functools, collections, heapq and numpy, nothing else.

Here are earlier versions with their scores.
"""

ASK = """
Write construct_v{k}, an improved version of construct_v{last}.
Answer with the complete function in one ```python code block."""


def rename(code, old, new):
    """The code with function old renamed to new, also in recursive
    calls; comments are dropped by the round trip through ast."""
    tree = ast.parse(code)
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == old:
            node.name = new
        if isinstance(node, ast.Name) and node.id == old:
            node.id = new
    return ast.unparse(tree)


def build(programs):
    """programs: (score, code) pairs, worst first."""
    parts = [TASK]
    for i, (score, code) in enumerate(programs):
        parts.append("```python\n"
                     + rename(code, "construct", f"construct_v{i}")
                     + f"\n```\nscore: {score:.6f}\n")
    k = len(programs)
    parts.append(ASK.format(k=k, last=k - 1))
    return "\n".join(parts)


def extract(reply, k):
    """construct_v{k} from the last code block that defines it,
    renamed back to construct; None if there is none."""
    blocks = re.findall(r"```(?:python)?\n(.*?)```", reply, re.S)
    for block in reversed(blocks):
        if f"def construct_v{k}(" in block:
            try:
                return rename(block, f"construct_v{k}", "construct")
            except SyntaxError:
                return None
    return None
