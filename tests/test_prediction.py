import pytest
from helpers import make_classifier, rng

from lcs_demo.xcs.config import Config
from lcs_demo.xcs.prediction import (
    generate_action_set,
    generate_prediction_array,
    select_action,
)


def test_prediction_is_fitness_weighted() -> None:
    match_set = [
        make_classifier(action=1, prediction=1000, fitness=0.9),
        make_classifier(action=1, prediction=0, fitness=0.1),
    ]
    assert generate_prediction_array(match_set, 2) == [None, pytest.approx(900.0)]


def test_greedy_ignores_missing_action() -> None:
    assert select_action([None, 5.0], False, Config(N=400), rng()) == (1, False)


def test_greedy_tie_takes_lowest_action() -> None:
    assert select_action([7.0, 7.0], False, Config(N=400), rng()) == (0, False)


def test_explore_probability_one_is_random() -> None:
    generator = rng()
    draws = [select_action([10.0, 0.0], True, Config(N=400, p_explr=1.0), generator)
             for _ in range(100)]
    assert {action for action, _ in draws} == {0, 1}
    assert all(explored for _, explored in draws)


def test_action_set_filters_by_action() -> None:
    match_set = [make_classifier(action=0), make_classifier(action=1), make_classifier(action=0)]
    assert generate_action_set(match_set, 0) == [match_set[0], match_set[2]]
