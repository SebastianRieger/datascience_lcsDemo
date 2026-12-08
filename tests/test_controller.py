from dataclasses import asdict
from pathlib import Path

import pytest

from lcs_demo.ui.controller import Command, Demo, Mode, Screen
from lcs_demo.ui.scenarios import DEMO_SEED
from lcs_demo.xcs.persistence import load_population

ASSETS = Path(__file__).parent.parent / "assets"


def demo(tmp_path: Path) -> Demo:
    return Demo(ASSETS / "pretrained.json", ASSETS / "training_curve.csv", tmp_path)


def population(d: Demo) -> list[dict]:  # type: ignore[type-arg]
    return [asdict(cl) for cl in d.session.learner.population]


def run(d: Demo, ticks: int) -> None:
    for _ in range(ticks):
        d.tick()


def test_modes_switch(tmp_path: Path) -> None:
    d = demo(tmp_path)
    assert d.mode is Mode.RANDOM and d.screen is Screen.MAIN
    d.handle(Command.MODE_STEP)
    assert d.mode is Mode.STEP and d.seed == DEMO_SEED  # type: ignore[comparison-overlap]
    d.handle(Command.MODE_TRAINED)
    assert d.mode is Mode.TRAINED


def test_space_makes_exactly_one_learning_step(tmp_path: Path) -> None:
    d = demo(tmp_path)
    d.handle(Command.MODE_STEP)
    time, state = d.session.learner.time, d.session.env.observe()
    d.handle(Command.SPACE)
    assert d.session.learner.time == time + 1
    assert d.trace is not None and d.trace.situation == state
    run(d, 5)  # im Schrittmodus läuft nichts von allein
    assert d.session.learner.time == time + 1


def test_snapshot_belongs_to_the_shown_state(tmp_path: Path) -> None:
    d = demo(tmp_path)
    d.handle(Command.MODE_STEP)
    for _ in range(20):
        d.handle(Command.SPACE)
        assert d.trace is not None
        assert (d.snapshot.bird_velocity > 0) == (d.trace.situation[3] == "1")


def test_random_agent_moves_and_crashes(tmp_path: Path) -> None:
    d = demo(tmp_path)
    start = d.snapshot.bird_y
    run(d, 3)
    assert d.snapshot.bird_y != start
    run(d, 600)
    assert d.crashes >= 2 and d.last_reward is not None


def test_trained_mode_does_not_learn_and_passes_pipes(tmp_path: Path) -> None:
    d = demo(tmp_path)
    d.handle(Command.MODE_TRAINED)
    before = population(d)
    run(d, 1200)
    assert population(d) == before and d.session.learner.time == 90_000
    assert d.pipes >= 10 and d.crashes == 0


def test_space_pauses_outside_step_mode(tmp_path: Path) -> None:
    d = demo(tmp_path)
    d.handle(Command.SPACE)
    start = d.snapshot.bird_y
    run(d, 10)
    assert d.paused and d.snapshot.bird_y == start


def test_presentation_steps_start_identically(tmp_path: Path) -> None:
    d = demo(tmp_path)
    d.handle(Command.PRESENTATION)
    assert (d.presentation_step, d.mode) == (1, Mode.RANDOM)
    d.handle(Command.NEXT)
    d.handle(Command.NEXT)
    assert (d.presentation_step, d.mode, d.prepared) == (3, Mode.TRAINED, False)
    first = (d.snapshot, population(d))
    run(d, 20)
    d.handle(Command.NEXT)
    d.handle(Command.BACK)
    assert (d.snapshot, population(d)) == first and d.trace is None


def test_presentation_has_no_step_mode(tmp_path: Path) -> None:
    d = demo(tmp_path)
    d.handle(Command.PREPARED)
    d.handle(Command.PRESENTATION)
    for _ in range(10):
        assert d.mode is not Mode.STEP and not d.prepared
        d.handle(Command.NEXT)


