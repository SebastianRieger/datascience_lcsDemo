"""Verständlichkeit im Vortrag: Teilschritte, Lernkurve, Beispiel, Reihenfolge."""

import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest
from helpers import make_classifier

from lcs_demo.ui import texts
from lcs_demo.ui.canvas import Canvas
from lcs_demo.ui.controller import Command, Demo, Mode, Screen
from lcs_demo.ui.screens import draw
from lcs_demo.ui.view_model import event_lines, story_lines, update_views
from lcs_demo.xcs.trace import GAEvent, SetUpdate, StepTrace

ASSETS = Path(__file__).parent.parent / "assets"
pygame.font.init()


def make_demo(tmp_path: Path) -> Demo:
    return Demo(ASSETS / "pretrained.json", ASSETS / "training_curve.csv", tmp_path)


def shown(demo: Demo) -> str:
    canvas = Canvas(pygame.Surface((1280, 720)))
    draw(canvas, demo)
    return "\n".join(text for text, _ in canvas.texts)


def test_space_reveals_one_stage_at_a_time(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    demo.handle(Command.PREPARED)
    start = demo.session.learner.time
    demo.handle(Command.SPACE)
    assert (demo.stage, demo.session.learner.time) == (1, start + 1)
    assert texts.MATCH_SET_PLAIN not in shown(demo)
    demo.handle(Command.SPACE)
    assert texts.MATCH_SET_PLAIN in shown(demo)
    assert texts.PREDICTION_ARRAY_PLAIN not in shown(demo).splitlines()
    demo.handle(Command.SPACE)
    assert texts.PREDICTION_ARRAY_PLAIN in shown(demo).splitlines()
    demo.handle(Command.SPACE)
    assert demo.stage == 4 and demo.session.learner.time == start + 1


def test_ga_gets_its_own_stage_only_when_it_ran(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    demo.handle(Command.PREPARED)
    for _ in range(4):  # erste Entscheidung: noch kein Update, also kein GA
        demo.handle(Command.SPACE)
    assert demo.last_stage == 4
    for _ in range(4):
        demo.handle(Command.SPACE)
    assert demo.last_stage == 5 and "(GA)" not in shown(demo)
    demo.handle(Command.SPACE)
    assert demo.stage == 5 and "(GA)" in shown(demo)


@pytest.mark.parametrize(
    ("command", "visible"),
    [(Command.MODE_RANDOM, False), (Command.MODE_STEP, False), (Command.MODE_TRAINED, True)],
)
def test_curve_only_for_the_trained_agent(command: Command, visible: bool, tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    demo.handle(command)
    assert (texts.CURVE_STORED in shown(demo)) is visible


def test_save_message_stays_visible_without_curve(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    demo.handle(Command.SAVE)
    assert "Gespeichert: population_001.json" in shown(demo)


def test_example_shows_both_sides_and_adds_up(tmp_path: Path) -> None:
    view = make_demo(tmp_path).rules_view()
    jump, stay = view.example_blocks
    assert "11####" in [row.condition for row in jump.rows]
    assert "111###" in [row.condition for row in stay.rows]
    for block in view.example_blocks:
        parts = [(row.prediction, row.fitness) for row in block.rows]
        if block.rest:
            parts.append((block.rest.prediction, block.rest.fitness))
        total = sum(p * f for p, f in parts) / sum(f for _, f in parts)
        assert total == pytest.approx(view.example_predictions[block.action])


def test_presentation_explains_the_bits_second(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    demo.handle(Command.PRESENTATION)
    demo.handle(Command.NEXT)
    assert (demo.presentation_step, demo.screen) == (2, Screen.BITS)
    assert demo.session.env.observe() == "110101"
    demo.handle(Command.NEXT)
    assert (demo.mode, demo.prepared) == (Mode.STEP, True)
    for _ in range(9):
        demo.handle(Command.NEXT)
    assert (demo.presentation_step, demo.screen) == (7, Screen.SUMMARY)


def test_update_lists_the_fittest_rules_first() -> None:
    weak = make_classifier("######", 1, prediction=0, fitness=0.01)
    strong = make_classifier("1#####", 1, prediction=0, fitness=0.5)
    changed = [(weak, make_classifier("######", 1, prediction=90, fitness=0.01)),
               (strong, make_classifier("1#####", 1, prediction=1, fitness=0.5))]
    trace = StepTrace("100000", [], [], [0.0, 0.0], 1, False, 0.0, True,
                      [SetUpdate("current", 0.0, changed, 0.0, [])], [])
    assert [row.condition for row in update_views(trace, 0.71)[0].rows] == ["1#####", "######"]


def test_demo_explores_with_the_measured_rate(tmp_path: Path) -> None:
    assert make_demo(tmp_path).session.config.p_explr == 0.1


def test_terms_are_plain_with_paper_name_behind(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    for command in (Command.MODE_STEP, Command.SPACE, Command.SPACE, Command.SPACE):
        demo.handle(command)
    lines = shown(demo).splitlines()
    assert any(line.startswith(texts.MATCH_SET_PLAIN) for line in lines)
    for expected in (texts.PREDICTION_ARRAY_PLAIN, f"({texts.MATCH_SET})"):
        assert expected in lines, expected
    for name in ("Erwartung", "Vertrauen", "Kopien"):
        assert name in lines, name
    assert not hasattr(texts, "LEGEND_VALUES")


def test_next_stage_closes_the_expanded_list(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    for command in (Command.MODE_STEP, Command.SPACE, Command.SPACE, Command.EXPAND, Command.SPACE):
        demo.handle(command)
    assert not demo.expanded and demo.stage == 3


def test_key_k_shows_the_main_parameters(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    demo.handle(Command.PARAMETERS)
    assert demo.screen is Screen.PARAMETERS
    lines = shown(demo).splitlines()
    for name in ("N", "beta", "gamma", "epsilon_0", "p_explr", "p_hash", "mu", "chi", "theta_GA"):
        assert name in lines, name
    for value in ("400", "0,05", "0,71", "10", "0,1", "0,33", "0,04", "0,8", "25"):
        assert value in lines, value
    assert "Der gespeicherte Agent wurde mit p_explr = 0,5 trainiert." in lines
    demo.handle(Command.PARAMETERS)
    assert demo.screen is Screen.MAIN  # type: ignore[comparison-overlap]


def test_event_lines_use_plain_words(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    demo.handle(Command.PREPARED)
    for _ in range(2):
        demo.handle(Command.SPACE)
    assert demo.trace is not None
    covering = event_lines(demo.trace)[0]
    assert covering.startswith("Neue Regel") and "(Covering)" in covering
    for _ in range(7):
        demo.handle(Command.SPACE)
    assert demo.trace is not None
    ga = [line for line in event_lines(demo.trace) if "(GA)" in line]
    assert ga and ga[0].startswith("Neue Regeln durch Kreuzung und Mutation (GA)")


def test_update_uses_column_names_not_symbols(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    demo.handle(Command.PREPARED)
    for _ in range(9):
        demo.handle(Command.SPACE)
    changes = [line for line in shown(demo).splitlines() if "→" in line and "Erwartung" in line]
    assert changes, "keine Änderungszeile mit Klartext"
    for line in changes:
        assert "Fehler" in line and "Vertrauen" in line
        assert not any(f" {symbol} " in f" {line} " for symbol in ("p", "ε", "F"))
    assert texts.UPDATE_PREVIOUS in shown(demo)


def to_stage(demo: Demo, stage: int, *, prepared: bool = True) -> None:
    demo.handle(Command.PREPARED if prepared else Command.MODE_STEP)
    for _ in range(stage):
        demo.handle(Command.SPACE)


def test_columns_grow_with_the_stages(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    to_stage(demo, 2)
    assert not set(texts.COLUMN_NAMES) & set(shown(demo).splitlines())
    demo.handle(Command.SPACE)
    lines = shown(demo).splitlines()
    assert {"Erwartung", "Vertrauen", "Kopien"} <= set(lines) and "Fehler" not in lines
    demo.handle(Command.SPACE)
    assert set(texts.COLUMN_NAMES) <= set(shown(demo).splitlines())


def test_each_stage_tells_its_story(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    to_stage(demo, 1)
    assert texts.STAGE_STORY[1][0] in shown(demo)
    demo.handle(Command.SPACE)
    assert texts.STAGE_STORY[2][0] in shown(demo)
    demo.handle(Command.SPACE)
    assert texts.STORY_ESTIMATE in shown(demo) and texts.STORY_GREEDY in shown(demo)
    for _ in range(6):  # zweite Entscheidung bis zum Update
        demo.handle(Command.SPACE)
    assert demo.stage == 5 and texts.STORY_GA in shown(demo)


def test_first_decision_does_not_claim_an_update(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    to_stage(demo, 4)
    text = shown(demo)
    assert texts.STORY_NO_UPDATE[0] in text and texts.STORY_COMPARE not in text


def test_update_story_names_whose_rules_change(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    to_stage(demo, 8)
    assert demo.stage == 4
    assert texts.STORY_ADAPT.format(which=texts.WHICH_PREVIOUS) in shown(demo)


def _trace(*, explored: bool = False, subsumed: bool = False, ga: bool = False) -> StepTrace:
    update = SetUpdate("previous", 0.0, [], 0.0, ["######"] if subsumed else [])
    events = [GAEvent([], 0)] if ga else []
    return StepTrace("100000", [], [], [0.0, 0.0], 1, explored, 0.0, False, [update], events)


def test_stage_five_only_tells_what_happened() -> None:
    assert story_lines(_trace(subsumed=True), 5) == (texts.STORY_SUBSUMPTION,)
    assert story_lines(_trace(ga=True), 5) == (texts.STORY_GA,)
    assert story_lines(_trace(ga=True, subsumed=True), 5) == (
        texts.STORY_GA,
        texts.STORY_SUBSUMPTION,
    )


def test_random_choice_is_not_called_the_best() -> None:
    assert story_lines(_trace(explored=True), 3) == (texts.STORY_ESTIMATE, texts.STORY_EXPLORED)
    assert story_lines(_trace(), 3) == (texts.STORY_ESTIMATE, texts.STORY_GREEDY)


def test_no_ga_story_without_ga(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    to_stage(demo, 4)
    assert demo.last_stage == 4
    assert texts.STORY_GA not in shown(demo)


def test_story_survives_reset(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    to_stage(demo, 3, prepared=False)
    demo.handle(Command.RESET)
    assert texts.STORY_ESTIMATE not in shown(demo)


def test_stage_two_has_no_orphan_headers_when_expanded(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    to_stage(demo, 2)
    demo.handle(Command.EXPAND)
    assert not set(texts.COLUMN_NAMES) & set(shown(demo).splitlines())


def test_new_rules_keep_their_marker_without_numbers(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    to_stage(demo, 2)
    assert f"·  {texts.NEW}" in shown(demo)


def test_no_story_and_all_columns_outside_the_step_mode(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    demo.handle(Command.MODE_TRAINED)
    for _ in range(100):
        demo.tick()
    text = shown(demo)
    assert set(texts.COLUMN_NAMES) <= set(text.splitlines())
    assert texts.STORY_ESTIMATE not in text and texts.STORY_COMPARE not in text


def test_why_step_explains_instability(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    demo.handle(Command.PRESENTATION)
    for _ in range(4):
        demo.handle(Command.NEXT)
    assert demo.screen is Screen.WHY
    text = shown(demo)
    assert texts.WHY_TITLE in text.splitlines()
    kinds = {texts.WHY_MEASURED, texts.WHY_INTERPRETED, texts.WHY_MIXED}
    for heading, lines, kind in texts.WHY_POINTS:
        assert kind in kinds and kind in text.splitlines()
        for line in (heading, *lines):
            assert line in text, line
    for line in texts.WHY_CLOSING:
        assert line in text
    for fact in ("13 von 24", "289,8", "289,7", "73 %", "20 %", "5 von 5", "2 von 5"):
        assert fact in text, fact
    assert "kann das nicht" not in text
    # Im gezeigten Agenten gibt es genaue Regeln (Fehler < 10), anderes darf nicht dastehen.
    assert "keine Regel gilt als genau" not in text and "50 bis 77" not in text


def test_back_from_why_restores_the_trained_agent(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    demo.handle(Command.PRESENTATION)
    for _ in range(4):
        demo.handle(Command.NEXT)
    demo.handle(Command.BACK)
    assert (demo.presentation_step, demo.screen, demo.mode) == (4, Screen.MAIN, Mode.TRAINED)
    assert texts.CURVE_STORED in shown(demo)
    for _ in range(2):
        demo.handle(Command.NEXT)
    demo.handle(Command.NEXT)
    demo.handle(Command.BACK)
    assert demo.screen is Screen.RULES


def test_fitness_is_called_trust_everywhere() -> None:
    assert "Vertrauen (Fitness)" in texts.RULES_ALL_TOGETHER
    assert any("Vertrauen (Fitness)" in item for item in texts.LCS_STRENGTHS)
