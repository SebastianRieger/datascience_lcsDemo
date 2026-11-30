"""Kompaktierte Regelansicht: die Regeln, die die Entscheidungen tragen, als Text."""

from collections import Counter
from collections.abc import Iterable

from lcs_demo.env.encoding import describe_condition
from lcs_demo.env.flappy_config import FlappyConfig
from lcs_demo.training import play_greedy
from lcs_demo.xcs.agent import exploit_action
from lcs_demo.xcs.classifier import Classifier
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


def compact_rules(population: Population, visits: dict[str, int]) -> list[Classifier]:
    """Kompaktierung: so viele Regeln streichen, wie ohne geänderte Entscheidung möglich ist.

    Geprüft werden die Regeln mit der kleinsten Numerosity und Erfahrung zuerst. Eine Regel
    fällt weg, wenn sich danach in keinem besuchten Zustand die gewählte Aktion ändert.
    Das Ergebnis ist nach Numerosity und Erfahrung absteigend sortiert.
    """

    def decisions(rules: Population) -> list[int | None]:
        return [exploit_action(rules, state, 2) for state in visits]

    wanted = decisions(population)
    kept = list(population)
    for candidate in sorted(population, key=lambda cl: (cl.numerosity, cl.experience)):
        rest = [cl for cl in kept if cl is not candidate]
        if decisions(rest) == wanted:
            kept = rest
    return sorted(kept, key=lambda cl: (cl.numerosity, cl.experience), reverse=True)


def rule_to_text(classifier: Classifier) -> str:
    return f"{describe_condition(classifier.condition)} → {ACTION_TEXT[classifier.action]}"
