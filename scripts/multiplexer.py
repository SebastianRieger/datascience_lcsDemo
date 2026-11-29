"""6-Bit-Multiplexer: Training, Genauigkeit über die Zeit und CSV für die Abbildungen.

Aufruf: uv run python scripts/multiplexer.py
"""

import csv
import time
from dataclasses import astuple, dataclass, fields
from pathlib import Path

import numpy as np

from lcs_demo.env.multiplexer import Multiplexer
from lcs_demo.xcs.agent import Learner, exploit_action, run_step
from lcs_demo.xcs.config import Config

# N: übliche Größe für dieses Problem. p_explr = 1: reine Exploration beim Training,
# gemessen wird getrennt davon ohne Lernen.
CONFIG = Config(N=400, p_explr=1.0)
ALL_SITUATIONS = [format(number, "06b") for number in range(64)]


@dataclass(frozen=True)
class Row:
    seed: int
    problems: int
    accuracy: float  # Anteil richtiger Antworten über alle 64 Eingaben
    macro_classifiers: int
    micro_classifiers: int


def train_run(seed: int, problems: int = 10_000, eval_every: int = 200) -> list[Row]:
    rng = np.random.default_rng(seed)
    env = Multiplexer(rng)
    learner = Learner()
    rows = []
    for problem in range(1, problems + 1):
        env.reset()
        run_step(learner, env, CONFIG, rng, explore=True)
        if problem % eval_every == 0:
            correct = sum(
                exploit_action(learner.population, s, 2) == env.correct_action(s)
                for s in ALL_SITUATIONS
            )
            rows.append(
                Row(
                    seed,
                    problem,
                    correct / len(ALL_SITUATIONS),
                    len(learner.population),
                    sum(cl.numerosity for cl in learner.population),
                )
            )
    return rows


def main() -> None:
    output = Path("results/multiplexer.csv")
    output.parent.mkdir(exist_ok=True)
    start = time.perf_counter()
    rows: list[Row] = []
    for seed in range(10):
        run = train_run(seed)
        rows.extend(run)
        last = run[-1]
        print(
            f"Seed {seed}: Genauigkeit {last.accuracy:.4f}, "
            f"Makro-Classifier {last.macro_classifiers}"
        )
    finals = [row.accuracy for row in rows if row.problems == 10_000]
    print(f"Mittel über 10 Seeds: {sum(finals) / len(finals):.4f}")
    print(f"Minimum: {min(finals):.4f}")
    print(f"Laufzeit gesamt: {time.perf_counter() - start:.1f} s")
    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(field.name for field in fields(Row))
        writer.writerows(astuple(row) for row in rows)
    print(f"Geschrieben: {output}")


if __name__ == "__main__":
    main()
