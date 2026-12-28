"""Paths and data that the examples share."""

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

AXES = (1, 1.5, 2.3)
TOP = 449.118296481  # the bound of the published benchmark


def load(name):
    return np.loadtxt(HERE / "data" / f"{name}.txt")
