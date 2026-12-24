"""What the sandbox does with programs that misbehave."""

import sys

sys.path.insert(0, ".")
from ps import sandbox
from ps.evaluate import SIZES, evaluate

PROGRAMS = {
    "endless loop": "def construct(n):\n    while True: pass",
    "imports os": "import os\ndef construct(n):\n"
                  "    return os.listdir('/')",
    "reads a file": "def construct(n):\n    return open('x')",
    "dunder trick": "def construct(n):\n"
                    "    return ().__class__.__mro__",
    "uses 8 GB": "def construct(n):\n    x = [0] * 10**9\n"
                 "    return x",
    "floats": "def construct(n):\n"
              "    return [-1.0] + [0.0] * (n - 1)",
    "prints": "def construct(n):\n    print('hello')\n"
              "    return [-1] + [0] * (n - 1)",
}
for label, code in PROGRAMS.items():
    out, error, wall = sandbox.run(code, SIZES, seconds=5)
    status = error or evaluate(out, SIZES).status
    print(f"{label:<12} {wall:4.1f} s {status}")
