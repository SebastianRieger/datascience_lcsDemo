"""Der Ablauf eines Lernschritts (Butz & Wilson, RUN EXPERIMENT)."""

from dataclasses import dataclass, field
from typing import Literal

import numpy as np

from lcs_demo.env.base import Environment
from lcs_demo.xcs.classifier import Classifier
from lcs_demo.xcs.config import Config
from lcs_demo.xcs.covering import generate_match_set
from lcs_demo.xcs.ga import run_ga
from lcs_demo.xcs.matching import does_match
from lcs_demo.xcs.population import Population
from lcs_demo.xcs.prediction import (
    generate_action_set,
    generate_prediction_array,
    greedy_action,
    select_action,
)
from lcs_demo.xcs.trace import GAEvent, SetUpdate, StepTrace
from lcs_demo.xcs.update import update_set


@dataclass
class PreviousStep:
    """Multi-Step: das noch nicht belohnte Action Set des letzten Schritts."""

    action_set: list[Classifier]
    reward: float
    situation: str


@dataclass
class Learner:
    """Alles, was XCS zwischen zwei Schritten behält."""

    population: Population = field(default_factory=list)
    time: int = 0  # Zahl der bisherigen Lernschritte
    previous: PreviousStep | None = None


def run_step(
    learner: Learner,
    env: Environment,
    config: Config,
    rng: np.random.Generator,
    explore: bool = True,
) -> StepTrace:
    """Butz & Wilson, RUN EXPERIMENT: eine Iteration.

    Multi-Step: Das vorige Action Set erhält ρ₋₁ + gamma · max(PA). Endet das Problem,
    erhält zusätzlich das aktuelle Action Set den Reward. Single-Step ist der Fall, in dem
    jeder Schritt endet. Das Zurücksetzen der Umgebung übernimmt der Aufrufer.
    """
    learner.time += 1
    situation = env.observe()
    match_set, covered = generate_match_set(
        learner.population, situation, env.num_actions, learner.time, config, rng
    )
    prediction_array = generate_prediction_array(match_set, env.num_actions)
    snapshot = [cl.copy() for cl in match_set]
    action, explored = select_action(prediction_array, explore, config, rng)
    action_set = generate_action_set(match_set, action)
    reward = env.execute(action)
    done = env.end_of_problem()

    updates: list[SetUpdate] = []
    ga_events: list[GAEvent] = []

    def reinforce(
        target: Literal["previous", "current"],
        rules: list[Classifier],
        payoff: float,
        rule_reward: float,
        rules_situation: str,
    ) -> None:
        # Gelöschte oder subsumierte Regeln dürfen nicht weiterlernen.
        alive = [cl for cl in rules if cl in learner.population]
        if not alive:
            return
        before = [(cl, cl.copy()) for cl in alive]
        update_set(alive, payoff, learner.population, config, rng)
        updates.append(
            SetUpdate(
                target,
                payoff,
                changes=[(old, cl.copy()) for cl, old in before],
                reward=rule_reward,
                subsumed=[old.condition for cl, old in before if cl not in learner.population],
            )
        )
        event = run_ga(
            alive,
            rules_situation,
            learner.population,
            env.num_actions,
            learner.time,
            config,
            rng,
        )
        if event is not None:
            ga_events.append(event)

    if learner.previous is not None:
        best = max(p for p in prediction_array if p is not None)
        payoff = learner.previous.reward + config.gamma * best
        reinforce(
            "previous",
            learner.previous.action_set,
            payoff,
            learner.previous.reward,
            learner.previous.situation,
        )
    if done:
        reinforce("current", action_set, reward, reward, situation)
        learner.previous = None
    else:
        learner.previous = PreviousStep(action_set, reward, situation)

    return StepTrace(
        situation=situation,
        match_set=snapshot,
        covered=covered,
        prediction_array=prediction_array,
        action=action,
        explored=explored,
        reward=reward,
        end_of_problem=done,
        updates=updates,
        ga_events=ga_events,
    )


def finish_episode(learner: Learner, env: Environment) -> None:
    """Neue Episode, auch nach der Rohrgrenze: kein Bootstrapping über das Ende hinweg."""
    learner.previous = None
    env.reset()


def act(
    population: Population,
    situation: str,
    num_actions: int,
    config: Config,
    rng: np.random.Generator,
    explore: bool,
) -> StepTrace:
    """Anwenden ohne Lernen und ohne Covering, mit Protokoll für die Anzeige.

    Ohne passende Regel wird Aktion 0 gewählt.
    """
    match_set = [cl for cl in population if does_match(cl, situation)]
    prediction_array = generate_prediction_array(match_set, num_actions)
    action, explored = 0, False
    if any(prediction is not None for prediction in prediction_array):
        action, explored = select_action(prediction_array, explore, config, rng)
    return StepTrace(
        situation=situation,
        match_set=[cl.copy() for cl in match_set],
        covered=[],
        prediction_array=prediction_array,
        action=action,
        explored=explored,
        reward=0.0,
        end_of_problem=False,
        updates=[],
        ga_events=[],
    )


def exploit_action(population: Population, situation: str, num_actions: int) -> int | None:
    """Reine Anwendung ohne Lernen und ohne Covering. None, wenn keine Regel passt."""
    match_set = [cl for cl in population if does_match(cl, situation)]
    return greedy_action(generate_prediction_array(match_set, num_actions))
