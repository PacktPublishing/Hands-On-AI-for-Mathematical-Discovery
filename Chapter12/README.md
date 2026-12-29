# Chapter 12: Capstone II - AI-Assisted Number Theory

From data about numbers to explicit statements: class numbers of
quadratic fields and root numbers of elliptic curves, what models
learn from them, which theorems they rediscover, and predictions
that were written down before the data to test them existed.

    pip install -r requirements.txt
    python -m unittest discover -s tests
    ./run_all.sh            # data and all examples, 30 minutes

The recorded run `2026-12-28-cloud` predates `examples/constants.py`
in `run_all.sh`; its `constants.txt` was run right after it.

| Folder | Content |
|---|---|
| `arith/` | quadratic fields and elliptic curves with PARI, genus theory, independent checks of the labels, the constant of a theorem |
| `examples/` | one script for every output in the chapter |
| `predictions/` | what the large run should show, written before it |
| `detective/` | a language model as a leak detective |
| `slurm/` | the large run and the detective on a cluster |
| `runs/` | recorded outputs, see below |

| Example | Question |
|---|---|
| `labels.py` | Are the class numbers and root numbers right? |
| `onetwo.py` | Class number 1 or 2: what does a model learn? |
| `onethree.py` | Class number 1 or 3: which features carry the signal? |
| `euler.py` | What does a linear model for log h learn? |
| `zones.py` | Which patterns of a_p never occur for class number 1? |
| `torsion.py` | How fast does the 3-torsion approach 4/3? |
| `rootno.py`, `transfer.py` | The root number of an elliptic curve from its a_p |
| `murmur.py` | Murmurations in three ranges of conductors |
| `predict.py`, `check.py` | The predictions, and their test |

## Data

The class groups come from PARI through cypari2 and assume the
generalized Riemann hypothesis; `labels.py` checks samples without
it. The curves come from John Cremona's tables,
https://github.com/JohnCremona/ecdata, at commit `6fedd3a`
(2026-11-23); `arith/curves.py` downloads the files it needs. Nothing
large is stored in this folder: `run_all.sh` writes the tables to
`cache/`, about 150 MB.

## The large run

`predictions/predictions.json` was committed before the run on the
cluster. `slurm/ch12_check.sbatch` computes all real quadratic fields
with D < 1e8 and all isogeny classes with 2^13 < N <= 2^18 on one
node with 128 cores and tests the predictions; `slurm/ch12_detective.sbatch`
asks gpt-oss-120b on one GPU. On rci-head:

    git clone --depth 1 --filter=blob:none --sparse \
      git@github.com:PacktPublishing/Hands-On-AI-for-Mathematical-Discovery.git \
      ~/ch12/repo
    git -C ~/ch12/repo sparse-checkout set Chapter12
    bash ~/ch12/repo/Chapter12/slurm/holen.sh
    bash ~/ch12/repo/Chapter12/slurm/starten.sh

## Recorded runs

| Folder in `runs/` | What | Where |
|---|---|---|
| `2026-12-28-cloud` | `run_all.sh` | two cores in the cloud |
| `2026-12-29-cluster` | the large run and the detective, see its README | 128 cores and one GPU of the EDIH Hamburg |
