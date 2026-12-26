"""A certificate is a file. Floats are stored in hexadecimal, so
that every reader gets exactly the bits the producer wrote."""

import hashlib
import json
from pathlib import Path

from cert.check import check_matching, collatz_wielandt


def save(path, par, x, matching, cover):
    """Write the certificate; return the SHA-256 of the file."""
    text = json.dumps({"parents": par,
                       "vector": [float(t).hex() for t in x],
                       "matching": matching, "cover": cover})
    Path(path).write_text(text)
    return hashlib.sha256(text.encode()).hexdigest()


def check_file(path):
    """Check a certificate file; return lambda_1's bounds and mu."""
    data = json.loads(Path(path).read_text())
    par = data["parents"]
    if par[0] != -1 or any(not 0 <= par[v] < v
                           for v in range(1, len(par))):
        raise ValueError("not a parent list of a tree")
    x = [float.fromhex(t) for t in data["vector"]]
    lo, hi = collatz_wielandt(par, x)
    mu = check_matching(par, [tuple(e) for e in data["matching"]],
                        data["cover"])
    return lo, hi, mu
