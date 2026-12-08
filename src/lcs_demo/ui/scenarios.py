"""Reproduzierbare Startzustände der Demo."""

from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

from lcs_demo.env.flappy import FlappyEnv
from lcs_demo.training import load_flappy_config
from lcs_demo.xcs.agent import Learner
from lcs_demo.xcs.config import Config
from lcs_demo.xcs.matching import does_match
from lcs_demo.xcs.persistence import load_population

DEMO_SEED = 42
# Erster Seed ab 42, bei dem die vorbereitete Szene Covering, Update, GA und einen
# Unterschied von mehr als 50 im Prediction Array zeigt.
PREPARED_SEED = 43
JUMP = 1
# Explore-Rate beim Lernen in der Demo ([E], [T]). Gemessen in der fünften Runde, siehe
# docs/ergebnisse-phase2.md. Der gespeicherte Stand wurde noch mit 0,5 trainiert.
DEMO_P_EXPLR = 0.1


@dataclass
class Session:
    """Alles, was ein Modus zum Laufen braucht."""

    learner: Learner
    config: Config
    env: FlappyEnv
    rng: np.random.Generator


def stored_session(population_file: Path, seed: int = DEMO_SEED) -> Session:
    """Die gespeicherte Population in ihrer Umgebung, mit festem Seed."""
    learner, config = load_population(population_file)
    config = replace(config, p_explr=DEMO_P_EXPLR)
    rng = np.random.default_rng(seed)
    return Session(learner, config, FlappyEnv(rng, load_flappy_config(population_file)), rng)


def prepared_session(population_file: Path) -> Session:
    """Für den Schrittmodus vorbereitet, damit Covering und GA sichtbar werden.

    Aus der gespeicherten Population werden alle Regeln entfernt, die im Startzustand
    „springen“ vorschlagen (also fehlt eine Aktion: Covering). Die GA-Zeitstempel stehen auf
    0 (also ist der GA beim ersten Update fällig). Diese Population ist nicht gelernt.
    """
    session = stored_session(population_file, PREPARED_SEED)
    start = session.env.observe()
    session.learner.population = [
        cl
        for cl in session.learner.population
        if not (cl.action == JUMP and does_match(cl, start))
    ]
    for cl in session.learner.population:
        cl.time_stamp = 0
    return session
