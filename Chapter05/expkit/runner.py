"""Shards, resume, and merge for experiments over integer ranges."""

import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .config import as_dict, key
from .provenance import manifest, now
from .store import read_valid, write_once


def plan(start, end, shard):
    """Split [start, end) at powers of two and every `shard` starts,
    so that each shard lies in one dyadic window [2^j, 2^(j+1))."""
    ranges, lo = [], start
    while lo < end:
        hi = min(end, 1 << lo.bit_length(), lo + shard)
        ranges.append((lo, hi))
        lo = hi
    return ranges


def shard_path(root, lo, hi):
    return Path(root) / "shards" / f"{lo}-{hi}.json"


def run(config, compute, out, task=0, tasks=1, stop_after=None):
    """Compute this task's shards that are not done yet. Returns
    the numbers of shards computed and reused."""
    root = Path(out) / key(config)
    record = manifest(as_dict(config)) | {"task": task,
                                          "tasks": tasks}
    computed = reused = 0
    shards = plan(config.start, config.end, config.shard)
    for lo, hi in shards[task::tasks]:
        path = shard_path(root, lo, hi)
        if read_valid(path) is not None:
            reused += 1
            continue
        if path.exists():  # damaged or truncated: set aside
            path.rename(path.with_suffix(".damaged"))
        t0 = time.perf_counter()
        result = compute(lo, hi)
        seconds = round(time.perf_counter() - t0, 3)
        write_once(path, {"key": key(config), "lo": lo, "hi": hi,
                          "result": result, "seconds": seconds})
        computed += 1
        if computed == stop_after:
            break
    record |= {"computed": computed, "reused": reused,
               "finished": now()}
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    name = f"{stamp}-task{task}-{uuid.uuid4().hex[:8]}.json"
    write_once(root / "manifests" / name, record)
    return computed, reused


def merge(config, out):
    """All shard records of the plan, in plan order. Raises if one
    is missing, so that a partial run is never reported."""
    root = Path(out) / key(config)
    records = []
    for lo, hi in plan(config.start, config.end, config.shard):
        record = read_valid(shard_path(root, lo, hi))
        if record is None or record["key"] != key(config):
            raise FileNotFoundError(f"shard {lo}-{hi} is missing")
        records.append(record)
    return records
