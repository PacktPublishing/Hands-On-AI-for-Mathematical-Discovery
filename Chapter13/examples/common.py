"""What the examples share: the system for trees, assembled."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from dsys import book  # noqa: E402

book.use()

from bench.claims import raw  # noqa: E402
from cg.llm import bounds  # noqa: E402
from dsys.critic import Critic  # noqa: E402
from dsys.generate import BoundReader, Recorded  # noqa: E402
from dsys.orchestrator import Orchestrator  # noqa: E402
from dsys.policy import Policy  # noqa: E402
from dsys.formal import gate  # noqa: E402
from problems.trees import Problem  # noqa: E402
from problems.trees_lean import formalize  # noqa: E402

MODEL = "openai/gpt-oss-120b"


class Benchmark(Recorded):
    """Round 1 is the recorded output of Chapter 7."""

    def __init__(self, reader):
        self.reader = reader

    def ask(self, rnd, feedback):
        return (raw() if rnd == 1 else {"items": []}), 0

    def read(self, raw_output):
        return self.reader.read(raw_output)


def system(root, config="configs/bench.json", formal=True,
           generator=None, data="data"):
    policy = Policy.load(HERE / config)
    problem = Problem(policy.census[1], HERE / data)
    reader = BoundReader(bounds, MODEL)
    gen = generator or Benchmark(reader)
    lean = gate(formalize) if formal is True else formal
    return Orchestrator(problem, gen, Critic(problem), policy,
                        root, lean)
