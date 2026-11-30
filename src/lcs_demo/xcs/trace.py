"""Protokoll eines Lernschritts: genau das, was die Oberfläche später anzeigt."""

from dataclasses import dataclass
from typing import Literal

from lcs_demo.xcs.classifier import Classifier


@dataclass(frozen=True)
class GAEvent:
    """Ein Lauf des genetischen Algorithmus."""

    offspring: list[Classifier]  # Kopien der beiden Kinder
    subsumed_by_parent: int  # wie viele davon in einem Elternteil aufgingen


@dataclass(frozen=True)
class SetUpdate:
    """Credit Assignment an einem Action Set."""

    target: Literal["previous", "current"]  # welches Action Set aktualisiert wurde
    payoff: float  # P
    changes: list[tuple[Classifier, Classifier]]  # Kopien (vorher, nachher)
    reward: float  # r, aus dem P gebildet wurde
    subsumed: list[str]  # Bedingungen, die in diesem Update entfernt wurden


@dataclass(frozen=True)
class StepTrace:
    """Alles, was in einem Lernschritt passiert ist."""

    situation: str
    match_set: list[Classifier]  # Kopien zum Zeitpunkt der Aktionswahl
    covered: list[Classifier]  # durch Covering neu erzeugt
    prediction_array: list[float | None]
    action: int  # das Action Set sind die Regeln des Match Sets mit dieser Aktion
    explored: bool  # Aktion zufällig gewählt
    reward: float
    end_of_problem: bool
    updates: list[SetUpdate]
    ga_events: list[GAEvent]
