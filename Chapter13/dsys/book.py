"""The chapters this system is assembled from. They must lie next
to this folder, as in the book's repository."""

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PARTS = {"Chapter07": ["cg/*.py", "cx/*.py"],
         "Chapter09": ["cert/*.py"],
         "Chapter10": ["Discovery/*.lean"],
         "Chapter13": ["dsys/*.py", "problems/trees*.py",
                       "problems/intervals.py", "problems/exact.py"]}


def use():
    """Put the chapters on the import path (Chapter 7 brings the
    tree code of Chapter 6 with it)."""
    for name in ("Chapter07", "Chapter09"):
        path = str(ROOT / name)
        if path not in sys.path:
            sys.path.append(path)


def fingerprint():
    """SHA-256 of every source file of the system and of the parts
    it borrows, so that a run records which versions it used."""
    h = hashlib.sha256()
    for chapter, patterns in PARTS.items():
        for pattern in patterns:
            for f in sorted((ROOT / chapter).glob(pattern)):
                h.update(f.relative_to(ROOT).as_posix().encode())
                h.update(f.read_bytes())
    return h.hexdigest()
