import pytest
from helpers import make_classifier, rng

from lcs_demo.xcs.config import Config
from lcs_demo.xcs.population import (
    delete_from_population,
    deletion_vote,
    insert_in_population,
)


def test_deletion_votes() -> None:
    cfg = Config(N=400)
    young = make_classifier(fitness=0.5, experience=0, action_set_size=2)
    bad = make_classifier(fitness=0.001, experience=30, action_set_size=2)
    average = 0.501 / 2
    assert deletion_vote(young, average, cfg) == pytest.approx(2.0)
    assert deletion_vote(bad, average, cfg) == pytest.approx(501.0)


def test_no_deletion_below_limit() -> None:
    population = [make_classifier(numerosity=2)]
    delete_from_population(population, Config(N=2), rng())
    assert population[0].numerosity == 2


def test_deletion_lowers_numerosity() -> None:
    population = [make_classifier(numerosity=3)]
    delete_from_population(population, Config(N=2), rng())
    assert [cl.numerosity for cl in population] == [2]


def test_deletion_removes_last_copy() -> None:
    population = [make_classifier("0"), make_classifier("1"), make_classifier("#")]
    delete_from_population(population, Config(N=2), rng())
    assert len(population) == 2


def test_insert_identical_raises_numerosity() -> None:
    population = [make_classifier("1#", 0)]
    insert_in_population(population, make_classifier("1#", 0))
    assert [cl.numerosity for cl in population] == [2]


def test_insert_other_action_appends() -> None:
    population = [make_classifier("1#", 0)]
    insert_in_population(population, make_classifier("1#", 1))
    assert len(population) == 2
