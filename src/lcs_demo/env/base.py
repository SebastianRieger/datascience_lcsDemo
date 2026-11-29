"""Gemeinsame Schnittstelle der Umgebungen."""

from typing import Protocol


class Environment(Protocol):
    """Was XCS von einer Umgebung braucht."""

    @property
    def num_actions(self) -> int: ...

    def reset(self) -> None:
        """Neues Problem bzw. neue Episode beginnen."""

    def observe(self) -> str:
        """Aktueller Zustand als String aus 0 und 1."""
        ...

    def execute(self, action: int) -> float:
        """Aktion ausführen und den Reward zurückgeben."""
        ...

    def end_of_problem(self) -> bool:
        """True, wenn nach der letzten Aktion das Problem beendet ist."""
        ...
