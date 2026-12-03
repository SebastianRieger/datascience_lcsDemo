"""Zustand der Demo und Reaktion auf Kommandos. Ohne pygame."""

import csv
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass, replace
from enum import Enum, auto
from pathlib import Path

from lcs_demo.training import (
    VALIDATION_SEEDS,
    Trainer,
    TrainingSpec,
    load_flappy_config,
)
from lcs_demo.ui import texts
from lcs_demo.ui.scenarios import (
    DEMO_SEED,
    PREPARED_SEED,
    Session,
    prepared_session,
    stored_session,
)
from lcs_demo.ui.view_model import RulesView, rules_view, scroll_window
from lcs_demo.xcs.agent import Learner, act, finish_episode, run_step
from lcs_demo.xcs.persistence import load_population, save_population
from lcs_demo.xcs.trace import StepTrace

SPEEDS = (0.25, 0.5, 1, 2, 4, 8)  # Physik-Frames je Bild
EXPANDED_ROWS = 14  # sichtbare Zeilen der aufgeklappten Liste
CRASH_PAUSE = 45  # Bilder, die ein Absturz stehen bleibt
TRAINING_TIME = 0.008  # Sekunden je Bild für das Training im Hintergrund
TRAINING_CHUNK = 20  # Entscheidungen zwischen zwei Zeitprüfungen
LIVE_PIPE_CAP = 20  # Bewertungsgrenze der Live-Kurve
PRESENTATION_STEPS = 7
BITS_STATE = "110101"  # Beispiel für die Erklärung
BITS_SEARCH_FRAMES = 2000


class Mode(Enum):
    RANDOM = auto()
    STEP = auto()
    TRAINED = auto()


class Screen(Enum):
    MAIN = auto()
    HELP = auto()
    RULES = auto()
    SUMMARY = auto()
    BITS = auto()
    PARAMETERS = auto()
    WHY = auto()  # nur im Vortragsmodus: warum der Agent nicht stabil lernt


class Command(Enum):
    MODE_RANDOM = auto()
    MODE_STEP = auto()
    MODE_TRAINED = auto()
    SPACE = auto()
    PRESENTATION = auto()
    NEXT = auto()
    BACK = auto()
    RESET = auto()
    FASTER = auto()
    SLOWER = auto()
    TOGGLE_EXPLORE = auto()
    TRAIN = auto()
    SAVE = auto()
    HELP = auto()
    RULES = auto()
    EXPAND = auto()
    UP = auto()
    DOWN = auto()
    PREPARED = auto()
    CLOSE = auto()
    BITS = auto()
    PARAMETERS = auto()


@dataclass(frozen=True)
class Snapshot:
    """Was das Spielfeld zeichnet."""

    bird_y: float
    bird_velocity: float
    pipes: tuple[tuple[float, float], ...]  # (Vorderkante, Lückenmitte)
    crashed: bool


