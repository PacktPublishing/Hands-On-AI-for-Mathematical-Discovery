"""The same benchmark at the three levels of autonomy: how many
cards each leaves to a person. Usage: python examples/autonomy.py
FOLDER"""

import json
import sys
from collections import Counter
from pathlib import Path

from common import HERE, system

base = json.loads((HERE / "configs" / "bench.json").read_text())
for level in (1, 2, 3):
    root = Path(sys.argv[1]) / f"level-{level}"
    root.mkdir(parents=True, exist_ok=True)
    cfg = root / "config.json"
    cfg.write_text(json.dumps(base | {"autonomy": level}))
    o = system(root, config=cfg)
    rows = o.run()
    cards = Counter(c["kind"] for c in o.cards)
    settled = sum(r["verdict"] != "open" for r in rows)
    total = sum(cards.values())
    print(f"level {level}: {total:3d} cards, {settled} of "
          f"{len(rows)} claims with a verdict\n         "
          + ", ".join(f"{n} {k}" for k, n in sorted(cards.items())))
