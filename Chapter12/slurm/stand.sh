#!/bin/bash
# Where the runs stand, at any time.
cd "$HOME/ch12/repo/Chapter12"
squeue -u "$USER" -o "%.10i %.15j %.10T %.10M %R"
cat runs/cluster/build.txt runs/cluster/check.txt 2>/dev/null
[ -s runs/cluster/detective.jsonl ] && wc -l runs/cluster/detective.jsonl
