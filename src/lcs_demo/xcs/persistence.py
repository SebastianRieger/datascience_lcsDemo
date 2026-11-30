"""Population samt Config als JSON speichern und laden."""

import json
import math
from dataclasses import asdict, fields
from pathlib import Path
from typing import Any

from lcs_demo.xcs.agent import Learner
from lcs_demo.xcs.classifier import Classifier
from lcs_demo.xcs.config import Config

FORMAT_VERSION = 1


def save_population(
    path: Path,
    learner: Learner,
    config: Config,
    environment: dict[str, float] | None = None,
) -> None:
    """Format: format_version, config, environment, time, classifiers.

    environment hält die Einstellungen der Umgebung fest, mit denen trainiert wurde.
    """
    data = {
        "format_version": FORMAT_VERSION,
        "config": asdict(config),
        "environment": environment or {},
        "time": learner.time,
        "classifiers": [asdict(cl) for cl in learner.population],
    }
    path.write_text(json.dumps(data, indent=1), encoding="utf-8")


def _read(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("format_version") != FORMAT_VERSION:
        raise ValueError(f"Unbekannte Format-Version in {path}")
    return data


def _check(classifier: Classifier, config: Config, length: int) -> None:
    """Werte, mit denen XCS später abstürzen oder hängen würde, sind ein Fehler."""
    condition = classifier.condition
    if len(condition) != length or not condition or set(condition) - {"0", "1", "#"}:
        raise ValueError(f"Ungültige Bedingung: {condition!r}")
    for field in fields(Classifier):
        value = getattr(classifier, field.name)
        if field.name != "condition" and not (
            isinstance(value, int | float) and math.isfinite(value)
        ):
            raise ValueError(f"{field.name} ist keine endliche Zahl: {value!r}")
    # theta_mna ist hier die Zahl der Aktionen (beide Umgebungen haben zwei).
    if not (
        classifier.action in range(config.theta_mna)
        and classifier.numerosity >= 1
        and classifier.action_set_size > 0
        and classifier.fitness > 0
        and classifier.experience >= 0
        and classifier.error >= 0
    ):
        raise ValueError(f"Wert außerhalb des gültigen Bereichs: {classifier}")


def load_population(path: Path) -> tuple[Learner, Config]:
    """Lädt eine gespeicherte Population; unbekannte oder fehlerhafte Daten sind ein Fehler."""
    data = _read(path)
    try:
        config = Config(**data["config"])
        population = [Classifier(**entry) for entry in data["classifiers"]]
        time = int(data["time"])
        for classifier in population:
            _check(classifier, config, len(population[0].condition))
    except (KeyError, TypeError) as error:
        raise ValueError(f"Unvollständige oder fehlerhafte Daten in {path}: {error}") from error
    return Learner(population, time=time), config


def load_environment(path: Path) -> dict[str, float]:
    """Einstellungen der Umgebung beim Training (leer, wenn keine gespeichert wurden)."""
    environment: dict[str, float] = _read(path).get("environment", {})
    return environment
