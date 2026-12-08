"""Jede Ansicht in beiden Größen: nichts abgeschnitten, nichts überlappt, Schrift >= 18."""

import os
import sys
from collections.abc import Callable
from itertools import combinations
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

from lcs_demo.ui.app import key_command, main, open_window, report_error
from lcs_demo.ui.canvas import Canvas
from lcs_demo.ui.controller import PRESENTATION_STEPS, Command, Demo
from lcs_demo.ui.playfield import MIN_SENSOR_LENGTH, sensor_end
from lcs_demo.ui.screens import draw, progress_dot_x
from lcs_demo.ui.texts import HELP, HELP_HINT

ASSETS = Path(__file__).parent.parent / "assets"
SIZES = [(1280, 720), (1920, 1080)]
pygame.font.init()


def press(*commands: Command) -> Callable[[Demo], None]:
    def apply(demo: Demo) -> None:
        for command in commands:
            demo.handle(command)
            demo.tick()

    return apply


def ticks(count: int, *commands: Command) -> Callable[[Demo], None]:
    def apply(demo: Demo) -> None:
        press(*commands)(demo)
        for _ in range(count):
            demo.tick()

    return apply


STEP = (Command.MODE_STEP, *[Command.SPACE] * 8)  # zwei Entscheidungen, ganz aufgedeckt
VIEWS: dict[str, Callable[[Demo], None]] = {
    "zufall": ticks(40),
    "zufall_absturz": ticks(75),
    "schritt_start": press(Command.MODE_STEP),
    "schritt_zustand": press(Command.MODE_STEP, Command.SPACE),
    "schritt_regeln": press(Command.MODE_STEP, *[Command.SPACE] * 2),
    "schritt_aktion": press(Command.MODE_STEP, *[Command.SPACE] * 3),
    "schritt_1": press(Command.MODE_STEP, *[Command.SPACE] * 4),
    "schritt_2": press(*STEP),
    "vorbereitet_covering": press(Command.PREPARED, *[Command.SPACE] * 2),
    "vorbereitet_ga": press(Command.PREPARED, *[Command.SPACE] * 9),
    "aufgeklappt": press(*STEP, Command.EXPAND, Command.DOWN, Command.DOWN),
    "trainiert": ticks(100, Command.MODE_TRAINED),
    "trainiert_explore": ticks(100, Command.TOGGLE_EXPLORE, Command.MODE_TRAINED),
    "training_laeuft": ticks(30, Command.MODE_TRAINED, Command.TRAIN),
    "gespeichert": press(Command.SAVE),
    "vortrag_bits": press(Command.PRESENTATION, Command.NEXT),
    "vortrag_trainiert": press(Command.PRESENTATION, Command.NEXT, Command.NEXT),
    "hilfe": press(Command.HELP),
    "parameter": press(Command.PARAMETERS),
    "bits_start": press(Command.BITS),
    "bits_schritt": press(*STEP, Command.BITS),
    "bits_trainiert": ticks(100, Command.MODE_TRAINED, Command.BITS),
    "bits_vorbereitet": press(Command.PREPARED, Command.SPACE, Command.BITS),
    "regeln": press(Command.RULES),
    "regeln_alle": press(Command.RULES, Command.EXPAND, Command.DOWN),
    "vortrag_warum": press(Command.PRESENTATION, *[Command.NEXT] * 3),
    "fazit": press(Command.PRESENTATION, *[Command.NEXT] * 5),
}


def make_demo(tmp_path: Path) -> Demo:
    return Demo(ASSETS / "pretrained.json", ASSETS / "training_curve.csv", tmp_path)


def check(canvas: Canvas) -> None:
    screen = canvas.surface.get_rect()
    assert canvas.texts, "nichts gezeichnet"
    assert canvas.overflow == []
    assert canvas.smallest_size >= 18
    for text, rect in canvas.texts:
        assert screen.contains(rect), f"außerhalb: {text!r} {rect}"
    for (first, a), (second, b) in combinations(canvas.texts, 2):
        assert not a.inflate(-2, -4).colliderect(b.inflate(-2, -4)), f"{first!r} / {second!r}"


