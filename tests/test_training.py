from dataclasses import asdict
from typing import Any

import pytest
from helpers import make_classifier

from lcs_demo.env.flappy_config import FlappyConfig
from lcs_demo.training import (
    TEST_SEEDS,
    VALIDATION_SEEDS,
    EvalRow,
    Trainer,
    TrainingSpec,
    evaluate,
    is_stable,
    random_agent_pipes,
    train,
)
from lcs_demo.xcs.agent import run_step
from lcs_demo.xcs.config import Config

SMALL = TrainingSpec(Config(N=50), FlappyConfig(), decisions=2000, eval_every=500,
                     eval_seeds=range(2))


def test_seed_sets_are_disjoint() -> None:
    assert not set(VALIDATION_SEEDS) & set(TEST_SEEDS)
    assert len(TEST_SEEDS) == 20


def test_truncation_is_not_learned_as_crash() -> None:
    # Mit max_pipes=0 ist jede Episode nach einer Entscheidung an der Grenze.
    spec = TrainingSpec(Config(N=50), FlappyConfig(max_pipes=0), decisions=50, eval_every=50,
                        eval_seeds=range(1))
    result = train(0, spec)
    assert len(result.episodes) == 50
    assert result.learner.previous is None
    assert all(cl.experience == 0 for cl in result.learner.population)


def test_evaluate_without_matching_rule_does_not_jump() -> None:
    assert evaluate([], FlappyConfig(), range(3)) == [0, 0, 0]


def test_evaluate_does_not_change_population() -> None:
    population = [make_classifier("######", 1, prediction=5.0)]
    before = asdict(population[0])
    evaluate(population, FlappyConfig(), range(3))
    assert len(population) == 1 and asdict(population[0]) == before


def test_train_writes_checkpoints() -> None:
    result = train(0, SMALL)
    assert [row.decisions for row in result.evaluations] == [500, 1000, 1500, 2000]
    assert result.best.mean_pipes == max(row.mean_pipes for row in result.evaluations)
    assert result.episodes and result.episodes[0].population_size > 0


def test_train_is_deterministic() -> None:
    first, second = train(3, SMALL), train(3, SMALL)
    assert first.episodes == second.episodes
    assert first.evaluations == second.evaluations


def test_random_agent_falls_quickly() -> None:
    pipes = random_agent_pipes(FlappyConfig(), range(20))
    assert len(pipes) == 20 and sum(pipes) / 20 < 1.0


def test_alternating_episodes_explore_every_other_one(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[bool] = []
    original: Any = run_step

    def spy(*args: Any, explore: bool) -> Any:
        seen.append(explore)
        return original(*args, explore=explore)

    monkeypatch.setattr("lcs_demo.training.run_step", spy)
    # max_pipes=0: jede Episode endet nach genau einer Entscheidung.
    spec = TrainingSpec(Config(N=50), FlappyConfig(max_pipes=0), decisions=6, eval_every=6,
                        eval_seeds=range(1), alternate_explore=True)
    train(0, spec)
    assert seen == [True, False, True, False, True, False]


def test_freeze_switches_off_ga_and_exploration(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[tuple[bool, int]] = []
    original: Any = run_step

    def spy(learner: Any, env: Any, config: Config, rng: Any, explore: bool) -> Any:
        seen.append((explore, config.theta_GA))
        return original(learner, env, config, rng, explore=explore)

    monkeypatch.setattr("lcs_demo.training.run_step", spy)
    spec = TrainingSpec(Config(N=50), FlappyConfig(), decisions=4, eval_every=4,
                        eval_seeds=range(1), freeze_after=2)
    train(0, spec)
    assert [explore for explore, _ in seen] == [True, True, False, False]
    assert [theta for _, theta in seen[:2]] == [25, 25]
    assert all(theta > 10**9 for _, theta in seen[2:])


def test_stability_needs_all_of_the_last_ten_checkpoints() -> None:
    def rows(values: list[float]) -> list[EvalRow]:
        return [EvalRow(0, i, i, v, 1, 1) for i, v in enumerate(values)]

    assert is_stable(rows([0.0] * 10 + [50.0] * 10), 50)
    assert not is_stable(rows([200.0] * 19 + [49.0]), 50)
    assert not is_stable(rows([200.0] * 9), 50)  # zu wenige Bewertungen


def test_trainer_in_slices_equals_train() -> None:
    trainer = Trainer(3, SMALL)
    while not trainer.finished:
        trainer.advance(300)
    assert trainer.decisions_done == SMALL.decisions
    whole = train(3, SMALL)
    assert trainer.result().episodes == whole.episodes
    assert trainer.result().evaluations == whole.evaluations
