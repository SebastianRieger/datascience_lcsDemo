"""Prediction Array, Aktionswahl und Action Set."""

import numpy as np

from lcs_demo.xcs.classifier import Classifier
from lcs_demo.xcs.config import Config


def generate_prediction_array(
    match_set: list[Classifier], num_actions: int
) -> list[float | None]:
    """Butz & Wilson, GENERATE PREDICTION ARRAY: fitnessgewichtetes p je Aktion."""
    prediction_array: list[float | None] = []
    for action in range(num_actions):
        advocates = [cl for cl in match_set if cl.action == action]
        fitness_sum = sum(cl.fitness for cl in advocates)
        if fitness_sum > 0:
            weighted = sum(cl.prediction * cl.fitness for cl in advocates)
            prediction_array.append(weighted / fitness_sum)
        else:
            prediction_array.append(None)
    return prediction_array


def greedy_action(prediction_array: list[float | None]) -> int | None:
    """Aktion mit der höchsten Vorhersage; None, wenn es keine Vorhersage gibt.

    Bei Gleichstand gewinnt die kleinste Aktionsnummer.
    """
    available = {a: p for a, p in enumerate(prediction_array) if p is not None}
    return max(available, key=lambda action: available[action]) if available else None


def select_action(
    prediction_array: list[float | None],
    explore: bool,
    config: Config,
    rng: np.random.Generator,
) -> tuple[int, bool]:
    """Butz & Wilson, SELECT ACTION: zufällig (Exploration) oder die höchste Vorhersage.

    Gibt (Aktion, zufällig gewählt) zurück.
    """
    if explore and rng.random() < config.p_explr:
        available = [a for a, p in enumerate(prediction_array) if p is not None]
        return int(rng.choice(available)), True
    best = greedy_action(prediction_array)
    if best is None:
        raise ValueError("Leeres Prediction Array: Das Match Set hat keine Regeln.")
    return best, False


def generate_action_set(match_set: list[Classifier], action: int) -> list[Classifier]:
    """Butz & Wilson, GENERATE ACTION SET: alle Regeln des Match Sets mit dieser Aktion."""
    return [cl for cl in match_set if cl.action == action]
