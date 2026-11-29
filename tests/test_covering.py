import pytest
from helpers import make_classifier, rng

from lcs_demo.xcs.config import Config
from lcs_demo.xcs.covering import generate_covering_classifier, generate_match_set


def test_covering_without_hash_copies_situation() -> None:
    cl = generate_covering_classifier([], "101", 2, 7, Config(N=400, p_hash=0.0), rng())
    assert cl.condition == "101"
    assert (cl.experience, cl.time_stamp, cl.numerosity, cl.action_set_size) == (0, 7, 1, 1)
    assert (cl.prediction, cl.error, cl.fitness) == (1e-5, 1e-5, 1e-5)


def test_covering_only_hash() -> None:
    cl = generate_covering_classifier([], "101", 2, 0, Config(N=400, p_hash=1.0), rng())
    assert cl.condition == "###"


def test_covering_picks_missing_action() -> None:
    cl = generate_covering_classifier([make_classifier(action=0)], "101", 2, 0, Config(N=4), rng())
    assert cl.action == 1


def test_match_set_covers_all_actions() -> None:
    population = []  # type: ignore[var-annotated]
    match_set, covered = generate_match_set(population, "01", 2, 0, Config(N=400), rng())
    assert sorted(cl.action for cl in match_set) == [0, 1]
    assert len(covered) == 2 and len(population) == 2


def test_match_set_without_covering() -> None:
    population = [make_classifier("0#", 0), make_classifier("##", 1), make_classifier("1#", 0)]
    match_set, covered = generate_match_set(population, "01", 2, 0, Config(N=400), rng())
    assert match_set == population[:2]
    assert covered == []


def test_covering_with_full_population_stays_within_limit() -> None:
    population = [make_classifier("1#", 0), make_classifier("1#", 1)]
    match_set, _ = generate_match_set(population, "01", 2, 0, Config(N=2), rng())
    assert sorted(cl.action for cl in match_set) == [0, 1]
    assert sum(cl.numerosity for cl in population) <= 2


def test_theta_mna_above_actions_raises() -> None:
    with pytest.raises(ValueError):
        generate_match_set([], "01", 2, 0, Config(N=400, theta_mna=3), rng())
