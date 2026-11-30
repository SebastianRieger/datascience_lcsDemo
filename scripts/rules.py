"""Die gelernten Regeln einer gespeicherten Population als Text.

Aufruf: uv run python scripts/rules.py [pfad] [--survive 100]
"""

import argparse
import sys
from pathlib import Path

from lcs_demo.env.flappy_config import FlappyConfig
from lcs_demo.rules import agreement, compact_rules, rule_to_text, visited_states
from lcs_demo.training import VALIDATION_SEEDS
from lcs_demo.xcs.persistence import load_population


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("population", nargs="?", default="assets/pretrained.json")
    parser.add_argument("--top", type=int, default=8)
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    learner, config = load_population(Path(args.population))
    visits = visited_states(learner.population, FlappyConfig(), VALIDATION_SEEDS)
    rules = compact_rules(learner.population, visits, config, args.top)
    for cl in rules:
        print(
            f"{cl.condition}  {rule_to_text(cl):70s} "
            f"p={cl.prediction:7.1f} eps={cl.error:6.1f} F={cl.fitness:.2f} "
            f"num={cl.numerosity:3d} exp={cl.experience}"
        )
    print(
        f"{len(rules)} von {len(learner.population)} Makro-Classifiern; Übereinstimmung mit "
        f"der ganzen Population: {agreement(rules, learner.population, visits):.1%}"
    )


if __name__ == "__main__":
    main()
