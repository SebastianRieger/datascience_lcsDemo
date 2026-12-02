import pytest
from helpers import make_classifier, rng
from test_agent import MULTI_STEP, ScriptEnvironment, script_population

from lcs_demo.env.flappy import FlappyEnv
from lcs_demo.ui import texts
from lcs_demo.ui.view_model import (
    event_lines,
    match_blocks,
    number,
    scroll_window,
    update_views,
    visible_columns,
)
from lcs_demo.xcs.agent import Learner, act, run_step
from lcs_demo.xcs.config import Config
from lcs_demo.xcs.trace import GAEvent, StepTrace

POPULATION = [
    make_classifier("1#####", 1, prediction=100 * i, fitness=0.1 * i, numerosity=i)
    for i in range(1, 7)
] + [make_classifier("1#####", 0, prediction=50, fitness=0.5)]


def trace_of(population: list) -> StepTrace:  # type: ignore[type-arg]
    return act(population, "100000", 2, Config(N=400), rng(), explore=False)


def test_number_uses_comma() -> None:
    assert number(1234.56, 1) == "1234,6"
    assert number(3.0) == "3"


def test_jump_block_comes_first_and_is_sorted_by_fitness() -> None:
    jump, stay = match_blocks(trace_of(POPULATION))
    assert (jump.action, stay.action) == (1, 0)
    assert jump.chosen and not stay.chosen
    assert [row.numerosity for row in jump.rows] == [6, 5]
    assert jump.rest is not None and jump.rest.count == 4 and stay.rest is None


def test_rest_row_keeps_prediction_array_reproducible() -> None:
    trace = trace_of(POPULATION)
    for block in match_blocks(trace):
        parts = [(row.prediction, row.fitness) for row in block.rows]
        if block.rest:
            parts.append((block.rest.prediction, block.rest.fitness))
        total = sum(p * f for p, f in parts) / sum(f for _, f in parts)
        assert total == pytest.approx(trace.prediction_array[block.action])


def test_all_rules_without_limit() -> None:
    jump, _ = match_blocks(trace_of(POPULATION), top=None)
    assert len(jump.rows) == 6 and jump.rest is None


def test_covered_rules_are_marked() -> None:
    learner = Learner()
    trace = run_step(learner, FlappyEnv(rng()), Config(N=400), rng(), explore=False)
    assert all(row.covered for block in match_blocks(trace) for row in block.rows)
    assert any(line.startswith("Neue Regeln erfunden (Covering): 2") for line in event_lines(trace))


def test_formulas_for_previous_and_final_step() -> None:
    learner, env, generator = Learner(script_population()), ScriptEnvironment(), rng()
    run_step(learner, env, MULTI_STEP, generator, explore=False)
    second = run_step(learner, env, MULTI_STEP, generator, explore=False)
    previous, current = update_views(second, MULTI_STEP.gamma)
    assert previous.title == texts.UPDATE_PREVIOUS
    assert previous.formula == "P = r + γ · max PA = 0 + 0,71 · 500,0 = 355,0"
    assert current.title == texts.UPDATE_CURRENT
    assert current.formula == "P = r = 1000,0"
    assert previous.total == 1 and previous.rows[0].after.prediction == pytest.approx(151.0)


def test_event_line_for_ga() -> None:
    trace = trace_of(POPULATION)
    with_ga = StepTrace(**{**trace.__dict__, "ga_events": [GAEvent(POPULATION[:2], 1)]})
    expected = "Neue Regeln durch Kreuzung und Mutation (GA): 2 Nachkommen, davon 1 subsumiert"
    assert expected in event_lines(with_ga)


@pytest.mark.parametrize(("offset", "expected"), [(-3, 0), (0, 0), (4, 4), (99, 20)])
def test_scroll_is_clamped(offset: int, expected: int) -> None:
    assert scroll_window(30, offset, 10) == expected


def test_scroll_with_short_list() -> None:
    assert scroll_window(5, 3, 10) == 0


def test_visible_columns_by_stage() -> None:
    assert visible_columns(1) == visible_columns(2) == ()
    assert visible_columns(3) == (0, 2, 3)
    assert visible_columns(4) == visible_columns(5) == (0, 1, 2, 3)
