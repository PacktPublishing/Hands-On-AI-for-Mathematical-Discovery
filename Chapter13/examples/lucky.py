"""The same system on a new problem: Euler's lucky numbers. Only
the problem module and the claims are new.
Usage: python examples/lucky.py ROOT"""

import sys
from collections import Counter

from common import HERE

from dsys.critic import Critic
from dsys.formal import gate
from dsys.generate import Recorded
from dsys.human import export
from dsys.orchestrator import Orchestrator
from dsys.policy import Policy
from problems.lucky import Problem, formalize

CLAIMS = [
    ("lucky = {2, 3, 5, 11, 17, 41}", "Euler 1772, as told"),
    ("lucky = {2, 3, 5, 11, 17, 41, 163}", "Heegner's 163 added"),
    ("lucky = {3, 5, 11, 17, 41}", "a list that starts at 3"),
    ("lucky = {2, 3, 5, 11, 17}", "a list that stops at 17")]

problem = Problem()
o = Orchestrator(problem, Recorded(CLAIMS), Critic(problem),
                 Policy.load(HERE / "configs" / "lucky.json"),
                 sys.argv[1], gate(formalize))
for r in o.run():
    scope = r["scope"].split(";")[0].replace("certified: ", "")
    print(f"{r['claim']:36s} {r['verdict']:7s} {r['level']}  "
          + scope.replace("counterexample of size ", "p = ")
          .replace("n = ", "p = "))
print("cards: " + ", ".join(f"{n} {k}" for k, n in sorted(
    Counter(c["kind"] for c in o.cards).items())))
export(o.cards, o.decided, HERE / sys.argv[1] / "cards.md")
