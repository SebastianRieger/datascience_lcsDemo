"""Jede Ansicht in beiden Größen: nichts abgeschnitten, nichts überlappt, Schrift >= 18."""

import os
from collections.abc import Callable
from itertools import combinations
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

from lcs_demo.ui.app import key_command, main
from lcs_demo.ui.canvas import Canvas
from lcs_demo.ui.controller import Command, Demo
from lcs_demo.ui.screens import draw
from lcs_demo.ui.texts import HELP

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


STEP = (Command.MODE_STEP, Command.SPACE, Command.SPACE)
VIEWS: dict[str, Callable[[Demo], None]] = {
    "zufall": ticks(40),
    "zufall_absturz": ticks(75),
    "schritt_start": press(Command.MODE_STEP),
    "schritt_1": press(Command.MODE_STEP, Command.SPACE),
    "schritt_2": press(*STEP),
    "vorbereitet_covering": press(Command.PREPARED, Command.SPACE),
    "vorbereitet_ga": press(Command.PREPARED, Command.SPACE, Command.SPACE),
    "aufgeklappt": press(*STEP, Command.EXPAND, Command.DOWN, Command.DOWN),
    "trainiert": ticks(100, Command.MODE_TRAINED),
    "trainiert_explore": ticks(100, Command.TOGGLE_EXPLORE, Command.MODE_TRAINED),
    "training_laeuft": ticks(30, Command.MODE_TRAINED, Command.TRAIN),
    "gespeichert": press(Command.SAVE),
    "vortrag": press(Command.PRESENTATION, Command.NEXT),
    "hilfe": press(Command.HELP),
    "regeln": press(Command.RULES),
    "regeln_alle": press(Command.RULES, Command.EXPAND, Command.DOWN),
    "fazit": press(Command.PRESENTATION, Command.NEXT, Command.NEXT, Command.NEXT, Command.NEXT),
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
    for index in range(150):
        if index % 40 == 20:
            demo.handle(Command.TOGGLE_EXPLORE)  # führt auch zu Abstürzen
        demo.handle(Command.SPACE)
        draw(canvas, demo)
        check(canvas)


def test_letterbox_for_other_aspect_ratio() -> None:
    canvas = Canvas(pygame.Surface((1920, 1200)))
    assert canvas.scale == 1.5
    assert canvas.offset == (0, 60)


def test_every_key_is_listed_in_help() -> None:
    listed = " ".join(key for key, _ in HELP)
    for name in ("1", "2", "3", "Leertaste", "V", "→", "←", "R", "+", "−", "E", "T", "S", "G",
                 "M", "↑", "↓", "P", "F", "H", "Esc"):
        assert name in listed, name


def test_keys_map_to_commands() -> None:
    assert key_command(pygame.K_SPACE, " ") is Command.SPACE
    assert key_command(pygame.K_v, "v") is Command.PRESENTATION
    assert key_command(pygame.K_PLUS, "+") is Command.FASTER
    assert key_command(pygame.K_KP_MINUS, "-") is Command.SLOWER
    assert key_command(pygame.K_z, "z") is None


def test_missing_population_gives_german_message(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["--assets", str(tmp_path)], max_frames=1) == 1
    assert "Population nicht gefunden" in capsys.readouterr().err


def test_app_runs_some_frames() -> None:
    assert main([], max_frames=5) == 0
