"""Population samt Config als JSON speichern und laden."""

import json
from dataclasses import asdict
from pathlib import Path

from lcs_demo.xcs.agent import Learner
from lcs_demo.xcs.classifier import Classifier
from lcs_demo.xcs.config import Config

FORMAT_VERSION = 1


def save_population(path: Path, learner: Learner, config: Config) -> None:
    """Format: format_version, config, time, classifiers."""
    data = {
        "format_version": FORMAT_VERSION,
        "config": asdict(config),
        "time": learner.time,
        "classifiers": [asdict(cl) for cl in learner.population],
    }
    path.write_text(json.dumps(data, indent=1), encoding="utf-8")


def load_population(path: Path) -> tuple[Learner, Config]:
    """Lädt eine gespeicherte Population; unbekannte oder fehlerhafte Daten sind ein Fehler."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("format_version") != FORMAT_VERSION:
        raise ValueError(f"Unbekannte Format-Version: {data.get('format_version')!r}")
    population = [Classifier(**entry) for entry in data["classifiers"]]
    for cl in population:
        if not cl.condition or set(cl.condition) - {"0", "1", "#"}:
            raise ValueError(f"Ungültige Bedingung: {cl.condition!r}")
    return Learner(population, time=data["time"]), Config(**data["config"])
