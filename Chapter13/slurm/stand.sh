#!/bin/bash
# Where the run stands, at any time.
cd "$HOME/ch13/repo/Chapter13"
squeue -u "$USER" -o "%.10i %.15j %.10T %.10M %R"
cat runs/cluster/tests.txt runs/cluster/live.txt 2>/dev/null
[ -s runs/cluster/live/ledger.jsonl ] \
  && wc -l runs/cluster/live/ledger.jsonl
cat runs/cluster/replay.txt 2>/dev/null
