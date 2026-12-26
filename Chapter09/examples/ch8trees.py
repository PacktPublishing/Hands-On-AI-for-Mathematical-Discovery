"""The trees of Chapter 8: the chain of stars and the best
programs of its recorded run, built in Chapter 8's sandbox."""

import sys
from pathlib import Path

sys.path.insert(0, "../Chapter08")
from ps import sandbox

CH8 = Path("../Chapter08")
RUN = CH8 / "runs" / "2026-12-24-n31"
PROGRAMS = {"chain": CH8 / "programs" / "chain.py",
            "islands4": RUN / "islands4" / "best.py",
            "islands1": RUN / "islands1" / "best.py",
            "weak": RUN / "weak" / "best.py"}


def trees(name, sizes):
    """Parent lists of the program's trees for the given sizes."""
    code = PROGRAMS[name].read_text()
    out, error, _ = sandbox.run(code, sizes, seconds=300,
                                megabytes=4096)
    if error:
        raise RuntimeError(f"{name}: {error}")
    return out
