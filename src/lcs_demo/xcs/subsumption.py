"""Subsumption: genaue, allgemeinere Regeln nehmen speziellere auf."""

import numpy as np

from lcs_demo.xcs.classifier import Classifier
from lcs_demo.xcs.config import Config
from lcs_demo.xcs.matching import is_more_general
from lcs_demo.xcs.population import Population


def could_subsume(classifier: Classifier, config: Config) -> bool:
    """Butz & Wilson, COULD SUBSUME: erfahren genug und genau."""
    return classifier.experience > config.theta_sub and classifier.error < config.epsilon_0


def does_subsume(subsumer: Classifier, candidate: Classifier, config: Config) -> bool:
    """Butz & Wilson, DOES SUBSUME: gleiche Aktion, darf subsumieren, allgemeiner."""
    return (
        subsumer.action == candidate.action
        and could_subsume(subsumer, config)
        and is_more_general(subsumer, candidate)
    )


def do_action_set_subsumption(
    action_set: list[Classifier],
    population: Population,
    config: Config,
    rng: np.random.Generator,
) -> None:
    """Butz & Wilson, DO ACTION SET SUBSUMPTION. Verändert beide Listen."""
    subsumer: Classifier | None = None
    for cl in action_set:
        if not could_subsume(cl, config):
            continue
        if subsumer is None:
            subsumer = cl
            continue
        difference = cl.condition.count("#") - subsumer.condition.count("#")
        if difference > 0 or (difference == 0 and rng.random() < 0.5):
            subsumer = cl
    if subsumer is None:
        return
    for cl in list(action_set):
        if is_more_general(subsumer, cl):
            subsumer.numerosity += cl.numerosity
            action_set.remove(cl)
            population.remove(cl)
