"""Check a certificate file in a process of its own. It imports the
checker and the file format, nothing from the producer, and prints
its verdict as JSON."""

import json
import sys

sys.path.insert(0, ".")
from cert.balls import show
from cert.store import check_file

lo, hi, mu = check_file(sys.argv[1])
print(json.dumps({"lambda_1": show(lo.union(hi), 12), "mu": mu,
                  "numpy loaded": "numpy" in sys.modules}))
