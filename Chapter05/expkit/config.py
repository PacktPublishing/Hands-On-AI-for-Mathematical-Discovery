"""Configurations whose key names what they compute."""

import hashlib
import json
from dataclasses import asdict, fields

EXECUTION = {"role": "execution"}  # how, not what: not in the key


def canonical(obj):
    """One JSON text per value: sorted keys, no spaces."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def digest(obj):
    return hashlib.sha256(canonical(obj).encode()).hexdigest()


def key(config):
    """Hash of every field that can change the result, together
    with the version of the code that defines the result."""
    what = {f.name: getattr(config, f.name) for f in fields(config)
            if f.metadata != EXECUTION}
    return digest({"semantics": config.SEMANTICS, "what": what})


def load(cls, path, **overrides):
    """Read a JSON configuration; unknown fields are an error."""
    with open(path) as f:
        data = json.load(f) | overrides
    unknown = set(data) - {f.name for f in fields(cls)}
    if unknown:
        raise ValueError(f"unknown fields: {sorted(unknown)}")
    config = cls(**data)
    config.validate()
    return config


def as_dict(config):
    return asdict(config) | {"key": key(config)}
