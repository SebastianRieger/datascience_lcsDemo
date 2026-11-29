"""Roulette-Rad-Auswahl, genutzt von Deletion und GA-Selektion."""

from collections.abc import Sequence

import numpy as np


def roulette_wheel(weights: Sequence[float], rng: np.random.Generator) -> int:
    """Index mit Wahrscheinlichkeit proportional zum Gewicht."""
    choice_point = rng.random() * sum(weights)
    running_sum = 0.0
    for index, weight in enumerate(weights):
        running_sum += weight
        if running_sum > choice_point:
            return index
    return len(weights) - 1  # nur bei Rundung oder lauter Nullgewichten erreichbar
