# Chapter 13: Building and Evaluating an End-to-End Mathematical Discovery System

Code for Chapter 13 of *Hands-On AI for Mathematical Discovery*. The
chapter assembles the parts of Chapters 4 to 12 into one discovery
system, runs it on every claim the book's generators produced, and
evaluates it against an independent oracle.

The system imports the tree code of Chapters 6 and 7, the
certificates of Chapter 9 and the Lean library of Chapter 10; these
folders must lie next to this one, as in the repository.

| Path | Contents |
|---|---|
| `dsys/` | The system: ledger, evidence, gates, critic, generators, orchestrator, Lean gate, escalation |
| `problems/trees*.py` | The problem module for trees: census, search, certificates, exact ties, Lean template |
| `problems/intervals.py`, `problems/exact.py` | Interval arithmetic on columns; exact decisions with SymPy |
| `bench/` | The benchmark (all claims of Chapter 7), the oracle in C, its labels, the scoring |
| `faults/` | Nine faults, one per earlier chapter, and their runner |
| `predictions/` | What we predicted before the runs, with its SHA-256 |
| `configs/` | Budgets and autonomy of the runs |
| `examples/` | The scripts whose output the chapter prints |
| `slurm/` | The live run on a GPU node |
| `runs/` | Recorded runs |

## Requirements

Python 3.13 and `pip install -r requirements.txt`; a C compiler for
the oracle. The Lean gate needs the Lean setup of Chapter 10
(`../Chapter10/tools/setup_lean.sh`, then `. tools/env.sh` there).

## Tests

```bash
python -m unittest discover -s tests
```

## The live run on the cluster

```bash
bash slurm/holen.sh      # environments and model
bash slurm/starten.sh    # live run, then packing and cleanup
bash slurm/stand.sh      # where it stands
```
