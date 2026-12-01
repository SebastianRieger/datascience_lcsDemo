"""Training der Flappy-Varianten ohne Oberfläche.

Aufruf: uv run python scripts/train.py --variant B0 [--seeds 0 1 2 3 4] [--output results]
Alle Varianten sind im Plan zu Phase 2 vor der jeweiligen Messung festgelegt worden.
"""

import argparse
import csv
import shutil
import time
from collections.abc import Sequence
from dataclasses import asdict, astuple, fields
from pathlib import Path

from lcs_demo.env.flappy_config import FlappyConfig
from lcs_demo.training import EpisodeRow, EvalRow, TrainingSpec, is_stable, train
from lcs_demo.xcs.config import Config
from lcs_demo.xcs.persistence import save_population

TARGET_PIPES = 50  # Abnahmekriterium

VARIANTS: dict[str, TrainingSpec] = {
    "B0": TrainingSpec(Config(N=400), FlappyConfig()),
    "L1": TrainingSpec(Config(N=400, gamma=0.95), FlappyConfig()),
    "L2": TrainingSpec(Config(N=400, p_explr=0.1), FlappyConfig()),
    "L3": TrainingSpec(Config(N=400, gamma=0.95, p_explr=0.1), FlappyConfig()),
    "R1": TrainingSpec(Config(N=400), FlappyConfig(reward_survive=100.0)),
    # Zweite Runde
    "N1": TrainingSpec(Config(N=400), FlappyConfig(reward_in_gap=100.0)),
    "N2": TrainingSpec(Config(N=400), FlappyConfig(), alternate_explore=True),
    "N3": TrainingSpec(
        Config(N=400, p_hash=0.1, do_GA_subsumption=False, do_action_set_subsumption=False),
        FlappyConfig(),
    ),
    # Dritte Runde, jeweils auf Basis von N1
    "M1": TrainingSpec(Config(N=400, beta=0.05), FlappyConfig(reward_in_gap=100.0)),
    "M2": TrainingSpec(
        Config(N=400, p_hash=0.1, do_GA_subsumption=False, do_action_set_subsumption=False),
        FlappyConfig(reward_in_gap=100.0),
    ),
    "M3": TrainingSpec(
        Config(
            N=400,
            beta=0.05,
            p_hash=0.1,
            do_GA_subsumption=False,
            do_action_set_subsumption=False,
        ),
        FlappyConfig(reward_in_gap=100.0),
    ),
    # Vierte Runde, jeweils auf Basis von M1
    "S1": TrainingSpec(Config(N=400, beta=0.05, epsilon_0=50.0), FlappyConfig(reward_in_gap=100.0)),
    "S2": TrainingSpec(Config(N=400, beta=0.05, p_explr=0.1), FlappyConfig(reward_in_gap=100.0)),
    "S3": TrainingSpec(
        Config(N=400, beta=0.05), FlappyConfig(reward_in_gap=100.0), freeze_after=100_000
    ),
    "S4": TrainingSpec(
        Config(N=400, beta=0.05, p_explr=0.1),
        FlappyConfig(reward_in_gap=100.0),
        freeze_after=100_000,
    ),
    # Fünfte Runde: Explore-Rate, auf Basis von M1
    "E1": TrainingSpec(Config(N=400, beta=0.05, p_explr=0.05), FlappyConfig(reward_in_gap=100.0)),
    "E2": TrainingSpec(Config(N=400, beta=0.05, p_explr=0.02), FlappyConfig(reward_in_gap=100.0)),
    "V0": TrainingSpec(
        Config(
            N=400,
            beta=0.05,
            p_explr=0.1,
            p_hash=0.0,
            mu=0.0,
            chi=0.0,
            do_GA_subsumption=False,
            do_action_set_subsumption=False,
        ),
        FlappyConfig(reward_in_gap=100.0),
    ),
    # Sechste Runde: Mittelweg bei der Verallgemeinerung
    "H1": TrainingSpec(
        Config(
            N=400,
            beta=0.05,
            p_explr=0.1,
            p_hash=0.1,
            do_GA_subsumption=False,
            do_action_set_subsumption=False,
        ),
        FlappyConfig(reward_in_gap=100.0),
    ),
}


