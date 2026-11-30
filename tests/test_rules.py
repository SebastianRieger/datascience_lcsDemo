from helpers import make_classifier

from lcs_demo.env.flappy_config import FlappyConfig
from lcs_demo.rules import compact_rules, rule_to_text, visited_states
from lcs_demo.xcs.agent import exploit_action


def test_rule_to_text() -> None:
    assert rule_to_text(make_classifier("#1####", 1)) == "unter der Mitte → springen"
    assert rule_to_text(make_classifier("111111", 0)) == (
        "unter der Lücke · fällt schnell · Rohr nah → nicht springen"
    )


def test_compact_rules_keep_every_decision() -> None:
    # Zustand 100000: "jump" gewinnt nur, solange "stay" das schwache p behält.
    jump = make_classifier("1#####", 1, prediction=50, numerosity=1)
    stay = make_classifier("1#####", 0, prediction=10, numerosity=9)
    other = make_classifier("0#####", 0, prediction=5, numerosity=5)
    population = [jump, stay, other]
    visits = {"100000": 1, "000000": 1}
    rules = compact_rules(population, visits)
    for state in visits:
        assert exploit_action(rules, state, 2) == exploit_action(population, state, 2)


def test_redundant_and_unused_rules_are_removed() -> None:
    needed = make_classifier("######", 1, prediction=10, numerosity=9, experience=90)
    redundant = make_classifier("0#####", 1, prediction=10, numerosity=1)
    impossible = make_classifier("0#1###", 0, prediction=99, numerosity=50)
    assert compact_rules([redundant, needed, impossible], {"000000": 1}) == [needed]


def test_low_numerosity_and_experience_are_removed_first() -> None:
    old = make_classifier("######", 1, numerosity=5, experience=80)
    young = make_classifier("0#####", 1, numerosity=5, experience=30)
    small = make_classifier("#0####", 1, numerosity=1, experience=90)
    assert compact_rules([old, young, small], {"000000": 1}) == [old]


def test_result_is_sorted_by_numerosity_then_experience() -> None:
    first = make_classifier("0#####", 1, numerosity=2, experience=10)
    second = make_classifier("1#####", 0, numerosity=7, experience=10)
    rules = compact_rules([first, second], {"000000": 1, "100000": 1})
    assert rules == [second, first]


def test_visited_states_counts_decisions() -> None:
    visits = visited_states([], FlappyConfig(), range(2))
    assert sum(visits.values()) > 0 and all(len(state) == 6 for state in visits)
