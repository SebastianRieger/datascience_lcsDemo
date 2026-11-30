from helpers import make_classifier

from lcs_demo.env.flappy_config import FlappyConfig
from lcs_demo.rules import agreement, compact_rules, rule_to_text, visited_states
from lcs_demo.xcs.config import Config

CONFIG = Config(N=400)


def rule(condition: str, action: int = 1, **values: float) -> object:
    values.setdefault("experience", 50)
    values.setdefault("prediction", 100.0)
    return make_classifier(condition, action, **values)  # type: ignore[arg-type]


def test_rule_to_text() -> None:
    assert rule_to_text(make_classifier("#1####", 1)) == "unter der Mitte → springen"
    assert rule_to_text(make_classifier("111111", 0)) == (
        "unter der Lücke · fällt schnell · Rohr nah → nicht springen"
    )


def test_impossible_rule_is_excluded() -> None:
    possible, impossible = make_classifier("######", 1, experience=50), make_classifier(
        "0#1###", 1, experience=50
    )
    assert compact_rules([impossible, possible], {"000000": 1}, CONFIG) == [possible]


def test_inexperienced_rule_is_excluded() -> None:
    young = make_classifier("######", 1, experience=20)
    assert compact_rules([young], {"000000": 1}, CONFIG) == []


def test_rule_outside_winning_action_set_is_excluded() -> None:
    winner = make_classifier("######", 1, experience=50, prediction=100)
    loser = make_classifier("######", 0, experience=50, prediction=1)
    assert compact_rules([loser, winner], {"000000": 1}, CONFIG) == [winner]


def test_sorted_by_numerosity_then_experience() -> None:
    small = make_classifier("######", 1, experience=90, numerosity=1)
    old = make_classifier("0#####", 1, experience=80, numerosity=5)
    young = make_classifier("#0####", 1, experience=30, numerosity=5)
    result = compact_rules([small, young, old], {"000000": 1}, CONFIG)
    assert result == [old, young, small]
    assert compact_rules([small, young, old], {"000000": 1}, CONFIG, top=1) == [old]


def test_agreement_full_population_is_one() -> None:
    population = [make_classifier("######", 1, prediction=10)]
    assert agreement(population, population, {"000000": 3, "111111": 1}) == 1.0


def test_agreement_is_weighted_by_visits() -> None:
    jump = make_classifier("0#####", 1, prediction=10)
    stay = make_classifier("1#####", 0, prediction=10)
    other = make_classifier("1#####", 1, prediction=50)
    population = [jump, stay, other]
    # Ohne "other" weicht die Auswahl nur im Zustand 100000 ab.
    assert agreement([jump, stay], population, {"000000": 3, "100000": 1}) == 0.75


def test_visited_states_counts_decisions() -> None:
    visits = visited_states([], FlappyConfig(), range(2))
    assert sum(visits.values()) > 0 and all(len(state) == 6 for state in visits)
