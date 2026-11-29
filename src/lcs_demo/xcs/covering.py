"""Match Set bilden und fehlende Aktionen durch Covering ergänzen."""

import numpy as np

from lcs_demo.xcs.classifier import Classifier
from lcs_demo.xcs.config import Config
from lcs_demo.xcs.matching import does_match
from lcs_demo.xcs.population import Population, delete_from_population, insert_in_population


def generate_covering_classifier(
    match_set: list[Classifier],
    situation: str,
    num_actions: int,
    time: int,
    config: Config,
    rng: np.random.Generator,
) -> Classifier:
    """Butz & Wilson, GENERATE COVERING CLASSIFIER: passt zum Zustand, neue Aktion."""
    condition = "".join("#" if rng.random() < config.p_hash else symbol for symbol in situation)
    present = {cl.action for cl in match_set}
    missing = [action for action in range(num_actions) if action not in present]
    return Classifier(
        condition=condition,
        action=int(rng.choice(missing)),
        prediction=config.p_I,
        error=config.epsilon_I,
        fitness=config.F_I,
        experience=0,
        time_stamp=time,
        action_set_size=1.0,
        numerosity=1,
    )


def generate_match_set(
    population: Population,
    situation: str,
    num_actions: int,
    time: int,
    config: Config,
    rng: np.random.Generator,
) -> tuple[list[Classifier], list[Classifier]]:
    """Butz & Wilson, GENERATE MATCH SET.

    Gibt das Match Set und Kopien der durch Covering erzeugten Classifier zurück.
    """
    if config.theta_mna > num_actions:
        raise ValueError("theta_mna darf nicht größer als die Zahl der Aktionen sein.")
    covered: list[Classifier] = []
    while True:
        match_set = [cl for cl in population if does_match(cl, situation)]
        if len({cl.action for cl in match_set}) >= config.theta_mna:
            return match_set, covered
        new = generate_covering_classifier(match_set, situation, num_actions, time, config, rng)
        covered.append(new.copy())
        insert_in_population(population, new)
        delete_from_population(population, config, rng)  # danach Match Set neu bilden
