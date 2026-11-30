"""Warum lernt XCS Flappy nicht stabil? Zwei Prüfungen unabhängig von XCS.

1. Empfindlichkeit: die gespeicherte Strategie, in genau einem Zustand umgedreht.
2. Q-Tabelle auf denselben 24 Zuständen (ohne GA und Verallgemeinerung).

Aufruf: uv run python scripts/diagnose.py   (ca. 2 Minuten)
"""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from lcs_demo.env.encoding import ALL_STATES
from lcs_demo.env.flappy import FlappyEnv
from lcs_demo.training import VALIDATION_SEEDS, load_flappy_config
from lcs_demo.xcs.agent import exploit_action
from lcs_demo.xcs.persistence import load_population

PRETRAINED = Path("assets/pretrained.json")
SEEDS = range(5)
DECISIONS, EVAL_EVERY = 200_000, 10_000
GAMMA, BETA = 0.71, 0.05  # wie Variante M1


def score(policy: dict[str, int]) -> float:
    """Mittlere Rohrzahl der festen Strategie auf den Validierungs-Seeds."""
    flappy = load_flappy_config(PRETRAINED)
    pipes = []
    for seed in VALIDATION_SEEDS:
        env = FlappyEnv(np.random.default_rng(seed), flappy)
        while not (env.crashed or env.truncated):
            env.execute(policy.get(env.observe(), 0))
        pipes.append(env.pipes_passed)
    return float(np.mean(pipes))


def q_table_run(job: tuple[int, float, bool]) -> list[float]:
    """Q-Learning; averaged: echter Mittelwert statt fester Lernrate. Gibt Bewertungen."""
    seed, p_explr, averaged = job
    rng = np.random.default_rng(seed)
    env = FlappyEnv(rng, load_flappy_config(PRETRAINED))
    values = {state: [0.0, 0.0] for state in ALL_STATES}
    visits = {state: [0, 0] for state in ALL_STATES}
    evaluations = []
    for step in range(1, DECISIONS + 1):
        state = env.observe()
        action = int(values[state][1] > values[state][0])
        if rng.random() < p_explr:
            action = int(rng.integers(2))
        reward = env.execute(action)
        target = reward if env.crashed else reward + GAMMA * max(values[env.observe()])
        visits[state][action] += 1
        rate = 1 / visits[state][action]
        if not averaged:
            rate = max(rate, BETA)
        values[state][action] += rate * (target - values[state][action])
        if env.crashed or env.truncated:
            env.reset()
        if step % EVAL_EVERY == 0:
            evaluations.append(score({s: int(q[1] > q[0]) for s, q in values.items()}))
    return evaluations


def main() -> None:
    learner, _ = load_population(PRETRAINED)
    policy = {s: exploit_action(learner.population, s, 2) or 0 for s in ALL_STATES}
    flipped = [score({**policy, s: 1 - policy[s]}) for s in ALL_STATES]
    print(f"Gespeicherte Strategie: {score(policy):.0f} Rohre")
    print(
        f"Ein Zustand umgedreht: {sum(v < 50 for v in flipped)} von {len(flipped)} "
        "Fällen unter 50 Rohren"
    )
    with ProcessPoolExecutor() as pool:
        for p_explr in (0.5, 0.1):
            for averaged in (False, True):
                jobs = [(seed, p_explr, averaged) for seed in SEEDS]
                runs = np.array(list(pool.map(q_table_run, jobs)))
                second_half = runs[:, runs.shape[1] // 2 :]
                stable = sum(bool((run[-10:] >= 50).all()) for run in runs)
                rate = "Mittelwert" if averaged else f"beta={BETA}"
                print(
                    f"Q-Tabelle p_explr={p_explr}, {rate}: "
                    f"Bewertungen >= 50 {np.mean(runs >= 50):.0%}, "
                    f"zweite Hälfte {np.mean(second_half >= 50):.0%}, "
                    f"stabile Seeds {stable} von {len(SEEDS)}"
                )


if __name__ == "__main__":
    main()
