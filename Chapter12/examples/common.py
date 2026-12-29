"""Shared helpers for the examples: the cached tables."""

import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
CACHE = Path(os.environ.get("CH12_CACHE", ROOT / "cache"))


def load(name):
    """A table from cache/ as a dict of arrays."""
    with np.load(CACHE / f"{name}.npz") as f:
        return {k: f[k] for k in f.files}


def rows(data, keep):
    """Some rows of a table of fields: a mask or indices."""
    n = len(data["D"])
    return {k: v[keep] if np.ndim(v) and len(v) == n else v
            for k, v in data.items()}
