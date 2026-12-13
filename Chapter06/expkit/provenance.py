"""Where, when, and with what a result was computed."""

import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version

PACKAGES = ("numpy", "numba", "numba-cuda", "sympy", "networkx",
            "z3-solver", "python-sat")


def run(*cmd):
    """Output of a command, or None if it is not available."""
    try:
        out = subprocess.run(cmd, capture_output=True, text=True,
                             timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return out.stdout.strip() if out.returncode == 0 else None


def code_state(path="."):
    """The commit, and whether the working tree differs from it."""
    commit = run("git", "-C", path, "rev-parse", "HEAD")
    status = run("git", "-C", path, "status", "--porcelain")
    return {"commit": commit,
            "dirty": None if status is None else bool(status)}


def cpu_name():
    try:
        with open("/proc/cpuinfo") as f:
            for line in f:
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or None


def environment():
    packages = {}
    for name in PACKAGES:
        try:
            packages[name] = version(name)
        except PackageNotFoundError:
            pass
    gpu = run("nvidia-smi", "--query-gpu=name,driver_version",
              "--format=csv,noheader")
    return {"python": platform.python_version(),
            "platform": platform.platform(),
            "cpu": cpu_name(), "cpus": os.cpu_count(),
            "gpu": gpu.splitlines() if gpu else None,
            "packages": packages,
            "slurm_job": os.environ.get("SLURM_JOB_ID")}


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def manifest(config_dict):
    return {"config": config_dict, "argv": sys.argv,
            "code": code_state(), "environment": environment(),
            "started": now()}
