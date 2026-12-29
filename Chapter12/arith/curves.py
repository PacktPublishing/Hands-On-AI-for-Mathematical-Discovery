"""Elliptic curves from Cremona's tables: root numbers, Frobenius
traces a_p, and averages of a_p over a range of conductors."""

import numpy as np
from cypari2 import Pari

pari = Pari(size=64 * 2**20, sizemax=2**31)
PRIMES = [int(p) for p in pari.primes(168)]  # the primes below 1000


def classes(lines, lo, hi):
    """(N, a-invariants, rank) of the first curve of each isogeny
    class with lo < N <= hi, from lines of an allcurves file."""
    for line in lines:
        N, _, number, ainvs, rank, _ = line.split()
        if number == "1" and lo < int(N) <= hi:
            yield int(N), ainvs, int(rank)


def traces(ainvs, top):
    """a_p for all primes p <= top, good and bad, from ellan."""
    E = pari.ellinit(ainvs)
    an = pari.vecextract(pari.ellan(E, top), pari.primes([2, top]))
    return E, np.array(list(pari.Vecsmall(an)), np.int32)


def curve_data(lines, lo, hi, top):
    """For all classes in (lo, hi]: N, rank, root number w, whether
    the curve is semistable, the product -prod(-a_p) over p | N, a_p
    for p < 1000, and sums of a_p, w a_p, and a_p^2 over the classes
    for every prime p <= top."""
    N, rank, w, semi, local, small = [], [], [], [], [], []
    total = np.zeros(len(pari.primes([2, top])))
    signed, square = np.zeros_like(total), np.zeros_like(total)
    for n, ainvs, r in classes(lines, lo, hi):
        E, a = traces(ainvs, top)
        bad = [int(pari.ellap(E, p)) for p in pari.factor(n)[0]]
        N.append(n), rank.append(r), small.append(a[:168])
        w.append(int(pari.ellrootno(E)))
        semi.append(0 not in bad)          # no additive prime
        local.append(-int(np.prod([-x for x in bad])))
        total += a
        signed += w[-1] * a
        square += a * a
    return dict(N=np.array(N), rank=np.array(rank), w=np.array(w),
                semi=np.array(semi), local=np.array(local),
                a=np.array(small, np.int16), total=total,
                signed=signed, square=square, count=len(N))


COMMIT = "6fedd3ab463a70e52061ebc0b04832ad19fd2e01"  # 2026-11-23
URL = ("https://raw.githubusercontent.com/JohnCremona/ecdata/"
       f"{COMMIT}/allcurves/allcurves.")


def table(lo, hi):
    """The lines of Cremona's files that cover lo < N <= hi; files
    that are missing are downloaded from GitHub."""
    import os
    from pathlib import Path
    from urllib.request import urlretrieve
    folder = os.environ.get("CH12_CACHE", "cache") + "/cremona"
    lines = []
    for start in range(lo // 10000 * 10000, hi + 1, 10000):
        name = f"{start:05d}-{start + 9999:05d}"
        path = Path(folder) / f"allcurves.{name}"
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            urlretrieve(URL + name, path)
        lines += path.read_text().splitlines()
    return lines


def _job(task):
    lines, lo, hi, top = task
    return curve_data(lines, lo, hi, top)


def window(M, workers=2):
    """curve_data for all classes with M < N <= 2M and p <= 2M, in
    parts of about 100 classes."""
    from multiprocessing import Pool
    lines = [s for s in table(M, 2 * M) if s.split()[2] == "1"
             and M < int(s.split()[0]) <= 2 * M]
    tasks = [(lines[i:i + 100], M, 2 * M, 2 * M)
             for i in range(0, len(lines), 100)]
    with Pool(workers) as pool:
        parts = pool.map(_job, tasks, chunksize=1)
    out = {k: np.concatenate([p[k] for p in parts])
           for k in ("N", "rank", "w", "semi", "local", "a")}
    for k in ("total", "signed", "square"):
        out[k] = sum(p[k] for p in parts)
    out["count"] = sum(p["count"] for p in parts)
    out["primes"] = np.array([int(p) for p in
                              pari.primes([2, 2 * M])])
    return out


if __name__ == "__main__":
    import sys
    import time
    M, path = int(sys.argv[1]), sys.argv[2]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    t = time.time()
    data = window(M, workers)
    np.savez_compressed(path, **data)
    print(f"{data['count']} classes with {M} < N <= {2 * M} in "
          f"{time.time() - t:.0f} s")
