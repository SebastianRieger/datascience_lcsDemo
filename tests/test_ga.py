import pytest
from helpers import make_classifier, rng

from lcs_demo.xcs.config import Config
from lcs_demo.xcs.ga import (
    apply_crossover,
    apply_mutation,
    insert_offspring,
    run_ga,
    select_offspring,
)


def test_full_mutation_flips_towards_situation() -> None:
    child = make_classifier("1#0", action=0)
    apply_mutation(child, "110", 2, Config(N=400, mu=1.0), rng())
    assert (child.condition, child.action) == ("#1#", 1)


def test_crossover_swaps_one_segment() -> None:
    generator = rng()
    for _ in range(50):
        first, second = make_classifier("000000"), make_classifier("111111")
        apply_crossover(first, second, generator)
        assert all(a != b for a, b in zip(first.condition, second.condition, strict=True))
        # Die getauschten Stellen bilden höchstens einen zusammenhängenden Abschnitt.
        assert len([part for part in first.condition.split("0") if part]) <= 1


def test_selection_prefers_fitness() -> None:
    action_set = [make_classifier(fitness=0.9), make_classifier(fitness=0.1)]
    generator = rng()
    picks = sum(select_offspring(action_set, generator) is action_set[0] for _ in range(1000))
    assert 850 <= picks <= 950


def test_ga_waits_for_theta_ga() -> None:
    parent = make_classifier(time_stamp=0)
    assert run_ga([parent], "010", [parent], 2, 25, Config(N=400), rng()) is None
    assert parent.time_stamp == 0


def test_ga_runs_after_theta_ga() -> None:
    parent = make_classifier(time_stamp=0)
    assert run_ga([parent], "010", [parent], 2, 26, Config(N=400), rng()) is not None
    assert parent.time_stamp == 26


def test_ga_on_empty_action_set_does_nothing() -> None:
    assert run_ga([], "010", [], 2, 100, Config(N=400), rng()) is None


def test_offspring_values() -> None:
    parent = make_classifier(prediction=100, error=2, fitness=0.5, experience=7)
    cfg = Config(N=400, chi=0.0, mu=0.0)
    event = run_ga([parent], "010", [parent], 2, 26, cfg, rng())
    assert event is not None and len(event.offspring) == 2
    child = event.offspring[0]
    assert (child.prediction, child.error) == (100.0, 2.0)
    assert child.fitness == pytest.approx(0.05)
    assert (child.experience, child.numerosity) == (0, 1)


def test_ga_subsumption_raises_parent_numerosity() -> None:
    general = make_classifier("##", experience=21, error=1.0)
    other = make_classifier("11")
    population = [general, other]
    subsumed = insert_offspring(
        make_classifier("01"), (general, other), population, Config(N=400), rng()
    )
    assert subsumed
    assert general.numerosity == 2 and population == [general, other]


def test_offspring_is_inserted_without_subsumption() -> None:
    parent = make_classifier("##")
    population = [parent]
    subsumed = insert_offspring(
        make_classifier("01"), (parent, parent), population, Config(N=400), rng()
    )
    assert not subsumed and len(population) == 2


def test_ga_respects_population_limit() -> None:
    parent = make_classifier(numerosity=4)
    population = [parent]
    run_ga([parent], "010", population, 2, 26, Config(N=4, mu=1.0), rng())
    assert sum(cl.numerosity for cl in population) <= 4


def test_deleted_parent_cannot_subsume() -> None:
    deleted = make_classifier("##", experience=21, error=1.0)  # nicht mehr in [P]
    population = [make_classifier("11")]
    subsumed = insert_offspring(
        make_classifier("01"), (deleted, deleted), population, Config(N=400), rng()
    )
    assert not subsumed
    assert [cl.condition for cl in population] == ["11", "01"]