@pytest.mark.parametrize("size", SIZES)
@pytest.mark.parametrize("view", VIEWS)
def test_view_is_readable(view: str, size: tuple[int, int], tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    VIEWS[view](demo)
    canvas = Canvas(pygame.Surface(size))
    draw(canvas, demo)
    check(canvas)


@pytest.mark.parametrize("prepared", [False, True])
def test_many_learning_steps_stay_readable(prepared: bool, tmp_path: Path) -> None:
    """Verschiedene Lagen: Episodenende, zwei Updates, GA, Subsumption."""
    demo = make_demo(tmp_path)
    demo.handle(Command.PREPARED if prepared else Command.MODE_STEP)
    canvas = Canvas(pygame.Surface((1280, 720)))
    for index in range(600):
        if index % 160 == 80:
            demo.handle(Command.TOGGLE_EXPLORE)  # führt auch zu Abstürzen
        demo.handle(Command.SPACE)
        draw(canvas, demo)
        check(canvas)


def test_progress_dots_clear_the_help_hint() -> None:
    canvas = Canvas(pygame.Surface((1280, 720)))
    assert progress_dot_x(PRESENTATION_STEPS - 1) + 7 < 1264 - canvas.width_of(HELP_HINT) - 8
    assert progress_dot_x(0) - 7 > 700


def test_letterbox_for_other_aspect_ratio() -> None:
    canvas = Canvas(pygame.Surface((1920, 1200)))
    assert canvas.scale == 1.5
    assert canvas.offset == (0, 60)


def test_every_key_is_listed_in_help() -> None:
    listed = " ".join(key for key, _ in HELP)
    for name in ("1", "2", "3", "Leertaste", "V", "→", "←", "R", "+", "−", "E", "T", "S", "G",
                 "M", "B", "K", "↑", "↓", "P", "F", "H", "Esc"):
        assert name in listed, name


def test_keys_map_to_commands() -> None:
    assert key_command(pygame.K_SPACE, " ") is Command.SPACE
    assert key_command(pygame.K_v, "v") is Command.PRESENTATION
    assert key_command(pygame.K_b, "b") is Command.BITS
    assert key_command(pygame.K_PLUS, "+") is Command.FASTER
    assert key_command(pygame.K_KP_MINUS, "-") is Command.SLOWER
    assert key_command(pygame.K_k, "k") is Command.PARAMETERS
    assert key_command(pygame.K_z, "z") is None


def test_missing_population_gives_german_message(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["--assets", str(tmp_path)], max_frames=1) == 1
    assert "Population nicht gefunden" in capsys.readouterr().err


def test_app_runs_some_frames() -> None:
    assert main([], max_frames=5) == 0


def test_sensor_lines_stay_visible_when_the_pipe_reaches_the_bird() -> None:
    assert sensor_end(100.0, 250.0) == 250.0
    assert sensor_end(100.0, 90.0) == 100.0 + MIN_SENSOR_LENGTH
    assert sensor_end(100.0, 101.0) == 100.0 + MIN_SENSOR_LENGTH


def test_expanded_rules_say_how_many_are_shown(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    press(Command.RULES, Command.EXPAND, Command.DOWN)(demo)
    canvas = Canvas(pygame.Surface((1280, 720)))
    draw(canvas, demo)
    assert "Regeln 2–15 von 20  ·  ↑↓ blättern" in [text for text, _ in canvas.texts]


def test_fullscreen_uses_the_native_resolution(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple[tuple[int, int], int]] = []

    def fake_set_mode(size: tuple[int, int], flags: int = 0) -> pygame.Surface:
        calls.append((size, flags))
        return pygame.Surface((10, 10))

    monkeypatch.setattr(pygame.display, "set_mode", fake_set_mode)
    open_window(True, (1280, 720))
    open_window(False, (1280, 720))
    assert calls == [((0, 0), pygame.FULLSCREEN), ((1280, 720), pygame.RESIZABLE)]


def test_canvas_notices_a_resized_window() -> None:
    """pygame liefert nach dem Umschalten dasselbe Objekt mit neuer Größe."""

    class Resizable(pygame.Surface):
        reported = (1280, 720)

        def get_size(self) -> tuple[int, int]:
            return self.reported

    surface = Resizable((1920, 1200))
    canvas = Canvas(surface)
    assert canvas.matches(surface)
    surface.reported = (1920, 1200)
    assert not canvas.matches(surface)
    assert not canvas.matches(pygame.Surface((1280, 720)))


def test_update_says_how_many_more_rules_changed(tmp_path: Path) -> None:
    demo = make_demo(tmp_path)
    press(*STEP)(demo)
    assert demo.trace is not None
    total = len(demo.trace.updates[0].changes)
    canvas = Canvas(pygame.Surface((1280, 720)))
    draw(canvas, demo)
    shown = sum(text.startswith("Erwartung ") and "→" in text for text, _ in canvas.texts)
    assert total > shown
    assert f"+ {total - shown} geändert" in [text for text, _ in canvas.texts]


def test_frames_option_ends_the_app() -> None:
    assert main(["--frames", "3"]) == 0


def test_errors_are_shown_in_a_window_in_the_exe(monkeypatch: pytest.MonkeyPatch) -> None:
    shown: list[str] = []
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr("lcs_demo.ui.app.message_box", shown.append)
    report_error("kaputt")
    assert shown == ["kaputt"]
