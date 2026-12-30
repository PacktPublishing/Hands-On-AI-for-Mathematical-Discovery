# Chapter 13: Building and Evaluating an End-to-End Mathematical Discovery System

Code for Chapter 13 of *Hands-On AI for Mathematical Discovery*. The
chapter assembles the parts of Chapters 4 to 12 into one discovery
system, runs it on every claim the book's generators produced in
Chapter 7, judges it with an oracle that shares none of its code,
breaks it on purpose once for every failure of an earlier chapter,
lets a language model drive it, and adapts it to a new problem.

The system imports the trees and invariants of Chapters 6 and 7, the
certificates of Chapter 9 and the Lean library of Chapter 10. These
folders must lie next to this one, as in the repository.

| Path | Contents |
|---|---|
| `dsys/ledger.py` | Hash-chained ledger and write-once store |
| `dsys/evidence.py`, `dsys/gates.py` | Evidence with verdict, level and scope; the gates as contracts |
| `dsys/critic.py`, `dsys/generate.py` | Critic; recorded, replayed and live generators |
| `dsys/orchestrator.py` | Rounds, pipeline, stopping rules, cards, decisions |
| `dsys/formal.py` | The Lean gate (axioms checked) |
| `dsys/policy.py`, `dsys/human.py` | Budgets and autonomy; cards for people |
| `problems/trees*.py` | The problem module for trees: census, search, certificates, Lean template |
| `problems/intervals.py`, `problems/exact.py` | Interval arithmetic on columns; exact ties with SymPy |
| `problems/lucky.py` | Euler's lucky numbers, the second problem |
| `bench/` | The benchmark, the oracle in C, its labels, the scoring |
| `faults/` | Nine faults and their runner |
| `predictions/predictions.json` | What we predicted before the runs |
| `package/` | Discovery packages and their stand-alone verifier |
| `configs/` | Budgets and autonomy of the runs |
| `examples/` | The scripts whose output the chapter prints |
| `slurm/` | The live run with gpt-oss-120b on one GPU |
| `runs/` | Recorded runs |

The listings in the chapter are taken verbatim from these files. The
artifacts of the fault, resume and autonomy runs are not kept (their
ledgers are); `run_all.sh` makes them again.

## Requirements

Python 3.13 and `pip install -r requirements.txt`, and a C compiler
for the oracle. The Lean gate needs Lean 4.37.1 with the Mathlib files
of Chapter 10: run `tools/setup_lean.sh` in `../Chapter10`, then put
its `lake` on the `PATH` (`. tools/env.sh` there). Without Lean, the
system runs and reports formal proofs as failed.

## Running

```bash
python -m unittest discover -s tests
./run_all.sh runs/my-run          # every run without a GPU, ~25 min
python examples/review.py runs/my-run/bench decisions.json NAME
python examples/score_run.py runs/cluster/live runs/my-run/live 22
python examples/dominance.py runs/cluster/live
python -m package.make runs/my-run/bench runs/my-run/package
python runs/my-run/package/verify.py --lean ../Chapter10
```

`run_all.sh` labels the benchmark with the oracle again (it must
reproduce `bench/labels.json`), compares the oracle with the system's
table, runs the benchmark, its trace, a killed and resumed run, the
three levels of autonomy, the nine faults and the lucky numbers.

## The live run on the cluster

```bash
bash slurm/holen.sh      # environments and model (~70 GB)
bash slurm/starten.sh    # live run, replay, then packing and cleanup
bash slurm/stand.sh      # where it stands
```

## Recorded runs

| Run | Contents |
|---|---|
| `runs/2026-12-29-cloud/` | `run_all.sh` on two cores of an Intel Xeon processor: oracle check, benchmark (`bench/`), trace, resume, autonomy, faults, lucky numbers; the reviewer's decisions (`decisions-*.json`, `review*.txt`) and the package (`package/`, `package.txt`) |
| `runs/2026-12-29-cloud/faults-first/` | The first round of faults, before evidence could be withdrawn |
| `runs/2026-12-29-cloud/resume-history.txt`, `package-history.txt` | The failed attempts that the chapter describes |
| `runs/cluster/` | The live run with gpt-oss-120b on one NVIDIA RTX PRO 6000 Blackwell (AMD EPYC 9554 node), and its replay on the same node |
| `runs/2026-12-30-cloud/` | The live run replayed in the cloud with the final code, with Lean (`replay-lean/`), scored by the oracle (`score.txt`, `live-oracle/`), and the dominance check (`dominance.txt`) |
