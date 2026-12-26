"""Produce the certificate for the chain of stars with 10000
vertices, write it to a file, check the file in a separate process,
and write the evidence record of Chapter 4's ledger."""

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, "examples")
from ch8trees import trees
from cert.certificates import matching_certificate, perron_vector
from cert.store import save

out = Path(sys.argv[1])
n = 10000
par = trees("chain", [n])[n]
_, x = perron_vector(par)
path = out / "chain-10000.json"
digest = save(path, par, x, *matching_certificate(par))
print(f"wrote {path.name}, {path.stat().st_size:,} bytes")
check = subprocess.run([sys.executable, "examples/check_file.py",
                        str(path)], capture_output=True, text=True,
                       check=True)
verdict = json.loads(check.stdout)
print(f"checked in a separate process, NumPy loaded: "
      f"{verdict['numpy loaded']}")
record = {"object": f"chain of stars, n = {n}",
          "lambda_1": verdict["lambda_1"], "mu": verdict["mu"],
          "level": 4, "certificate": path.name,
          "sha256": digest[:16] + "...",
          "checker": "cert.check, python-flint only",
          "relies on": ["Collatz-Wielandt bounds",
                        "a matching never exceeds a cover"]}
print(json.dumps(record, indent=1))
