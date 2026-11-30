from pathlib import Path

import pytest

from lcs_demo.env.flappy_config import FlappyConfig
from lcs_demo.training import TEST_SEEDS, evaluate
from lcs_demo.xcs.persistence import load_population

PRETRAINED = Path(__file__).parent.parent / "assets" / "pretrained.json"


@pytest.mark.acceptance
def test_pretrained_agent_passes_fifty_pipes() -> None:
    learner, _ = load_population(PRETRAINED)
    pipes = evaluate(learner.population, FlappyConfig(), TEST_SEEDS)
    assert len(pipes) == 20
    assert sum(pipes) / len(pipes) >= 50, pipes


def test_pretrained_is_the_chosen_variant_and_reproducible() -> None:
    learner, config = load_population(PRETRAINED)
    assert (config.N, config.beta) == (400, 0.05)  # M1
    first = evaluate(learner.population, FlappyConfig(), range(3))
    assert first == evaluate(learner.population, FlappyConfig(), range(3))
