"""Die gelernten Regeln einer gespeicherten Population als Text.

Aufruf: uv run python scripts/rules.py [pfad]
"""

import argparse
import sys
from pathlib import Path

from lcs_demo.rules import compact_rules, rule_to_text, visited_states
from lcs_demo.training import VALIDATION_SEEDS, evaluate, load_flappy_config
from lcs_demo.xcs.persistence import load_population


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("population", nargs="?", type=Path, default=Path("assets/pretrained.json"))
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    learner, _ = load_population(args.population)
    flappy = load_flappy_config(args.population)
    visits = visited_states(learner.population, flappy, VALIDATION_SEEDS)
    rules = compact_rules(learner.population, visits)
    for cl in rules:
        # p mitzeigen: Eine Regel sagt einen Payoff voraus, sie ist kein Befehl.
        print(
            f"{cl.condition}  {rule_to_text(cl):70s} "
            f"p={cl.prediction:7.1f} eps={cl.error:6.1f} F={cl.fitness:.2f} "
            f"num={cl.numerosity:3d} exp={cl.experience}"
        )
    pipes = evaluate(rules, flappy, VALIDATION_SEEDS)
    print(
        f"{len(rules)} von {len(learner.population)} Makro-Classifiern. Nur mit diesen Regeln: "
        f"{sum(pipes) / len(pipes):.1f} Rohre im Mittel (Validierungs-Seeds), "
        f"{len(visits)} besuchte Zustände."
    )


if __name__ == "__main__":
    main()
