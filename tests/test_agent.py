import pytest
from helpers import make_classifier, rng

from lcs_demo.xcs.agent import Learner, exploit_action, run_step
from lcs_demo.xcs.classifier import Classifier
from lcs_demo.xcs.config import Config

MULTI_STEP = Config(N=400, theta_GA=10**9, do_action_set_subsumption=False)


class ScriptEnvironment:
    """Zustand "0" (Reward 0), danach Zustand "1" (Reward 1000, Ende)."""

    num_actions = 2

    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.step = 0

    def observe(self) -> str:
        return "01"[self.step]

    def execute(self, action: int) -> float:
        self.step += 1
        return 1000.0 if self.step == 2 else 0.0

    def end_of_problem(self) -> bool:
        return self.step == 2


def script_population() -> list[Classifier]:
    return [
        make_classifier("0", 0, prediction=100, experience=10),
        make_classifier("0", 1, prediction=0, experience=10),
        make_classifier("1", 0, prediction=500, experience=10),
        make_classifier("1", 1, prediction=0, experience=10),
    ]


def test_multi_step_updates() -> None:
    learner, env, generator = Learner(script_population()), ScriptEnvironment(), rng()
    first = run_step(learner, env, MULTI_STEP, generator, explore=False)
    assert first.updates == []
    second = run_step(learner, env, MULTI_STEP, generator, explore=False)
    previous, current = second.updates
    assert (previous.target, current.target) == ("previous", "current")
    assert previous.payoff == pytest.approx(355.0)  # 0 + 0.71 * 500
    assert previous.changes[0][0].prediction == 100.0
    assert previous.changes[0][1].prediction == pytest.approx(151.0)
    assert current.payoff == 1000.0
    assert current.changes[0][1].prediction == pytest.approx(600.0)
    assert learner.previous is None
    assert learner.time == 2


def test_trace_is_a_snapshot() -> None:
    learner, env, generator = Learner(script_population()), ScriptEnvironment(), rng()
    first = run_step(learner, env, MULTI_STEP, generator, explore=False)
    run_step(learner, env, MULTI_STEP, generator, explore=False)
    assert first.match_set[0].prediction == 100.0


def test_removed_classifier_in_previous_set_is_ignored() -> None:
    learner, env, generator = Learner(script_population()), ScriptEnvironment(), rng()
    run_step(learner, env, MULTI_STEP, generator, explore=False)
    removed = learner.population.pop(0)  # steht noch im gemerkten Action Set
    second = run_step(learner, env, MULTI_STEP, generator, explore=False)
    assert [update.target for update in second.updates] == ["current"]
    assert (removed.prediction, removed.experience) == (100.0, 10)


def test_exploit_without_match_returns_none() -> None:
    population: list[Classifier] = []
    assert exploit_action(population, "01", 2) is None
    assert population == []


def test_same_seed_same_population() -> None:
    def train() -> list[tuple[str, int, float, float, int]]:
        learner, env, generator = Learner(), ScriptEnvironment(), rng()
        for _ in range(500):
            run_step(learner, env, Config(N=40), generator)
            if env.end_of_problem():
                env.reset()
        return [
            (cl.condition, cl.action, cl.prediction, cl.fitness, cl.numerosity)
            for cl in learner.population
        ]

    assert train() == train()
