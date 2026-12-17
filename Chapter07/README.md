# Chapter 7: Conjecture Generation from Experimental Data

Code for Chapter 7 of *Hands-On AI for Mathematical Discovery*. The
chapter turns data about trees into conjectures and tests each one
on data it has not seen. It starts from the conjecture of Aouchiche
and Hansen refuted in Chapter 6,

    lambda_1(G) + mu(G) >= sqrt(n - 1) + 1,

regenerates it from the trees with at most 16 vertices, and shows
why it fails. Then it mines inequalities between nine invariants
(Graffiti's Dalmatian heuristic), finds polynomial relations by
linear algebra, measures how fast min(lambda_1 + mu) grows, looks up
sequences in a local copy of the OEIS, and evolves bounds with a
genetic program and with a language model.

| Path | Contents |
|---|---|
| `cg/record.py` | A conjecture as a record, and its test on a table |
| `cg/invariants.py` | Nine invariants of a tree |
| `cg/table.py` | Tables of all trees, cached in `data/` |
| `cg/envelope.py` | Extremal values per n and formulas that fit them |
| `cg/miner.py` | Inequalities mined with the Dalmatian heuristic |
| `cg/regress.py` | Integer relations from a null space; local slopes |
| `cg/chains.py` | Chains of stars, the double-broom counterexamples |
| `cg/oeis.py` | Lookups in a local copy of the OEIS |
| `cg/expr.py` | A parser for arithmetic that never calls eval |
| `cg/gp.py` | Genetic programming for bounds |
| `cg/llm.py` | Prompt and reader for a language model |
| `cx/` | From Chapter 6: all free trees, and the predicate |
| `expkit/` | The experiment kit of Chapter 5 (provenance only) |
| `data/ch6-census/` | Results of the census of Chapter 6, n = 17..30 |
| `examples/` | The scripts whose output the chapter prints |
| `slurm/ch7_run.sbatch` | Every CPU computation of the chapter in one job |
| `slurm/ch7_llm.sbatch` | vLLM with gpt-oss-120b and the LLM client |
| `tools/get-oeis.sh` | Downloads `stripped.gz` and `names.gz` |
| `runs/` | Recorded runs: the outputs of the chapter come from here |

The listings in the chapter are taken verbatim from these files.

## Requirements

Python 3.12 or later, then

```bash
pip install -r requirements.txt
tools/get-oeis.sh   # optional: the OEIS lookups need it
```

The OEIS is licensed under CC BY-SA 4.0; its files stay out of the
repository. The language model needs an OpenAI-compatible server,
for example vLLM as in Chapter 2.

## Tests and examples

```bash
python -m unittest discover -s tests
python examples/envelope_demo.py
python examples/mine_demo.py
python examples/mine_test.py        # builds the table for n = 17..20
python examples/broom_relation.py
python examples/power_law.py
python examples/sequences.py
python examples/gp_demo.py
python examples/llm_conjectures.py --url http://localhost:8000/v1
```

The first run of `mine_test.py` takes a few minutes, because it
computes the invariants of all 1,313,516 trees with 17 to 20
vertices; afterwards the table is loaded from `data/`.

## Recorded runs

| Run | Contents |
|---|---|
| `runs/2026-12-17-n12/` | CPU job `slurm/ch7_run.sbatch` on one node with an AMD EPYC 9554 (2 cores): tests, envelope, miner and its test on n = 17..20, regression, power law, sequences with OEIS lookups, genetic program; `env.json` records the environment |
| `runs/2026-12-18-n33/llm/` | GPU job `slurm/ch7_llm.sbatch` on one NVIDIA RTX PRO 6000 Blackwell (96 GB): vLLM 0.33.0 with `openai/gpt-oss-120b`; the prompt, all five replies (`replies.jsonl`), the tested records (`conjectures.jsonl`), the job's own summary, and `replay.txt`, the output printed in the chapter |

`replay.txt` comes from evaluating the saved replies again, without a
server:

```bash
python examples/llm_conjectures.py --replay runs/2026-12-18-n33/llm
```
