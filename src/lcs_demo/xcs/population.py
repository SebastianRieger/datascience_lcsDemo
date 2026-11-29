"""Die Population [P]: Einfügen und Löschen von Classifiern."""

import numpy as np

from lcs_demo.xcs.classifier import Classifier
from lcs_demo.xcs.config import Config
from lcs_demo.xcs.roulette import roulette_wheel

Population = list[Classifier]


def insert_in_population(population: Population, classifier: Classifier) -> None:
    """Butz & Wilson, INSERT IN POPULATION: gleiche Regel erhöht nur die Numerosity."""
    for existing in population:
        if (existing.condition, existing.action) == (classifier.condition, classifier.action):
            existing.numerosity += 1
            return
    population.append(classifier)


def deletion_vote(classifier: Classifier, average_fitness: float, config: Config) -> float:
    """Butz & Wilson, DELETION VOTE: große Nischen und erwiesen schlechte Regeln bevorzugt."""
    vote = classifier.action_set_size * classifier.numerosity
    fitness_per_copy = classifier.fitness / classifier.numerosity
    if (
        classifier.experience > config.theta_del
        and fitness_per_copy < config.delta * average_fitness
    ):
        vote *= average_fitness / fitness_per_copy
    return vote


def delete_from_population(
    population: Population, config: Config, rng: np.random.Generator
) -> None:
    """Butz & Wilson, DELETE FROM POPULATION: eine Mikro-Regel entfernen, falls [P] zu groß."""
    total_numerosity = sum(cl.numerosity for cl in population)
    if total_numerosity <= config.N:
        return
    average_fitness = sum(cl.fitness for cl in population) / total_numerosity
    votes = [deletion_vote(cl, average_fitness, config) for cl in population]
    victim = population[roulette_wheel(votes, rng)]
    if victim.numerosity > 1:
        victim.numerosity -= 1
    else:
        population.remove(victim)
