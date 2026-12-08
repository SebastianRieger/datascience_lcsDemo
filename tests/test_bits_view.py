from pathlib import Path

from helpers import rng

from lcs_demo.env.flappy import FlappyEnv
from lcs_demo.ui.controller import Command, Demo, Screen
from lcs_demo.ui.view_model import bit_view

ASSETS = Path(__file__).parent.parent / "assets"


def test_bit_view_matches_the_environment_state() -> None:
    env = FlappyEnv(rng())
    for step in range(120):
        pipes = [(pipe.x, pipe.gap_center) for pipe in env.pipes]
        view = bit_view(env.bird_y, env.bird_velocity, pipes, env.config)
        assert view.state == env.observe()
        env.step_frame(step % 14 == 0)


def test_bit_view_shows_the_measured_values() -> None:
    view = bit_view(350.0, 2.5, [(250.0, 300.0)], FlappyEnv(rng()).config)
    assert (view.below_center, view.velocity, view.distance) == (50.0, 2.5, 150.0)
    assert view.state == "110100"


def test_key_b_opens_and_closes_the_explanation(tmp_path: Path) -> None:
    demo = Demo(ASSETS / "pretrained.json", ASSETS / "training_curve.csv", tmp_path)
    demo.handle(Command.MODE_TRAINED)
    for _ in range(20):
        demo.tick()
    demo.handle(Command.BITS)
    assert demo.screen is Screen.BITS
    frozen = demo.snapshot
    for _ in range(20):
        demo.tick()
    assert demo.snapshot == frozen  # während der Erklärung steht das Spiel
    demo.handle(Command.BITS)
    assert demo.screen is Screen.MAIN  # type: ignore[comparison-overlap]
