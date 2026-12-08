"""Start der Demo: Fenster, Tasten, 60 Bilder je Sekunde.

Aufruf: uv run lcs-demo [--size 1920x1080]
--frames N beendet nach N Bildern (Selbsttest).
"""

import argparse
import ctypes
import sys
from collections.abc import Sequence
from pathlib import Path

import pygame

from lcs_demo.paths import assets_dir, is_exe, save_dir
from lcs_demo.ui import texts
from lcs_demo.ui.canvas import Canvas
from lcs_demo.ui.controller import Command, Demo
from lcs_demo.ui.screens import draw

FPS = 60
KEYS = {
    pygame.K_1: Command.MODE_RANDOM,
    pygame.K_2: Command.MODE_STEP,
    pygame.K_3: Command.MODE_TRAINED,
    pygame.K_SPACE: Command.SPACE,
    pygame.K_v: Command.PRESENTATION,
    pygame.K_RIGHT: Command.NEXT,
    pygame.K_LEFT: Command.BACK,
    pygame.K_r: Command.RESET,
    pygame.K_e: Command.TOGGLE_EXPLORE,
    pygame.K_t: Command.TRAIN,
    pygame.K_s: Command.SAVE,
    pygame.K_h: Command.HELP,
    pygame.K_g: Command.RULES,
    pygame.K_b: Command.BITS,
    pygame.K_k: Command.PARAMETERS,
    pygame.K_m: Command.EXPAND,
    pygame.K_UP: Command.UP,
    pygame.K_DOWN: Command.DOWN,
    pygame.K_p: Command.PREPARED,
    pygame.K_ESCAPE: Command.CLOSE,
}


def key_command(key: int, character: str) -> Command | None:
    """Plus und Minus über das Zeichen, damit jede Tastaturbelegung funktioniert."""
    if character == "+" or key in (pygame.K_PLUS, pygame.K_KP_PLUS):
        return Command.FASTER
    if character == "-" or key in (pygame.K_MINUS, pygame.K_KP_MINUS):
        return Command.SLOWER
    return KEYS.get(key)


def open_window(fullscreen: bool, size: tuple[int, int]) -> pygame.Surface:
    """Vollbild in der eigenen Auflösung des Bildschirms, ohne den Videomodus umzuschalten."""
    if fullscreen:
        return pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    return pygame.display.set_mode(size, pygame.RESIZABLE)


def message_box(text: str) -> None:
    ctypes.windll.user32.MessageBoxW(None, text, "XCS-Demo", 0x10)  # 0x10: Fehlersymbol


def report_error(text: str) -> None:
    """Die .exe hat kein Konsolenfenster, dort braucht ein Fehler ein eigenes Fenster."""
    if is_exe():
        message_box(text)
    else:
        print(text, file=sys.stderr)


def main(argv: Sequence[str] | None = None, max_frames: int | None = None) -> int:
    parser = argparse.ArgumentParser(description="Interaktive XCS-Demo")
    parser.add_argument("--size", default="1280x720", help="Fenstergröße, z. B. 1920x1080")
    parser.add_argument("--assets", type=Path, default=assets_dir())
    parser.add_argument("--frames", type=int, help="nach N Bildern beenden (Selbsttest)")
    args = parser.parse_args(argv)
    width, height = (int(part) for part in args.size.split("x"))
    max_frames = args.frames if max_frames is None else max_frames

    try:
        demo = Demo(
            args.assets / "pretrained.json", args.assets / "training_curve.csv", save_dir()
        )
        demo.rules_view()  # einmal vorab rechnen, damit [G] sofort reagiert
    except (OSError, ValueError, KeyError) as error:
        report_error(texts.LOAD_ERROR.format(detail=error))
        return 1

    if sys.platform == "win32":  # sonst vergrößert Windows das Fenster unscharf
        ctypes.windll.user32.SetProcessDPIAware()
    pygame.init()
    pygame.display.set_caption("XCS-Demo")
    fullscreen = False
    window = open_window(fullscreen, (width, height))
    clock = pygame.time.Clock()
    canvas = Canvas(window)
    frames = 0
    while not demo.quit and (max_frames is None or frames < max_frames):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                demo.quit = True
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_f:
                    fullscreen = not fullscreen
                    open_window(fullscreen, (width, height))
                command = key_command(event.key, event.unicode)
                if command is not None:
                    demo.handle(command)
        surface = pygame.display.get_surface()
        assert surface is not None
        if not canvas.matches(surface):
            canvas = Canvas(surface)
        demo.tick()
        draw(canvas, demo)
        pygame.display.flip()
        clock.tick(FPS)
        frames += 1
    pygame.quit()
    return 0


def run() -> None:
    sys.exit(main())


if __name__ == "__main__":
    run()
