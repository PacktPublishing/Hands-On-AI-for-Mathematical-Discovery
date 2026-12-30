"""The run's state: an append-only ledger of steps, hash-chained as
in Chapter 4, and a write-once store of artifacts named by their
SHA-256, as in Chapter 5."""

import hashlib
import json
import os
from pathlib import Path


def digest(obj):
    text = json.dumps(obj, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


class Store:
    def __init__(self, root):
        self.root = Path(root) / "artifacts"

    def path(self, h):
        return self.root / h[:2] / f"{h[2:]}.json"

    def put(self, obj):
        """Store obj; its name is the hash of what a reader will
        get back, so JSON's changes (tuples become lists, integer
        keys become strings) are hashed too."""
        text = json.dumps(obj, sort_keys=True)
        h = digest(json.loads(text))
        p = self.path(h)
        if not p.exists():  # same content, same name: write once
            p.parent.mkdir(parents=True, exist_ok=True)
            tmp = p.with_suffix(".part")
            tmp.write_text(text)
            tmp.replace(p)
        return h

    def get(self, h):
        obj = json.loads(self.path(h).read_text())
        if digest(obj) != h:
            raise ValueError(f"artifact {h[:12]} was changed")
        return obj


class Ledger:
    """One line per finished step. The hash covers everything but
    the meter (times, tokens), so that two runs that took the same
    steps end with the same hash."""

    def __init__(self, root):
        self.path = Path(root) / "ledger.jsonl"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.entries, self.prev = [], "0" * 64
        if self.path.exists():
            self._load()

    def _load(self):
        lines = self.path.read_text().splitlines()
        for i, line in enumerate(lines):
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                if i != len(lines) - 1:
                    raise ValueError(f"line {i + 1} is damaged")
                break  # a crash cut the last line: drop it
            body = {k: v for k, v in e.items()
                    if k not in ("hash", "meter")}
            if e["prev"] != self.prev or digest(body) != e["hash"]:
                raise ValueError(f"chain broken at line {i + 1}")
            self.entries.append(e)
            self.prev = e["hash"]
        self.path.write_text("".join(
            json.dumps(e) + "\n" for e in self.entries))

    def record(self, step, actor, claim=None, meter=None, **out):
        body = {"seq": len(self.entries), "step": step,
                "actor": actor, "claim": claim, "out": out,
                "prev": self.prev}
        e = body | {"hash": digest(body), "meter": meter or {}}
        with open(self.path, "a") as f:
            f.write(json.dumps(e) + "\n")
            f.flush()
            os.fsync(f.fileno())
        self.entries.append(e)
        self.prev = e["hash"]
        return e
