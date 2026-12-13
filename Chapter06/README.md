# Chapter 6: Automated Counterexample Search

Code for Chapter 6 of *Hands-On AI for Mathematical Discovery*. The
running example is a conjecture of Aouchiche and Hansen (2010): for
every connected graph G on n >= 3 vertices,

    lambda_1(G) + mu(G) >= sqrt(n - 1) + 1,

where lambda_1 is the largest adjacency eigenvalue and mu the
matching number. The code searches for counterexamples exhaustively,
randomly, and with Wagner's cross-entropy loop, proves that the
smallest counterexample has 18 vertices, and checks it three ways.
A second example settles Schur numbers with Z3 and a SAT solver
whose proofs are checked by DRAT-trim.

| Path | Contents |
|---|---|
| `cx/wagner.py` | The conjecture as a predicate with three answers |
| `cx/claims.py` | What a search returns: counterexample, report, failure |
| `cx/search.py` | All small graphs, random graphs and trees, cross-entropy |
| `cx/trees.py` | Every free tree once (Wright, Richmond, Odlyzko, McKay) |
| `cx/kernel.py` | Compiled census: matching, degree, an exact bound |
| `cx/exact.py` | Jacobs-Trevisan in exact arithmetic over Q(sqrt(d)) |
| `cx/census.py` | The census as a resumable experiment (command line) |
| `cx/recheck.py` | An independent check with a rational certificate |
| `cx/minimize.py` | Spanning trees and canonical forms of witnesses |
| `cx/schur.py` | Schur numbers with Z3 and with CaDiCaL via PySAT |
| `expkit/` | The experiment kit of Chapter 5 |
| `examples/` | The scripts whose output the chapter prints |
| `slurm/ch6_run.sbatch` | Every measurement of the chapter in one job |
| `tools/get-drat-trim.sh` | Builds the DRAT-trim proof checker |
| `runs/` | Recorded runs: the tables of the chapter come from here |

The listings in the chapter are taken verbatim from these files.

## Requirements

Python 3.12 or later, then

```bash
pip install -r requirements.txt
tools/get-drat-trim.sh          # needs git and a C compiler
export PATH="$PWD/tools:$PATH"  # makes drat-trim available
```

## Tests

```bash
python -m unittest discover -s tests
```

The test of the DRAT proof is skipped if `drat-trim` is not on the
PATH.

## The census

```bash
python -m cx.census configs/trees.json --n 19 --merge
python -m cx.census configs/trees.json --n 24 --task 0 --tasks 4
python examples/census_table.py runs
```

The bound in `cx/kernel.py` decides almost every tree in integer
arithmetic; every other tree is decided exactly in `cx/exact.py`. No
floating-point number enters a census result.

## Demos

```bash
python examples/predicate_demo.py
python examples/small_graphs.py
python examples/random_search.py
python examples/cem_rates.py
python examples/schur_demo.py
python examples/walk_cost.py
python examples/triage_demo.py
```

On a SLURM cluster, `slurm/ch6_run.sbatch` runs the tests, the
Schur timings, the cross-entropy rates, and the census of all trees
with 17 to 30 vertices on one node with 16 cores and writes
everything to `runs/<date>-<host>/`.