def test_presentation_ends_with_why_rules_and_summary(tmp_path: Path) -> None:
    d = demo(tmp_path)
    d.handle(Command.PRESENTATION)
    for _ in range(3):
        d.handle(Command.NEXT)
    assert (d.presentation_step, d.screen) == (4, Screen.WHY)
    d.handle(Command.NEXT)
    assert (d.presentation_step, d.screen) == (5, Screen.RULES)
    d.handle(Command.NEXT)
    d.handle(Command.NEXT)
    assert (d.presentation_step, d.screen) == (6, Screen.SUMMARY)


def test_arrows_outside_presentation_do_nothing(tmp_path: Path) -> None:
    d = demo(tmp_path)
    for command in (Command.NEXT, Command.BACK, Command.UP, Command.DOWN):
        d.handle(command)
    assert (d.presentation_step, d.mode, d.scroll) == (None, Mode.RANDOM, 0)


def test_space_on_summary_does_nothing(tmp_path: Path) -> None:
    d = demo(tmp_path)
    d.handle(Command.PRESENTATION)
    for _ in range(5):
        d.handle(Command.NEXT)
    assert d.screen is Screen.SUMMARY
    before = (d.snapshot, d.paused, d.screen)
    d.handle(Command.SPACE)
    run(d, 10)
    assert (d.snapshot, d.paused, d.screen) == before


def test_speed_is_limited(tmp_path: Path) -> None:
    d = demo(tmp_path)
    for _ in range(10):
        d.handle(Command.FASTER)
    assert d.speed == 8
    for _ in range(10):
        d.handle(Command.SLOWER)
    assert d.speed == 0.25


def test_scroll_only_when_expanded(tmp_path: Path) -> None:
    d = demo(tmp_path)
    d.handle(Command.MODE_STEP)
    d.handle(Command.SPACE)
    d.handle(Command.SPACE)
    d.handle(Command.EXPAND)
    for _ in range(500):
        d.handle(Command.DOWN)
    assert d.trace is not None
    # Blättern endet bei der letzten vollen Seite (14 Zeilen, dazu 2 Überschriften).
    assert d.scroll == max(0, len(d.trace.match_set) + 2 - 14)


def test_overlay_toggles_and_escape_quits_last(tmp_path: Path) -> None:
    d = demo(tmp_path)
    d.handle(Command.HELP)
    assert d.screen is Screen.HELP
    d.handle(Command.CLOSE)
    assert d.screen is Screen.MAIN and not d.quit  # type: ignore[comparison-overlap]
    d.handle(Command.CLOSE)
    assert d.quit


def test_training_toggles_and_survives_mode_change(tmp_path: Path) -> None:
    d = demo(tmp_path)
    d.handle(Command.TRAIN)
    run(d, 3)
    assert d.trainer is not None and d.trainer.decisions_done > 0
    d.handle(Command.MODE_STEP)
    assert d.trainer is not None
    d.handle(Command.TRAIN)
    assert d.trainer is None


def test_finished_training_replaces_the_population(tmp_path: Path) -> None:
    d = demo(tmp_path)
    d.training_decisions = 300
    d.training_eval_every = 100
    d.handle(Command.TRAIN)
    run(d, 200)
    assert d.trainer is None and d.session.learner.time <= 300
    d.handle(Command.RESET)
    assert d.session.learner.time == 90_000


def test_reset_cancels_training(tmp_path: Path) -> None:
    d = demo(tmp_path)
    d.handle(Command.TRAIN)
    d.handle(Command.RESET)
    assert d.trainer is None


def test_save_writes_loadable_json(tmp_path: Path) -> None:
    d = demo(tmp_path)
    d.handle(Command.SAVE)
    d.handle(Command.SAVE)
    files = sorted(tmp_path.glob("population_*.json"))
    assert len(files) == 2
    learner, config = load_population(files[0])
    assert config == d.session.config and len(learner.population) == 79


def test_rules_view_is_available(tmp_path: Path) -> None:
    view = demo(tmp_path).rules_view()
    assert len(view.featured) == 3 and len(view.rules) == 20
    assert view.example_action == 1


@pytest.mark.parametrize("command", list(Command))
def test_no_command_crashes_in_any_screen(command: Command, tmp_path: Path) -> None:
    d = demo(tmp_path)
    for screen_command in (Command.MODE_STEP, Command.HELP, Command.RULES):
        d.handle(screen_command)
        d.handle(command)
        d.tick()
