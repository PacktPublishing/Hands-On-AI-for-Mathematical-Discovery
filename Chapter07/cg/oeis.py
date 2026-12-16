"""Look up integer sequences in a local copy of the OEIS. The file
stripped.gz has one line per sequence, 'A000045 ,0,1,1,2,3,5,...',
and names.gz one line 'A000045 Fibonacci numbers: ...' per name.
tools/get-oeis.sh downloads both into data/."""

import gzip
import itertools


def load(path="data/stripped.gz"):
    seqs = {}
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            if line.startswith("A"):
                anum, terms = line.split(" ", 1)
                seqs[anum] = "," + terms.strip().strip(",") + ","
    return seqs


def load_names(path="data/names.gz"):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return dict(line.rstrip("\n").split(" ", 1) for line in f
                    if line.startswith("A"))


def search(seqs, terms):
    """A-numbers whose terms contain the given terms in a row."""
    key = "," + ",".join(map(str, terms)) + ","
    return [a for a, s in seqs.items() if key in s]


def transforms(terms):
    """The terms, their first differences, and their partial
    sums."""
    yield "terms", list(terms)
    yield "differences", [b - a for a, b in zip(terms, terms[1:])]
    yield "partial sums", list(itertools.accumulate(terms))


def lookup(seqs, terms, names=None, show=3):
    """One line per transform: how many sequences contain it, and
    the first few of them."""
    for label, t in transforms(terms):
        hits = search(seqs, t)
        print(f"{label:>12}: {len(hits)} sequences")
        for a in hits[:show]:
            name = names.get(a, "") if names else ""
            print(f"{'':14}{a} {name[:52]}")
