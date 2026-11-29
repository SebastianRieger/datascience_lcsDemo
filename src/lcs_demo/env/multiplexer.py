"""Boolescher Multiplexer, das Standard-Testproblem für XCS."""

import numpy as np


class Multiplexer:
    """Die ersten address_bits Bits wählen eines der folgenden Datenbits aus.

    Gesucht ist der Wert dieses Datenbits. Reward 1000 bei richtiger Antwort, sonst 0.
    Jedes Problem endet nach einer Aktion (Single-Step).
    """

    num_actions = 2

    def __init__(self, rng: np.random.Generator, address_bits: int = 2) -> None:
        self._rng = rng
        self.address_bits = address_bits
        self.length = address_bits + 2**address_bits
        self.reset()

    def reset(self) -> None:
        self._situation = "".join(str(bit) for bit in self._rng.integers(0, 2, size=self.length))
        self._done = False

    def observe(self) -> str:
        return self._situation

    def correct_action(self, situation: str) -> int:
        address = int(situation[: self.address_bits], 2)
        return int(situation[self.address_bits + address])

    def execute(self, action: int) -> float:
        self._done = True
        return 1000.0 if action == self.correct_action(self._situation) else 0.0

    def end_of_problem(self) -> bool:
        return self._done
