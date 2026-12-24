# Chapter 8: LLM-Guided Evolutionary and Program Search

Code for Chapter 8 of *Hands-On AI for Mathematical Discovery*. The
chapter builds a program search in the style of FunSearch: a
language model writes Python functions `construct(n)` that return a
tree on n vertices, a sandbox runs them, an evaluator scores them,
and a database of islands chooses the programs the model sees next.

The objective continues Chapters 6 and 7: a tree with
lambda_1 + mu as small as possible. Chapter 7 proved

    lambda_1 + mu >= 3 ((n - 1) / 4)^(1/3)

for every tree, so the score lower_bound(n) / (lambda_1 + mu) can
never exceed 1. A score above 1 is a bug in the evaluator, which
makes the problem a good place to study reward hacking.

| Path | Contents |
|---|---|
| `ps/trees.py` | Parent lists, the tree check, lambda_1, mu, the bound |
| `ps/evaluate.py` | The strict and the weak evaluator, an independent check |
| `ps/sandbox.py` | Screens model-written code and runs it with limits |
| `ps/prompt.py` | FunSearch-style prompts and reading the reply |
| `ps/llm.py` | Concurrent client for an OpenAI-compatible server |
| `ps/database.py` | Islands, clusters, and resets |
| `ps/search.py` | The loop, with a log of every sample and resume |
| `programs/` | Star (the seed), path, chain of stars, two cheats |
| `examples/` | The scripts whose output the chapter prints; `failures.py`, `forests.py`, and `compare.py` analyze recorded runs |
| `slurm/ch8_run.sbatch` | The whole chapter in one GPU job |
| `tests/` | Unit tests; `mock_llm.py` stands in for the model |
| `runs/` | Recorded runs: the outputs of the chapter come from here |

The listings in the chapter are taken verbatim from these files.

## Requirements

Python 3.12 or later, then

```bash
pip install -r requirements.txt
```

The search needs an OpenAI-compatible server, for example vLLM with
`openai/gpt-oss-120b` on one GPU, as in Chapters 2 and 7.

## Tests and examples

```bash
python -m unittest discover -s tests
python examples/baselines.py
python examples/sandbox_demo.py
python examples/reward_hacking.py
```

## A search

```bash
vllm serve openai/gpt-oss-120b --max-model-len 16384 \
    --max-num-seqs 32 &
python examples/run_search.py --samples 2000 --islands 4 \
    --out runs/mine/islands4
python examples/report.py runs/mine/islands4
```

`run_search.py` resumes if the folder already holds `samples.jsonl`.
Add `--weak` to score with the weak evaluator, and `--seed` to
repeat a run with other random choices.

The sandbox is a guard against runaway programs, not a security
boundary: run the search on a machine and under an account where a
program that escapes the screen can do no harm.

## Recorded run

`runs/2026-12-24-n31/` holds the run that the chapter prints: node n31
of the EDIH Hamburg cluster, one NVIDIA RTX PRO 6000 Blackwell GPU,
16 cores of an AMD EPYC 9554, Python 3.12.16, vLLM 0.33.0,
`openai/gpt-oss-120b` with low reasoning effort.

| File | Contents |
|---|---|
| `env.json`, `lscpu.txt`, `nvidia-smi.txt`, `nvcc-version.txt`, `vllm-version.txt` | The environment |
| `tests.txt`, `baselines.txt`, `sandbox.txt`, `reward-hacking.txt` | Tests and demonstrations |
| `islands4/`, `islands1/`, `weak/` | The three searches: config, `samples.jsonl` (every sample with its code), `report.txt`, `best.py` |
| `weak-crashed/` | The first run with the weak evaluator, which crashed after 416 samples |
| `report.txt` | The reports of the three searches together |
| `vllm-181068.log`, `vllm-181155.log` | The server logs of the two jobs |
| `failures.txt`, `forests.txt`, `compare.txt` | Analyses of the logs, made afterwards |

The first job (181068) ran the tests, the demonstrations, and the
searches with four islands and with one island. Its run with the weak
evaluator crashed after 416 samples: a program returned a forest
without edges, lambda_1 + mu = 0, and the infinite score broke the
sampling of the database (`ValueError: Total of weights must be
finite`). We added the check for a value of zero to
`ps/evaluate.py`, moved the log to `weak-crashed/`, and submitted the
job again (181155). It skipped the finished searches and ran the
weak search anew.

Made afterwards, on another machine, from the recorded logs and
programs: `weak-crashed/report.txt` and `weak-crashed/best.py`
(with `examples/report.py`), `weak-crashed/sample-270.py` (the code
of sample 270, copied from the log), `failures.txt`, `forests.txt`,
and `compare.txt`:

```bash
R=runs/2026-12-24-n31
python examples/report.py $R/weak-crashed
python examples/failures.py $R/islands4 $R/islands1 $R/weak \
    $R/weak-crashed > $R/failures.txt
python examples/forests.py $R/weak-crashed $R/weak > $R/forests.txt
python examples/compare.py $R/islands4 $R/islands1 $R/weak \
    > $R/compare.txt
```
