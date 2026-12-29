"""Write down, before the large run, what it should show."""

import json
import re

import numpy as np

from common import ROOT
from murmur import EDGES, compare, curve
from arith.theory import bst_constant

c = bst_constant()
a, b = 1e7, 1e8
mean_x = 6 / 5 * (b**(5 / 6) - a**(5 / 6)) / (b - a)  # D^(-1/6)
curves = {M: curve(M)[0] for M in (2048, 4096, 8192)}
scales = [compare(curves[M], curves[8192])[1] for M in (2048, 4096)]
slope = np.polyfit([11, 12, 13], [*scales, 1], 1)[0]
predictions = {
    "zones": "No field with 1e7 < D < 1e8 and odd h lies in a "
             "pattern of a_2, ..., a_13 that genus theory forces "
             "to even h, and every pattern with at least 20 fields "
             "of odd h > 1 has a field with h = 1.",
    "torsion": {"range": [a, b], "c": round(c, 4),
                "mean": round(4 / 3 - c * mean_x, 4),
                "tolerance": 0.002},
    "cells": "In the 16 ways 2, 3, 5, 7 can split, chi-square "
             "p >= 0.01 for the mean |Cl(3)| and the share of "
             "h = 3.",
    "onethree": {"accuracy": 0.5, "tolerance": 0.01},
    "murmur": {"M": 131072, "edges": [round(e, 2) for e in EDGES],
               "curve": [round(v, 3) for v in curves[8192]],
               "correlation": 0.98, "scale": [0.95, 1.20],
               "expected scale": round(1 + 4 * slope, 3),
               "deviation": 0.40},
    "rootno": {"semistable": 1.0, "transfer below": 0.60},
}
path = ROOT / "predictions" / "predictions.json"
text = json.dumps(predictions, indent=1)
text = re.sub(r"\[\s+([^][]+?)\s+\]",          # one line per list
              lambda m: "[" + " ".join(m[1].split()) + "]", text)
path.write_text(text + "\n")
print(path.read_text())
