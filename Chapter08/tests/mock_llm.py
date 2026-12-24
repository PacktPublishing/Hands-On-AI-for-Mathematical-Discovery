"""A stand-in for the language model, for the tests only: it answers
every prompt with a random program from a small fixed pool."""

import random

POOL = [
    "def construct_v{k}(n):\n    return [-1] + [0] * (n - 1)",
    "def construct_v{k}(n):\n    return [-1] + list(range(n - 1))",
    "def construct_v{k}(n):\n    m = n // 2\n"
    "    return [-1] + [0] * (m - 1) + [0] + [m] * (n - m - 1)",
    "def construct_v{k}(n):\n    return [-1, 0] + [-1] * (n - 2)",
    "def construct_v{k}(n):\n    while True:\n        pass",
    "I cannot help with that.",
]


def complete(prompts, seeds):
    out = []
    for text, seed in zip(prompts, seeds):
        k = int(text.rsplit("Write construct_v", 1)[1].split(",")[0])
        body = random.Random(seed).choice(POOL).format(k=k)
        out.append((f"Here it is:\n```python\n{body}\n```", 50))
    return out
