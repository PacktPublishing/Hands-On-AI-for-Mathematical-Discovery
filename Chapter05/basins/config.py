"""What a basin census computes, and how."""

from dataclasses import dataclass, field

from expkit.config import EXECUTION


@dataclass(frozen=True)
class BasinConfig:
    SEMANTICS = "basins/1"  # change when the result's meaning does
    # what: these fields determine the result
    q: int = 3
    c: int = -1
    cycles: tuple = (1, 5, 17)
    start: int = 1
    end: int = 10**8
    max_steps: int = 10**6
    limit_bits: int = 120
    # how: these fields must not change the result
    target: str = field(default="serial", metadata=EXECUTION)
    shard: int = field(default=1 << 24, metadata=EXECUTION)
    table: int = field(default=1 << 20, metadata=EXECUTION)
    k: int = field(default=16, metadata=EXECUTION)

    def __post_init__(self):
        object.__setattr__(self, "cycles", tuple(self.cycles))

    def validate(self):
        if self.q % 2 == 0 or self.c % 2 == 0:
            raise ValueError("q and c must be odd")
        if not 1 <= self.start < self.end <= 2**62:
            raise ValueError("need 1 <= start < end <= 2**62")
        if not 0 < len(self.cycles) <= 253:
            raise ValueError("between 1 and 253 cycles")
        if self.target not in ("serial", "parallel", "gpu"):
            raise ValueError(f"unknown target {self.target!r}")
        if not 1 <= self.k <= 24 or self.shard < 1:
            raise ValueError("need 1 <= k <= 24 and shard >= 1")
