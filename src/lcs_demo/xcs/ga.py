"""Genetischer Algorithmus im Action Set."""

import numpy as np

from lcs_demo.xcs.classifier import Classifier
from lcs_demo.xcs.config import Config
from lcs_demo.xcs.population import Population, delete_from_population, insert_in_population
from lcs_demo.xcs.roulette import roulette_wheel
from lcs_demo.xcs.subsumption import does_subsume
from lcs_demo.xcs.trace import GAEvent


def select_offspring(action_set: list[Classifier], rng: np.random.Generator) -> Classifier:
    """Butz & Wilson, SELECT OFFSPRING: Roulette-Rad über die Fitness."""
    return action_set[roulette_wheel([cl.fitness for cl in action_set], rng)]


def apply_crossover(first: Classifier, second: Classifier, rng: np.random.Generator) -> None:
    """Butz & Wilson, APPLY CROSSOVER: Zwei-Punkt-Crossover der Bedingungen."""
    length = len(first.condition)
    start, end = sorted(int(point) for point in rng.integers(0, length + 1, size=2))
    one, two = first.condition, second.condition
    first.condition = one[:start] + two[start:end] + one[end:]
    second.condition = two[:start] + one[start:end] + two[end:]


def apply_mutation(
    child: Classifier,
    situation: str,
    num_actions: int,
    config: Config,
    rng: np.random.Generator,
) -> None:
    """Butz & Wilson, APPLY MUTATION: Nischenmutation, das Kind passt weiter zum Zustand."""
    symbols = []
    for symbol, value in zip(child.condition, situation, strict=True):
        if rng.random() < config.mu:
            symbol = value if symbol == "#" else "#"
        symbols.append(symbol)
    child.condition = "".join(symbols)
    if rng.random() < config.mu:
        others = [action for action in range(num_actions) if action != child.action]
        child.action = int(rng.choice(others))


def insert_offspring(
    child: Classifier,
    parents: tuple[Classifier, Classifier],
    population: Population,
    config: Config,
    rng: np.random.Generator,
) -> bool:
    """Butz & Wilson, RUN GA (Einfügeteil): GA-Subsumption oder Einfügen, dann Deletion.

    Gibt zurück, ob das Kind in einem Elternteil aufging.
    """
    subsumer = None
    if config.do_GA_subsumption:
        # Ein Elternteil, den die Deletion schon entfernt hat, kann nichts mehr aufnehmen.
        subsumer = next(
            (p for p in parents if p in population and does_subsume(p, child, config)), None
        )
    if subsumer is None:
        insert_in_population(population, child)
    else:
        subsumer.numerosity += 1
    delete_from_population(population, config, rng)
    return subsumer is not None


def run_ga(
    action_set: list[Classifier],
    situation: str,
    population: Population,
    num_actions: int,
    time: int,
    config: Config,
    rng: np.random.Generator,
) -> GAEvent | None:
    """Butz & Wilson, RUN GA: nur, wenn der letzte GA im Mittel lange genug her ist."""
    if not action_set:
        return None
    set_numerosity = sum(cl.numerosity for cl in action_set)
    mean_time_stamp = sum(cl.time_stamp * cl.numerosity for cl in action_set) / set_numerosity
    if time - mean_time_stamp <= config.theta_GA:
        return None
    for cl in action_set:
        cl.time_stamp = time

    parents = (select_offspring(action_set, rng), select_offspring(action_set, rng))
    first, second = parents[0].copy(), parents[1].copy()
    for child in (first, second):
        child.numerosity = 1
        child.experience = 0
    if rng.random() < config.chi:
        apply_crossover(first, second, rng)

    # Kinder starten mit dem Mittel der Eltern, die Fitness mit Abschlag 0,1.
    prediction = (parents[0].prediction + parents[1].prediction) / 2
    error = (parents[0].error + parents[1].error) / 2
    fitness = 0.1 * (parents[0].fitness + parents[1].fitness) / 2

    offspring: list[Classifier] = []
    subsumed = 0
    for child in (first, second):
        child.prediction, child.error, child.fitness = prediction, error, fitness
        apply_mutation(child, situation, num_actions, config, rng)
        offspring.append(child.copy())
        subsumed += insert_offspring(child, parents, population, config, rng)
    return GAEvent(offspring, subsumed)
