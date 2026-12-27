#!/bin/bash
# Lean and the part of Mathlib that this chapter needs, all inside
# this folder. Needs git, curl, and a connection to the internet.
# To remove everything again: rm -rf .elan .cache .lake
set -euo pipefail
cd "$(dirname "$0")/.."
. tools/env.sh
if [ ! -x "$ELAN_HOME/bin/lake" ]; then
  curl -sSfL https://elan.lean-lang.org/elan-init.sh |
    sh -s -- -y --no-modify-path --default-toolchain none
fi
# Mathlib without its history, at the version of lakefile.toml
if [ ! -d .lake/packages/mathlib ]; then
  git -c advice.detachedHead=false clone -q --depth 1 --branch \
    "$(sed -n 's/^rev = "\(.*\)"/\1/p' lakefile.toml)" \
    https://github.com/leanprover-community/mathlib4 \
    .lake/packages/mathlib
fi
# Compiled Mathlib files, only the modules that we import and
# whatever they import in turn.
lake exe cache get $(grep -h '^import Mathlib' -r Discovery Census \
  prover | sed 's/import //' | sort -u)
lean --version
