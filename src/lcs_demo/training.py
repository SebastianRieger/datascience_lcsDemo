"""Training und Bewertung von XCS in der Flappy-Umgebung, ohne Oberfläche."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

from lcs_demo.env.flappy import FlappyEnv
from lcs_demo.env.flappy_config import FlappyConfig
from lcs_demo.xcs.agent import Learner, exploit_action, run_step
from lcs_demo.xcs.config import Config
from lcs_demo.xcs.persistence import load_environment
from lcs_demo.xcs.population import Population
from lcs_demo.xcs.stats import hash_share, mean_error

VALIDATION_SEEDS = range(1000, 1010)  # zur Auswahl der besten Population
TEST_SEEDS = range(2000, 2020)  # nur für die Abnahme


@dataclass(frozen=True)
class TrainingSpec:
    config: Config
    flappy: FlappyConfig
    decisions: int = 200_000  # Trainingsbudget je Seed
    eval_every: int = 10_000
    eval_seeds: Sequence[int] = VALIDATION_SEEDS
    alternate_explore: bool = False  # Episoden abwechselnd explorierend und gierig
    freeze_after: int | None = None  # danach weder GA noch Exploration


@dataclass(frozen=True)
class EpisodeRow:
    """Eine Trainingsepisode (bei alternate_explore ist jede zweite gierig)."""

    seed: int
    episode: int
    pipes: int
    population_size: int  # Makro-Classifier
    mean_error: float
    hash_share: float
    decisions: int  # Entscheidungen seit Trainingsbeginn


@dataclass(frozen=True)
class EvalRow:
    """Bewertung ohne Lernen und ohne Exploration."""

    seed: int
    decisions: int
    episode: int
    mean_pipes: float
    macro_classifiers: int
    micro_classifiers: int


@dataclass
class TrainingResult:
    episodes: list[EpisodeRow]
    evaluations: list[EvalRow]
    learner: Learner  # Stand am Ende
    best_learner: Learner  # Stand der besten Bewertung
    best: EvalRow


def is_stable(evaluations: Sequence[EvalRow], target: float, last: int = 10) -> bool:
    """Stabil: alle letzten Bewertungen eines Seeds erreichen das Ziel."""
    return len(evaluations) >= last and all(row.mean_pipes >= target for row in evaluations[-last:])


def load_flappy_config(population_file: Path) -> FlappyConfig:
    """Die Umgebungseinstellungen, mit denen eine gespeicherte Population trainiert wurde."""
    return FlappyConfig(**load_environment(population_file))  # type: ignore[arg-type]


def play_greedy(population: Population, flappy: FlappyConfig, seed: int) -> tuple[int, list[str]]:
    """Eine Episode ohne Lernen: passierte Rohre und die Zustände aller Entscheidungen.

    Ohne passende Regel wird nicht gesprungen.
    """
    env = FlappyEnv(np.random.default_rng(seed), flappy)
    actions: dict[str, int] = {}  # die Population ist fest, also je Zustand einmal rechnen
    states = []
    while not (env.crashed or env.truncated):
        state = env.observe()
        states.append(state)
        if state not in actions:
            action = exploit_action(population, state, env.num_actions)
            actions[state] = 0 if action is None else action
        env.execute(actions[state])
    return env.pipes_passed, states


def evaluate(population: Population, flappy: FlappyConfig, seeds: Iterable[int]) -> list[int]:
    """Passierte Rohre je Seed."""
    return [play_greedy(population, flappy, seed)[0] for seed in seeds]


def random_agent_pipes(flappy: FlappyConfig, seeds: Iterable[int]) -> list[int]:
    """Vergleich ohne Lernen: springt bei jeder Entscheidung mit Wahrscheinlichkeit 0,5."""
    results = []
    for seed in seeds:
        rng = np.random.default_rng(seed)
        env = FlappyEnv(rng, flappy)
        while not (env.crashed or env.truncated):
            env.execute(int(rng.integers(0, 2)))
        results.append(env.pipes_passed)
    return results


def train(seed: int, spec: TrainingSpec) -> TrainingResult:
    rng = np.random.default_rng(seed)
    env = FlappyEnv(rng, spec.flappy)
    learner = Learner()
    episodes: list[EpisodeRow] = []
    evaluations: list[EvalRow] = []
    best: EvalRow | None = None
    best_learner = Learner()
    # Ein unerreichbar großer GA-Abstand schaltet den GA ab.
    frozen_config = replace(spec.config, theta_GA=10**12)

    for decision in range(1, spec.decisions + 1):
        explore = not spec.alternate_explore or len(episodes) % 2 == 0
        config = spec.config
        if spec.freeze_after is not None and decision > spec.freeze_after:
            explore = False
            config = frozen_config
        run_step(learner, env, config, rng, explore=explore)
        if env.end_of_problem() or env.truncated:
            episodes.append(
                EpisodeRow(
                    seed,
                    len(episodes) + 1,
                    env.pipes_passed,
                    len(learner.population),
                    mean_error(learner.population),
                    hash_share(learner.population),
                    decision,
                )
            )
            learner.previous = None  # an der Rohrgrenze gibt es kein Abschluss-Update
            env.reset()

        if decision % spec.eval_every == 0:
            pipes = evaluate(learner.population, spec.flappy, spec.eval_seeds)
            row = EvalRow(
                seed,
                decision,
                len(episodes),
                sum(pipes) / len(pipes),
                len(learner.population),
                sum(cl.numerosity for cl in learner.population),
            )
            evaluations.append(row)
            if best is None or (row.mean_pipes, -row.macro_classifiers) > (
                best.mean_pipes,
                -best.macro_classifiers,
            ):
                best = row
                best_learner = Learner([cl.copy() for cl in learner.population], learner.time)

    if best is None:
        raise ValueError("Budget kleiner als eval_every: keine Bewertung durchgeführt.")
    return TrainingResult(episodes, evaluations, learner, best_learner, best)