def write_csv(path: Path, row_type: type, rows: Sequence[EpisodeRow | EvalRow]) -> None:
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(field.name for field in fields(row_type))
        writer.writerows(astuple(row) for row in rows)


def export(run: Path, assets: Path) -> None:
    """Beste Population eines Laufs und die Bewertungskurve ihres Seeds nach assets/ kopieren.

    Auswahl wie vorab festgelegt: höchster Validierungsmittelwert, dann weniger Regeln.
    """
    with (run / "evaluations.csv").open(encoding="utf-8") as file:
        reader = csv.DictReader(file)
        header = list(reader.fieldnames or [])
        rows = list(reader)
    best = max(rows, key=lambda r: (float(r["mean_pipes"]), -int(r["macro_classifiers"])))
    assets.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(run / f"seed{best['seed']}_best.json", assets / "pretrained.json")
    with (assets / "training_curve.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, header, lineterminator="\n")
        writer.writeheader()
        writer.writerows(row for row in rows if row["seed"] == best["seed"])
    print(f"Exportiert: Seed {best['seed']}, Validierung {best['mean_pipes']} Rohre")


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", required=True, choices=VARIANTS)
    parser.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    parser.add_argument("--output", type=Path, default=Path("results"))
    parser.add_argument("--export", action="store_true", help="nur nach assets/ exportieren")
    args = parser.parse_args(argv)
    if args.export:
        export(args.output / args.variant, Path("assets"))
        return

    spec = VARIANTS[args.variant]
    output = args.output / args.variant
    output.mkdir(parents=True, exist_ok=True)
    episodes: list[EpisodeRow] = []
    evaluations: list[EvalRow] = []
    summary = [f"Variante {args.variant}, {spec.decisions} Entscheidungen je Seed"]
    reliable = 0
    stable_seeds = 0
    start = time.perf_counter()

    for seed in args.seeds:
        seed_start = time.perf_counter()
        result = train(seed, spec)
        episodes += result.episodes
        evaluations += result.evaluations
        save_population(
            output / f"seed{seed}_best.json",
            result.best_learner,
            spec.config,
            asdict(spec.flappy),
        )
        final = result.evaluations[-1]
        stable = sum(row.mean_pipes >= TARGET_PIPES for row in result.evaluations[-10:])
        reliable += final.mean_pipes >= TARGET_PIPES
        stable_seeds += is_stable(result.evaluations, TARGET_PIPES)
        line = (
            f"Seed {seed}: Ende {final.mean_pipes:.1f} Rohre, bester Stand "
            f"{result.best.mean_pipes:.1f} nach {result.best.decisions} Entscheidungen, "
            f"Makro-Classifier {final.macro_classifiers}, "
            f"letzte 10 Bewertungen >= {TARGET_PIPES}: {stable}, "
            f"Episoden {len(result.episodes)}, {time.perf_counter() - seed_start:.0f} s"
        )
        print(line, flush=True)
        summary.append(line)
        # nach jedem Seed schreiben, damit ein Abbruch nicht alles verliert
        write_csv(output / "episodes.csv", EpisodeRow, episodes)
        write_csv(output / "evaluations.csv", EvalRow, evaluations)

    summary.append(f"Seeds mit Endwert >= {TARGET_PIPES}: {reliable} von {len(args.seeds)}")
    summary.append(f"Stabile Seeds: {stable_seeds} von {len(args.seeds)}")
    summary.append(f"Laufzeit gesamt: {time.perf_counter() - start:.0f} s")
    print("\n".join(summary[-3:]))
    (output / "summary.txt").write_text("\n".join(summary) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
