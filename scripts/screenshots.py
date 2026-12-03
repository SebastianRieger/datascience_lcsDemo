"""Screenshots aller Modi und Vortragsschritte in 1280×720 und 1920×1080.

Aufruf: uv run python scripts/screenshots.py
Die Bilder entstehen mit denselben Zeichenfunktionen wie die Demo.
"""

import os
from collections.abc import Callable
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from lcs_demo.ui.canvas import Canvas
from lcs_demo.ui.controller import Command, Demo
from lcs_demo.ui.screens import draw

SIZES = ((1280, 720), (1920, 1080))
OUTPUT = Path("docs/screenshots")


def after(*commands: Command, ticks: int = 0) -> Callable[[Demo], None]:
    def apply(demo: Demo) -> None:
        for command in commands:
            demo.handle(command)
        for _ in range(ticks):
            demo.tick()

    return apply


def presentation(step: int, *commands: Command, ticks: int = 0) -> Callable[[Demo], None]:
    return after(Command.PRESENTATION, *[Command.NEXT] * (step - 1), *commands, ticks=ticks)


SHOTS: dict[str, Callable[[Demo], None]] = {
    # Für Person 1: Spielfeld mit Sensoren, Zustand, Aktion, Reward.
    "person1_spielfeld": after(ticks=30),
    # Für Person 2: Match Set und Action Set markiert.
    "person2_match_action_set": after(Command.MODE_STEP, *[Command.SPACE] * 7),
    "person2_covering": after(Command.PREPARED, *[Command.SPACE] * 2),
    "person2_stufe3": after(Command.PREPARED, *[Command.SPACE] * 3),
    "person2_ga": after(Command.PREPARED, *[Command.SPACE] * 9),
    "modus1_zufall": after(ticks=75),
    "modus2_schritt": after(Command.MODE_STEP, *[Command.SPACE] * 48),
    "modus2_aufgeklappt": after(Command.MODE_STEP, *[Command.SPACE] * 7, Command.EXPAND),
    "modus3_trainiert": after(Command.MODE_TRAINED, ticks=200),
    "training_laeuft": after(Command.TRAIN, ticks=1500),
    "hilfe": after(Command.HELP),
    "parameter": after(Command.PARAMETERS),
    "person1_zustandsbits": presentation(2),
    "regeln_alle": after(Command.RULES, Command.EXPAND),
    "vortrag1_zufall": presentation(1, ticks=30),
    "vortrag2_bits": presentation(2),
    "vortrag3_schritt": presentation(3, *[Command.SPACE] * 9),
    "vortrag4_trainiert": presentation(4, ticks=400),
    "vortrag5_warum": presentation(5),
    "vortrag6_regeln": presentation(6),
    "vortrag7_fazit": presentation(7),
}


def main() -> None:
    pygame.font.init()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    assets = Path("assets")
    for name, prepare in SHOTS.items():
        demo = Demo(assets / "pretrained.json", assets / "training_curve.csv", Path("saves"))
        prepare(demo)
        for width, height in SIZES:
            canvas = Canvas(pygame.Surface((width, height)))
            draw(canvas, demo)
            pygame.image.save(canvas.surface, OUTPUT / f"{name}_{height}p.png")
    print(f"{len(SHOTS) * len(SIZES)} Screenshots in {OUTPUT}")


if __name__ == "__main__":
    main()
