# Chapter 9: Certified Computation

Code for Chapter 9 of *Hands-On AI for Mathematical Discovery*. The
chapter turns the floating-point results of Chapter 8 into certified
ones: ball arithmetic with rigorous error bounds, certificates that a
short checker can verify, and independent re-verification with
different algorithms, arithmetics, and code.

| Path | Contents |
|---|---|
| `cert/balls.py` | Ball helpers, sign decision at increasing precision, Rump's expression |
| `cert/certificates.py` | Producers: Lanczos vector, matching with vertex cover |
| `cert/check.py` | Checkers: Collatz-Wielandt bounds, matching against cover (python-flint only) |
| `cert/store.py` | Certificates as files, floats in hexadecimal |
| `cert/quotient.py` | Equitable leaf partition and its quotient matrix |
| `cert/newton.py` | Interval Newton: isolate and refine the zeros of a function |
| `examples/` | The scripts whose output the chapter prints |
| `run_all.sh` | Runs the tests and all examples, writes their output to `runs/` |
| `tests/` | Unit tests |
| `runs/2026-12-26-cloud/` | The recorded run printed in the chapter |

The listings in the chapter are taken verbatim from these files.

The examples reuse two earlier chapters, which must lie next to this
folder, as in the repository: the sandbox and the recorded programs
of `../Chapter08`, and the exact eigenvalue count of Jacobs and
Trevisan in `../Chapter06/cx/exact.py`.

## Requirements

Python 3.12 or later, then

```bash
pip install -r requirements.txt
```

No GPU is needed; everything runs in seconds on a laptop.

## Running

From this folder:

```bash
python -m unittest discover -s tests
./run_all.sh                     # outputs to runs/<date>-<host>
RUN=runs/mine ./run_all.sh       # or to a folder of your choice
```

or a single example, for instance `python examples/tie.py`.

## Recorded run

`runs/2026-12-26-cloud/` was made with `run_all.sh` on an Intel Xeon
processor in a cloud workspace, Python 3.13.18, with the package
versions in `requirements.txt` (see `env.json` and `lscpu.txt`).
`chain-10000.json` is the certificate written by
`examples/certificate_file.py`; `python examples/check_file.py
runs/2026-12-26-cloud/chain-10000.json` checks it again.
