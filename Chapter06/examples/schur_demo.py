"""Schur numbers with a solver: a coloring is a counterexample, and
an unsatisfiable formula comes with a proof that a separate program
checks. Needs drat-trim on the PATH for the last step."""

import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, ".")
from cx.schur import is_schur_coloring, schur_cnf, schur_z3, solve

for n in (13, 14):
    c = schur_z3(n, 3)
    print(f"Z3, 3 colors, 1..{n}: " + (
        f"{''.join(map(str, c))}  valid: {is_schur_coloring(c)}"
        if c else "no coloring"))

c = solve(schur_cnf(44, 4), 44, 4)
print(f"SAT, 4 colors, 1..44: {''.join(map(str, c))}")
print(f"  valid: {is_schur_coloring(c)}")
tmp = tempfile.mkdtemp()
cnf, drat = f"{tmp}/schur-45-4.cnf", f"{tmp}/schur-45-4.drat"
for sym in (0, 1, 2):
    proof = drat if sym == 2 else None
    t0 = time.perf_counter()
    c = solve(schur_cnf(45, 4, sym), 45, 4, proof)
    fixed = ("no color fixed", "color of 1 fixed",
             "colors of 1 and 2 fixed")[sym]
    print(f"SAT, 4 colors, 1..45, {fixed}: "
          f"{'coloring' if c else 'unsatisfiable'}, "
          f"{time.perf_counter() - t0:.1f} s")

schur_cnf(45, 4, 2).to_file(cnf)
lines = sum(1 for _ in open(drat))
print(f"proof: {lines:,} lines")
checker = shutil.which("drat-trim")
if checker:
    t0 = time.perf_counter()
    out = subprocess.run([checker, cnf, drat],
                         capture_output=True, text=True).stdout
    verdict = [s for s in out.splitlines() if s.startswith("s ")]
    print(f"drat-trim: {verdict[0]}, "
          f"{time.perf_counter() - t0:.1f} s")
shutil.rmtree(tmp)
