"""Write-once JSON records with a checksum of their content."""

import json
import os
from pathlib import Path

from .config import canonical, digest


def write_once(path, record):
    """Write record atomically and never overwrite: a reader sees
    the whole file or none of it."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    body = record | {"sha256": digest(record)}
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with open(tmp, "w") as f:
        f.write(canonical(body) + "\n")
        f.flush()
        os.fsync(f.fileno())
    try:
        os.link(tmp, path)  # atomic, and fails if path exists
    finally:
        os.unlink(tmp)


def read_valid(path):
    """The record at path, or None if it is missing or damaged."""
    try:
        body = json.loads(Path(path).read_text())
        stated = body.pop("sha256")
    except (OSError, ValueError, KeyError, AttributeError):
        return None
    return body if digest(body) == stated else None
