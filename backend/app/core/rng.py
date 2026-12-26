"""Deterministic serializable PRNG wrapper for reproducible universes and experiments."""
from __future__ import annotations

import base64
import pickle
import random


class DeterministicRNG:
    def __init__(self, seed: int = 42, state_b64: str | None = None):
        self.seed = seed
        self._rng = random.Random(seed)
        if state_b64:
            try:
                raw = base64.b64decode(state_b64.encode("ascii"))
                self._rng.setstate(pickle.loads(raw))
            except Exception:
                self._rng = random.Random(seed)

    def dump_state(self) -> str:
        return base64.b64encode(pickle.dumps(self._rng.getstate())).decode("ascii")

    def random(self) -> float:
        return self._rng.random()

    def uniform(self, a: float, b: float) -> float:
        return self._rng.uniform(a, b)

    def randint(self, a: int, b: int) -> int:
        return self._rng.randint(a, b)

    def choice(self, seq):
        return self._rng.choice(seq)

    def shuffle(self, seq) -> None:
        self._rng.shuffle(seq)
