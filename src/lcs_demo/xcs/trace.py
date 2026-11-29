"""Protokoll eines Lernschritts: genau das, was die Oberfläche später anzeigt."""

from dataclasses import dataclass

from lcs_demo.xcs.classifier import Classifier


@dataclass(frozen=True)
class GAEvent:
    """Ein Lauf des genetischen Algorithmus."""

    offspring: list[Classifier]  # Kopien der beiden Kinder
    subsumed_by_parent: int  # wie viele davon in einem Elternteil aufgingen
