"""Credit Assignment: Parameter-Updates im Action Set."""

import numpy as np

from lcs_demo.xcs.classifier import Classifier
from lcs_demo.xcs.config import Config
from lcs_demo.xcs.population import Population
from lcs_demo.xcs.subsumption import do_action_set_subsumption


def update_fitness(action_set: list[Classifier], config: Config) -> None:
    """Butz & Wilson, UPDATE FITNESS: F folgt der relativen Genauigkeit im Action Set."""
    accuracies = [
        1.0
        if cl.error < config.epsilon_0
        else config.alpha * (cl.error / config.epsilon_0) ** -config.nu
        for cl in action_set
    ]
    accuracy_sum = sum(k * cl.numerosity for k, cl in zip(accuracies, action_set, strict=True))
    for k, cl in zip(accuracies, action_set, strict=True):
        cl.fitness += config.beta * (k * cl.numerosity / accuracy_sum - cl.fitness)


def update_set(
    action_set: list[Classifier],
    payoff: float,
    population: Population,
    config: Config,
    rng: np.random.Generator,
) -> None:
    """Butz & Wilson, UPDATE SET: erst p, dann ε, dann Action-Set-Größe, dann F.

    Solange exp < 1/beta, wird der echte Mittelwert gebildet, danach mit Rate beta.
    """
    set_numerosity = sum(cl.numerosity for cl in action_set)
    for cl in action_set:
        cl.experience += 1
        rate = max(1.0 / cl.experience, config.beta)
        cl.prediction += rate * (payoff - cl.prediction)
        cl.error += rate * (abs(payoff - cl.prediction) - cl.error)
        cl.action_set_size += rate * (set_numerosity - cl.action_set_size)
    update_fitness(action_set, config)
    if config.do_action_set_subsumption:
        do_action_set_subsumption(action_set, population, config, rng)
