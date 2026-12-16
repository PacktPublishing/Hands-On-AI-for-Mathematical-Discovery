#!/bin/bash
# Download the sequence data and the names of the OEIS into data/.
# The OEIS is licensed under CC BY-SA 4.0 (https://oeis.org/LICENSE);
# the files stay out of the repository (.gitignore).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p data
for f in stripped.gz names.gz; do
  curl -fsSL -o "data/$f" "https://oeis.org/$f"
done
ls -l data/stripped.gz data/names.gz
