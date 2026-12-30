#!/bin/bash
# Fetch the two environments and the model under ~/ch13 (rci-head).
# Before: git clone the book repository into ~/ch13/repo, see README.
set -euo pipefail
ROOT=$HOME/ch13
export PYTHONNOUSERSITE=1 HF_HOME=$ROOT/hf XDG_CACHE_HOME=$ROOT/cache
export CONDA_PKGS_DIRS=$ROOT/pkgs
source /home/jupyter/anaconda3/etc/profile.d/conda.sh
cd "$ROOT/repo/Chapter13"
[ -x "$ROOT/env/bin/python" ] || conda create -y -p "$ROOT/env" python=3.13
"$ROOT/env/bin/pip" install --no-cache-dir -r requirements.txt
[ -x "$ROOT/gpu/bin/python" ] || conda create -y -p "$ROOT/gpu" python=3.12
"$ROOT/gpu/bin/pip" install --no-cache-dir vllm==0.33.0
"$ROOT/gpu/bin/hf" download openai/gpt-oss-120b \
  --exclude "original/*" --exclude "metal/*"
"$ROOT/env/bin/python" -m unittest discover -s tests 2>&1 | tail -3
sha256sum predictions/predictions.json bench/labels.json
du -sh "$ROOT/env" "$ROOT/gpu" "$ROOT/hf"
echo "FERTIG: jetzt bash ~/ch13/repo/Chapter13/slurm/starten.sh"
