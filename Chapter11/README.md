# Chapter 11: Capstone I - Can You Hear the Shape of an Ellipsoid?

From a body to its frequencies and back: a benchmark of eigenvalue
solvers, a check that no level is missing, and three ways to hear a
shape.

    pip install -r requirements.txt
    python -m unittest discover -s tests
    ./run_all.sh            # everything without a GPU, 15 minutes

| Folder | Content |
|---|---|
| `hearing/` | the solver without a mesh, finite elements, inertia counts, the way back from levels to axes, rational certificates |
| `graph/` | ribbon graphs, echoes in a spectrum, the search for all graphs with given cusps |
| `blind/` | the blind test: 24 bodies, a sandbox, a judge with hidden levels |
| `examples/` | one script for every output in the chapter |
| `data/` | the reference spectrum, spectra of the published benchmark, spectra of two surfaces |
| `runs/` | recorded outputs, see below |

| Example | Question |
|---|---|
| `degree.py` | How many levels of the ball does a basis get right? |
| `reference.py` | All 2050 levels of the ellipsoid (1, 1.5, 2.3) up to 449.12 |
| `mesh.py`, `published.py` | How good are finite elements? |
| `missed.py` | Which recipes lose levels without a word? |
| `average.py`, `staircase.py` | What does Weyl's law hear, and does it notice a missing level? |
| `three.py`, `folds.py` | Do three levels determine an ellipsoid? |
| `edge.py`, `pair.py`, `certify.py` | Two ellipsoids that share levels 1, 2, and 4 |
| `graph.py`, `deaf.py` | Hearing the wires of a graph, and where that ends |

`python examples/folds.py 26 34` repeats the search for folds with more
polynomials, which takes 17 minutes; its output is `folds-26-34.txt`
in the recorded run.

## Data

`data/published/` comes from Sultanow, Hatziiliou, Faubel-Teich, and
Amir, *Hearing Ellipsoids*, AppliedMath 6 (2026), 179, and
`data/surfaces.npz` from the note *Hearing the Graph?*; both belong to
https://github.com/Sultanow/cone-operator-lab. `data/reference.txt` is
the output of `examples/reference.py`.

## The blind test

`python -m blind.baseline` solves the cases without a language model.
`python -m blind.solution` sends one hand-written program through the
same sandbox and judge and shows that all ellipsoids can be solved with
the means of the model.
With a server that speaks the OpenAI protocol:

    python -m blind.run --url http://localhost:8000/v1 \
      --mode tools --out runs/main/tools.jsonl
    python -m blind.report runs/main/alone.jsonl runs/main/tools.jsonl
    python -m blind.show runs/main/tools.jsonl case07 0

`slurm/ch11_blind.sbatch` runs all of it with gpt-oss-120b on one GPU.
`python -m blind.habits LOG` counts how the model worked.

## The theorem

That the pair of `pair.py` exists exactly is proved by `theorem.py` in
https://github.com/Sultanow/cone-operator-lab/tree/main/ellipsoid-three-levels.

## Recorded runs

| Folder in `runs/` | What | Where |
|---|---|---|
| `2026-12-27-cloud` | everything without a GPU | two cores in the cloud |
| `2026-12-27-gpu-first` | the first blind test, with a faulty harness; evidence, not a result | RTX PRO 6000, vLLM 0.33.0 |
| `2026-12-28-gpu` | the blind test of the chapter | RTX PRO 6000, vLLM 0.33.0 |
| `2026-12-28-theorem` | output of `theorem.py` from the repository above | two cores in the cloud |

The conversations with tools are in `tools.jsonl.gz`; unpack the file
with `gunzip -k` before you use `blind.show` or `blind.habits`. Paths of
the home directory in the logs are replaced by `/home/user`. The answers
without tools come from the first campaign, whose faults did not affect
them. To recheck the accepted programs, use NumPy 2.3 and install
mpmath; two of the programs need them.
