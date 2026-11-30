"""Kompaktierte Regelansicht: die Regeln, die die Entscheidungen tragen, als Text."""

from collections import Counter
from collections.abc import Iterable

from lcs_demo.env.encoding import describe_condition
from lcs_demo.env.flappy_config import FlappyConfig
from lcs_demo.training import play_greedy
from lcs_demo.xcs.agent import exploit_action
from lcs_demo.xcs.classifier import Classifier
from lcs_demo.xcs.config import Config
from lcs_demo.xcs.matching import does_match
from lcs_demo.xcs.population import Population

ACTION_TEXT = ("nicht springen", "springen")


def visited_states(
    population: Population, flappy: FlappyConfig, seeds: Iterable[int]
) -> dict[str, int]:
    """Wie oft der Agent ohne Lernen in jedem Zustand entscheidet."""
    visits: Counter[str] = Counter()
    for seed in seeds:
        visits.update(play_greedy(population, flappy, seed)[1])
    return dict(visits)


def contributions(population: Population, visits: dict[str, int]) -> dict[Classifier, float]:
    """Beitrag jeder Regel zu den Entscheidungen.

    Anteil an der Fitnesssumme des gewählten Action Sets (ihr Gewicht im Prediction Array),
    gewichtet mit der Häufigkeit des Zustands.
    """
    total = sum(visits.values())
    shares: dict[Classifier, float] = {}  # Classifier vergleichen nach Identität
    for state, count in visits.items():
        action = exploit_action(population, state, 2)
        action_set = [cl for cl in population if cl.action == action and does_match(cl, state)]
        fitness_sum = sum(cl.fitness for cl in action_set)
        for cl in action_set:
            shares[cl] = shares.get(cl, 0.0) + count / total * cl.fitness / fitness_sum
    return shares


def compact_rules(
    population: Population, visits: dict[str, int], config: Config, top: int = 8
) -> list[Classifier]:
    """Die erfahrenen Regeln mit dem größten Beitrag zu den Entscheidungen.

    Bei gleichem Beitrag entscheiden Numerosity, dann Erfahrung.
    """
    shares = contributions(population, visits)
    eligible = [
        cl
        for cl in shares
        if cl.experience > config.theta_sub and describe_condition(cl.condition) is not None
    ]
    eligible.sort(key=lambda cl: (shares[cl], cl.numerosity, cl.experience), reverse=True)
    return eligible[:top]


def agreement(rules: list[Classifier], population: Population, visits: dict[str, int]) -> float:
    """Anteil der Entscheidungen, bei denen die Auswahl wie die ganze Population handelt."""
    total = sum(visits.values())
    same = sum(
        count
        for state, count in visits.items()
        if exploit_action(rules, state, 2) == exploit_action(population, state, 2)
    )
    return same / total if total else 0.0


def rule_to_text(classifier: Classifier) -> str:
    return f"{describe_condition(classifier.condition)} → {ACTION_TEXT[classifier.action]}"
