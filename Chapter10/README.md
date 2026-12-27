# Chapter 10: Formal Proof with Lean

The results of Chapters 6 to 9 about the conjecture of Aouchiche and
Hansen, `lambda_1 + mu >= sqrt(n - 1) + 1`, as theorems that Lean
4.37.1 checks with Mathlib v4.37.1.

| Theorem | File | Statement |
|---|---|---|
| `lower_bound` | `Discovery/Bound.lean` | `lambda_1 + mu >= 3 ((n-1)/4)^(1/3)` for every connected graph |
| `not_conjecture` | `Discovery/Refutation.lean` | The double broom D(8, 7) refutes the conjecture |
| `smallest_counterexample` | `Discovery/Small.lean` | No connected graph with 3 to 17 vertices refutes it |
| `Walk.trees_hold` | `Census/Result.lean` | All 81,136 trees with 2 to 17 vertices satisfy it |
| `Walk.only_broom` | `Census/Result.lean` | Of the 123,867 trees on 18 vertices, one violates it |

## Lean

    tools/setup_lean.sh     # Lean and the Mathlib files we need
    . tools/env.sh
    lake build              # the first three theorems, a minute
    lake env lean Audit.lean
    lake build Census       # the kernel visits 205,003 trees
    lake env lean AuditCensus.lean
    lake env lean Native.lean
    tools/kernels.sh        # five independent kernels, two minutes

The setup needs git, curl, and a few gigabytes of disk space. It
stays inside this folder; `rm -rf .elan .cache .lake` removes it.
`lake build Census` takes about 20 minutes on two cores.

| File | Content |
|---|---|
| `Discovery/Defs.lean` | matching number, largest eigenvalue, the conjecture |
| `Discovery/Traps.lean` | statements that miss their meaning, tests of the definitions |
| `Census/Check.lean` | the check of one tree, and the proof that it is sound |
| `Census/Walk.lean` | the walk through all trees; nothing here is proved |
| `Census/Leg.lean` | the command `census n by s` |
| `examples/` | short files for the text: `lake env lean examples/First.lean` |
| `tools/decide_times.sh` | compiled code, legs, and `decide +kernel` compared |

`run_all.sh DIR` repeats every run that needs no GPU and writes the
outputs to `DIR`, in about half an hour. `CENSUS=0 ./run_all.sh DIR`
leaves the census out.

## C

`c/check.h` is the same check in C, `c/census.c` the walk around it.

    gcc -O2 -o c/census c/census.c && c/census 18
    tools/cbmc.sh --first   # the bug in the first version
    tools/cbmc.sh           # needs CBMC, for example apt install cbmc

## A language model as proof assistant

`prover/` cuts the proof of a theorem out of the project and asks a
model to fill the gap. Python 3.10 or later, standard library only.

    python -m unittest tests.test_prover
    python -m prover.run --url http://localhost:8000/v1 \
      --mode lookup --out runs/main/lookup.jsonl
    python -m prover.report runs/main/lookup.jsonl
    python -m prover.recheck runs/main/lookup.jsonl

| Mode | What the model sees after a failed attempt |
|---|---|
| `fresh` | nothing, it starts again |
| `repair` | its last attempt and Lean's messages |
| `lookup` | the same, and similar names for every unknown name |

`python -m prover.rejudge LOG` gives the replies of a log to the
judge once more. `python -m prover.show LOG THEOREM` prints the first
proof of a theorem, and `python -m prover.names NAME ...` looks for
similar names.

`slurm/ch10_llm.sbatch` runs all of it with gpt-oss-120b on one GPU.

## Recorded runs

| Folder in `runs/` | Content |
|---|---|
| `2026-12-27-cloud` | Lean and C, on two cores of an Intel Xeon |
| `2026-12-27-n31` | 23 theorems and the control, three modes, one GPU |
| `2026-12-27-n31-first-judge` | the first attempt, with the judge that rejected correct proofs |
