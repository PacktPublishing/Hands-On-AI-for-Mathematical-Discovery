"""python -m detective.show LOG CARD SEED: print one answer."""

import json
import sys

log, card, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
for row in map(json.loads, open(log)):
    if row["card"] == card and row["seed"] == seed:
        print(row["reply"])