class Demo:
    def __init__(self, population_file: Path, curve_file: Path, save_dir: Path) -> None:
        self.population_file = population_file
        self.save_dir = save_dir
        self.flappy = load_flappy_config(population_file)
        self.stored = stored_session(population_file).learner  # unverändert behalten
        self.trained_p_explr = load_population(population_file)[1].p_explr
        with curve_file.open(encoding="utf-8") as file:
            self.stored_curve = [
                (int(row["decisions"]), float(row["mean_pipes"])) for row in csv.DictReader(file)
            ]
        self.screen = Screen.MAIN
        self.mode = Mode.RANDOM
        self.prepared = False
        self.presentation_step: int | None = None
        self.trainer: Trainer | None = None
        self.trained: Learner | None = None  # Ergebnis von [T], bis zum Reset
        self.training_decisions = 200_000
        self.training_eval_every = 10_000
        self.quit = False
        self.message = ""
        self._rules: RulesView | None = None
        self._speed = SPEEDS.index(1)
        self.explore = False
        self.expanded = False
        self.scroll = 0
        self._start(Mode.RANDOM)

    # ---------------------------------------------------------------- Zustand

    @property
    def speed(self) -> float:
        return SPEEDS[self._speed]

    def _start(self, mode: Mode) -> None:
        """Modus von vorn beginnen: feste Seeds, also jedes Mal derselbe Ablauf."""
        self.mode = mode
        self.screen = Screen.MAIN
        prepared = mode is Mode.STEP and self.prepared
        self.seed = PREPARED_SEED if prepared else DEMO_SEED
        make = prepared_session if prepared else stored_session
        self.session: Session = make(self.population_file)
        if self.trained is not None and not prepared:
            self.session.learner = Learner(
                [cl.copy() for cl in self.trained.population], self.trained.time
            )
        self.trace: StepTrace | None = None
        self.step_count = 0
        self.stage = 0  # Schrittmodus: wie viel der letzten Entscheidung sichtbar ist
        self.paused = False
        self.expanded = False
        self.scroll = 0
        self.crashes = 0
        self.pipes = 0
        self.last_action: int | None = None
        self.last_reward: float | None = None
        self._budget = 0.0
        self._frame = 0  # Frame innerhalb der laufenden Entscheidung
        self._passed = 0
        self._crash_wait = 0
        self.snapshot = self._take_snapshot()

    def _take_snapshot(self) -> Snapshot:
        env = self.session.env
        return Snapshot(
            env.bird_y,
            env.bird_velocity,
            tuple((pipe.x, pipe.gap_center) for pipe in env.pipes),
            env.crashed,
        )

    # --------------------------------------------------------------- Ablauf

    def tick(self) -> None:
        """Ein Bild: Training im Hintergrund und, außer im Schrittmodus, die Physik."""
        self._train_slice()
        running = self.mode is not Mode.STEP and self.screen is Screen.MAIN and not self.paused
        if not running:
            return
        self._budget += self.speed
        while self._budget >= 1:
            self._budget -= 1
            self._advance_frame()
        self.snapshot = self._take_snapshot()

    def _advance_frame(self) -> None:
        env = self.session.env
        if env.crashed or env.truncated:
            self._crash_wait += 1
            if self._crash_wait >= CRASH_PAUSE:
                finish_episode(self.session.learner, env)
                self._crash_wait = self._frame = self._passed = 0
                self.pipes = 0
            return
        flap = False
        if self._frame == 0:
            self.last_action = self._choose()
            flap = self.last_action == 1
        self._passed += env.step_frame(flap)
        self._frame += 1
        self.pipes = env.pipes_passed
        if env.crashed:
            self.crashes += 1
        if env.crashed or self._frame == env.config.decision_interval:
            self.last_reward = env.reward(self._passed)
            self._frame = self._passed = 0

    def _choose(self) -> int:
        """Aktion zu Beginn einer Entscheidung. Hier wird nie gelernt."""
        if self.mode is Mode.RANDOM:
            return int(self.session.rng.integers(0, 2))
        env = self.session.env
        self.trace = act(
            self.session.learner.population,
            env.observe(),
            env.num_actions,
            self.session.config,
            self.session.rng,
            self.explore,
        )
        self.step_count += 1
        return self.trace.action

    def _learning_step(self) -> None:
        session = self.session
        # Spielfeld und Panel zeigen denselben Zeitpunkt: den vor der Aktion.
        self.snapshot = self._take_snapshot()
        self.trace = run_step(
            session.learner, session.env, session.config, session.rng, explore=self.explore
        )
        self.step_count += 1
        self.scroll = 0
        self.last_action, self.last_reward = self.trace.action, self.trace.reward
        self.message = ""
        if session.env.crashed:
            self.crashes += 1
            self.message = texts.CRASHED
        if session.env.crashed or session.env.truncated:
            finish_episode(session.learner, session.env)
        self.pipes = session.env.pipes_passed

    def _train_slice(self) -> None:
        if self.trainer is None:
            return
        stop = time.perf_counter() + TRAINING_TIME
        while not self.trainer.finished and time.perf_counter() < stop:
            self.trainer.advance(TRAINING_CHUNK)
        if self.trainer.finished:
            self.trained = self.trainer.result().best_learner
            self.trainer = None
            self._rules = None
            self._start(self.mode)
            self.message = texts.TRAINING_DONE

    # ------------------------------------------------------------- Kommandos

    def handle(self, command: Command) -> None:
        actions: dict[Command, Callable[[], object]] = {
            Command.MODE_RANDOM: lambda: self._start(Mode.RANDOM),
            Command.MODE_STEP: lambda: self._start(Mode.STEP),
            Command.MODE_TRAINED: lambda: self._start(Mode.TRAINED),
            Command.SPACE: self._space,
            Command.PRESENTATION: self._toggle_presentation,
            Command.NEXT: lambda: self._move_presentation(1),
            Command.BACK: lambda: self._move_presentation(-1),
            Command.RESET: self._reset,
            Command.FASTER: lambda: self._change_speed(1),
            Command.SLOWER: lambda: self._change_speed(-1),
            Command.TOGGLE_EXPLORE: self._toggle_explore,
            Command.TRAIN: self._toggle_training,
            Command.SAVE: self._save,
            Command.HELP: lambda: self._toggle_screen(Screen.HELP),
            Command.RULES: lambda: self._toggle_screen(Screen.RULES),
            Command.EXPAND: self._toggle_expanded,
            Command.UP: lambda: self._scroll_by(-1),
            Command.DOWN: lambda: self._scroll_by(1),
            Command.PREPARED: self._toggle_prepared,
            Command.CLOSE: self._close,
            Command.BITS: lambda: self._toggle_screen(Screen.BITS),
            Command.PARAMETERS: lambda: self._toggle_screen(Screen.PARAMETERS),
        }
        actions[command]()

    def _space(self) -> None:
        if self.screen is not Screen.MAIN:
            return
        if self.mode is Mode.STEP:
            self._next_stage()
        else:
            self.paused = not self.paused

    @property
    def last_stage(self) -> int:
        """Stufe 5 gibt es nur, wenn GA oder Subsumption etwas getan haben."""
        trace = self.trace
        evolved = trace is not None and bool(
            trace.ga_events or any(update.subsumed for update in trace.updates)
        )
        return 5 if evolved else 4

    def _next_stage(self) -> None:
        """1 Zustand, 2 Match Set, 3 Aktion, 4 Reward und Update, 5 GA.

        Gelernt wird beim Übergang zu Stufe 1; danach wird nur aufgedeckt.
        """
        if self.trace is None or self.stage >= self.last_stage:
            self._learning_step()
            self.stage = 1
        else:
            self.stage += 1
        self.expanded = False  # sonst bliebe die neue Stufe verdeckt

    def _toggle_presentation(self) -> None:
        if self.presentation_step is None:
            self.presentation_step = 1
            self._apply_presentation_step()
        else:
            self.presentation_step = None

    def _move_presentation(self, offset: int) -> None:
        if self.presentation_step is None:
            return
        target = min(PRESENTATION_STEPS, max(1, self.presentation_step + offset))
        if target != self.presentation_step:
            self.presentation_step = target
            self._apply_presentation_step()

    def _apply_presentation_step(self) -> None:
        """Jeder Schritt beginnt im selben Zustand, unabhängig von dem, was vorher war."""
        self.trainer = None
        if self.trained is not None:
            self.trained = None
            self._rules = None
        self.message = ""
        self.explore = False
        self._speed = SPEEDS.index(1)
        step = self.presentation_step
        self.prepared = step == 3
        self._start({1: Mode.RANDOM, 3: Mode.STEP}.get(step or 1, Mode.TRAINED))
        if step == 2:
            self._fly_to(BITS_STATE)
            self.screen = Screen.BITS
        elif step == 5:
            self.screen = Screen.WHY
        elif step == 6:
            self.screen = Screen.RULES
        elif step == 7:
            self.screen = Screen.SUMMARY

    def _fly_to(self, state: str) -> None:
        """Den trainierten Agenten ohne Anzeige bis zu diesem Zustand fliegen lassen."""
        for _ in range(BITS_SEARCH_FRAMES):
            if self.session.env.observe() == state:
                break
            self._advance_frame()
        self.snapshot = self._take_snapshot()

    def _reset(self) -> None:
        self.trainer = None
        self.trained = None
        self._rules = None
        self.message = ""
        if self.presentation_step is None:
            self._start(self.mode)
        else:
            self._apply_presentation_step()

    def _change_speed(self, offset: int) -> None:
        self._speed = min(len(SPEEDS) - 1, max(0, self._speed + offset))

    def _toggle_explore(self) -> None:
        self.explore = not self.explore

    def _toggle_prepared(self) -> None:
        self.prepared = not self.prepared
        self._start(Mode.STEP)

    def _toggle_training(self) -> None:
        if self.trainer is not None:
            self.trainer = None
            return
        spec = TrainingSpec(
            self.session.config,
            replace(self.flappy, max_pipes=LIVE_PIPE_CAP),
            decisions=self.training_decisions,
            eval_every=self.training_eval_every,
            eval_seeds=VALIDATION_SEEDS[:3],
        )
        self.trainer = Trainer(DEMO_SEED, spec)
        self.message = ""

    def _save(self) -> None:
        self.save_dir.mkdir(parents=True, exist_ok=True)
        index = 1
        while (path := self.save_dir / f"population_{index:03d}.json").exists():
            index += 1
        save_population(path, self.session.learner, self.session.config, asdict(self.flappy))
        self.message = texts.SAVED.format(path=path.name)

    def _toggle_screen(self, screen: Screen) -> None:
        self.screen = Screen.MAIN if self.screen is screen else screen
        self.expanded = False
        self.scroll = 0

    def _close(self) -> None:
        if self.screen is Screen.MAIN:
            self.quit = True
        else:
            self.screen = Screen.MAIN

    def _toggle_expanded(self) -> None:
        self.expanded = not self.expanded
        self.scroll = 0

    def _scroll_by(self, offset: int) -> None:
        if not self.expanded:
            return
        if self.screen is Screen.RULES:
            rows = len(self.rules_view().rules)
        else:
            rows = len(self.trace.match_set) + 2 if self.trace else 0  # +2 Überschriften
        self.scroll = scroll_window(rows, self.scroll + offset, EXPANDED_ROWS)

    # ---------------------------------------------------------------- Regeln

    def rules_view(self) -> RulesView:
        """Kompaktierte Regeln der aktuellen Population; einmal berechnet und gemerkt."""
        if self._rules is None:
            learner = self.trained or self.stored
            self._rules = rules_view(learner.population, self.flappy, VALIDATION_SEEDS)
        return self._rules
