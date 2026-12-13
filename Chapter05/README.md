# Chapter 5: Reproducible Mathematical Experiments

Code for Chapter 5 of *Hands-On AI for Mathematical Discovery*. The running
example is a census of the basins of the map

    T(x) = (3x - 1)/2 for odd x,   T(x) = x/2 for even x,

which has three known cycles among the positive integers (through 1, 5,
and 17). The census labels every starting value with the cycle its orbit
enters; the code turns it into a reproducible, resumable experiment and
then makes it fast without changing a single count.

| Path | Contents |
|---|---|
| `expkit/config.py` | Canonical JSON, configuration keys, loading with validation |
| `expkit/provenance.py` | Manifests: commit, packages, CPU, GPU, SLURM job |
| `expkit/store.py` | Write-once JSON records with a checksum |
| `expkit/runner.py` | Shards in dyadic windows, resume, merge |
| `basins/maps.py` | The maps and the jump tables (k steps at once) |
| `basins/reference.py` | The reference census with exact integers |
| `basins/kernels.py` | One labeling function for Python, CPU JIT, and parallel CPU |
| `basins/gpu.py` | The same function as a GPU kernel (Numba CUDA) |
| `basins/config.py`, `experiment.py` | The census as an experiment (command line) |
| `basins/sample.py` | Seeded samples far beyond enumeration |
| `basins/report.py` | Derived shares per dyadic window |
| `examples/` | The demos printed in the chapter, the profile, the benchmark |
| `configs/3x-1.json` | The census below 10^8 |
| `slurm/` | One job for all measurements; a job array for a large census |
| `runs/` | Recorded runs: the tables of the chapter come from here |

The listings in the chapter are taken verbatim from these files.

## Requirements

Python 3.12 or later. For the CPU versions:

```bash
pip install -r requirements.txt
```

For the GPU version, an NVIDIA GPU and:

```bash
pip install -r requirements-gpu.txt
```

## Tests

```bash
python -m unittest discover -s tests
```

The tests need no GPU. They compare every version with the reference on
four maps, reproduce the published counts below 10^8 of the C program
`basin.c` (Sultanow/collatz, folder *07 Basins of Attraction*), run the
same code with the JIT switched off (`NUMBA_DISABLE_JIT=1`) and the GPU
kernel in Numba's CUDA simulator (`NUMBA_ENABLE_CUDASIM=1`), and check
resume, damaged shards, and write-once records.

## The census

```bash
python -m basins.experiment configs/3x-1.json --merge
python -m basins.experiment configs/3x-1.json --target parallel --merge
python -m basins.experiment configs/3x-1.json --end 10000000000 \
    --target gpu --shard 268435456 --merge
python -m basins.report runs/<key>/result.json
```

`--target` and `--k` change how the census is computed, not what: they are
not part of the key, and the result hash stays the same. An interrupted
run continues where it stopped; `--stop-after N` simulates an interruption.

## Demos and measurements

```bash
python examples/reference_demo.py
python examples/jump_demo.py
python examples/seeds_demo.py
python examples/precision_demo.py
python examples/summation_demo.py
python examples/profile_reference.py
python examples/bench.py --json runs/bench.json
```

On a SLURM cluster, `slurm/ch5_run.sbatch` runs the tests, the profile, the
benchmark, and the census below 10^10 and 10^11 on CPU and GPU in one job
and writes everything to `runs/<date>-<host>/`.

## A note on Numba's cache

`count_serial` and `count_parallel` compile the same Python function.
Numba names its cache files after the function and its source line, so
both would share one cache entry, and whichever was compiled first would
be loaded for both. The parallel version is therefore not cached.
