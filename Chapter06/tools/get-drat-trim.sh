#!/bin/bash
# Build the DRAT-trim proof checker of Wetzler, Heule, and Hunt at a
# fixed commit into tools/drat-trim. Needs git and a C compiler.
set -euo pipefail
cd "$(dirname "$0")"
COMMIT=2e3b2dc0ecf938addbd779d42877b6ed69d9a985
rm -rf drat-trim-src
URL=https://github.com/marijnheule/drat-trim.git
git clone -q "$URL" drat-trim-src
git -C drat-trim-src checkout -q "$COMMIT"
gcc -O2 -o drat-trim drat-trim-src/drat-trim.c
rm -rf drat-trim-src
echo "built $(pwd)/drat-trim at $COMMIT"
