# Phase 5: Oberfläche Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Die Demo (`uv run lcs-demo`) mit drei Modi, Regelpanel, Lernkurve, Vortragsmodus und Screenshots.

**Architecture:** Drei Schichten. `controller.py` hält den Zustand der Demo und reagiert auf
Kommandos, `view_model.py` macht aus einem `StepTrace` Anzeigedaten; beide ohne pygame und
ohne Fenster testbar. Nur die Zeichenmodule kennen pygame und rechnen nichts selbst.

**Tech Stack:** pygame-ce (neu), Python 3.12, uv, pytest.

**Spec:** `docs/superpowers/specs/2026-11-29-xcs-demo-design.md`, Aufbau und Farben:
`docs/gestaltung.md` (freigegeben am 30.11.).

## Global Constraints

- UI-Texte deutsch und gesammelt in `ui/texts.py`. Begriffe: Match Set, Action Set,
  Prediction Array, Covering, genetischer Algorithmus (GA), p, ε, F, num, Reward, Payoff.
- Mindestschrift 18 px bei 1280×720; sauber bei 1920×1080 (Schriften neu rendern, kein
  Hochskalieren von Bildern). Inter und JetBrains Mono aus `assets/fonts`.
- Farben nur aus `style.py`: Blau = gewählt, Orange = durch Reward geändert, sonst Grau/Schwarz.
- Keine Verläufe, Partikel, Wackeleffekte, Emojis. Kein matplotlib im Render-Loop.
- Zufall nur über übergebene Generatoren; jeder Modus und Vortragsschritt hat festen Seed.
- Die Oberfläche zeigt nur, was `xcs/` liefert.
- Test zuerst für alles ohne pygame. Commits mit Pfadangabe, Branch `phase-5-oberflaeche`.

## Review Focus

1. `assets/pretrained.json` fehlt oder ist defekt: deutsche Meldung, kein Traceback (Task 6).
2. Tasten im falschen Zusammenhang (Leertaste auf der Fazit-Folie, Pfeile außerhalb des
   Vortragsmodus): keine Wirkung, kein Absturz (Task 4).
3. Blättern über das Ende des Match Sets hinaus bleibt stehen (Task 2).
4. [T] während des Trainings bricht ab; Moduswechsel lässt es laufen; [R] bricht ab (Task 4).
5. Anderes Seitenverhältnis im Vollbild: Ränder statt Verzerrung oder abgeschnittenem Text (Task 5).

## Entscheidungen, die über die Skizze hinausgehen

- **Schrittmodus zeigt zusammengehörige Dinge:** Das Spielfeld zeigt den Zustand, zu dem das
  Panel gehört (vor der Ausführung der Aktion). Deshalb keine Animation je Schritt.
- **Update-Zeile mit Formel:** „P = r + γ · max PA = 100 + 0,71 · 304,7 = 316,3“.
- **Vorbereitete Population** (Taste [P], Vortragsschritt 2): aus der gespeicherten
  Population erzeugt; alle Regeln einer Aktion, die zum Startzustand passen, sind entfernt
  (löst Covering aus), GA-Zeitstempel auf 0 (löst GA aus). Das Panel nennt sie „vorbereitet“.
- **[T]** trainiert in Zeitscheiben im selben Thread (höchstens 8 ms je Bild), damit nichts
  nebenläufig ist. Die Bewertung für die Live-Kurve ist auf 20 Rohre und 3 Seeds begrenzt.
- **Neue Tasten** gegenüber dem Auftrag: [M] Match Set aufklappen, ↑/↓ blättern, [P]
  vorbereitete Population, [Esc] Überlagerung schließen bzw. beenden.

## Dateien

```
src/lcs_demo/ui/{__init__,texts,view_model,scenarios,controller,canvas,playfield,panel,
                 curve,screens,app}.py
scripts/screenshots.py
tests/test_{view_model,scenarios,controller,rendering}.py
```

---

### Task 1: Ergänzungen im Kern

**Files:** Modify `xcs/agent.py`, `xcs/trace.py`, `training.py`; Test `tests/test_agent.py`,
`tests/test_training.py`

**Interfaces (Produces):**
- `SetUpdate` zusätzlich: `reward: float` (r, aus dem P gebildet wurde),
  `subsumed: list[str]` (Bedingungen, die in diesem Update entfernt wurden)
- `finish_episode(learner: Learner, env: Environment) -> None` (previous = None, reset)
- `act(population, situation: str, num_actions: int, config, rng, explore: bool) -> StepTrace`
  (nur anwenden: kein Lernen, kein Covering; ohne passende Regel Aktion 0)
- `Trainer(seed: int, spec: TrainingSpec)` mit `advance(decisions: int) -> None`,
  `decisions_done: int`, `finished: bool`, `learner: Learner`, `evaluations: list[EvalRow]`,
  `result() -> TrainingResult`; `train()` benutzt ihn

- [ ] **Step 1: Tests:** `test_update_records_reward` (previous: 0.0, current: 1000.0 im
  Skript-Beispiel); `test_update_lists_subsumed_rules`; `test_finish_episode`;
  `test_act_does_not_learn`; `test_act_without_match_does_not_jump`;
  `test_trainer_in_slices_equals_train` (advance(300) mehrfach = `train` mit gleichem Seed:
  gleiche `episodes` und `evaluations`).
- [ ] **Step 2:** rot. **Step 3:** implementieren; `train` und `training` nutzen `finish_episode`.
- [ ] **Step 4:** `uv run pytest` einschließlich Abnahmen grün.
- [ ] **Step 5:** `uv run python scripts/train.py --variant M1 --seeds 42 --output results/check`
  und mit `assets/pretrained.json` vergleichen: identische Classifier (der Umbau ändert nichts).
- [ ] **Step 6:** Commit `refactor: Trainer, Anwenden ohne Lernen, vollständigeres Protokoll`.

### Task 2: Anzeigedaten und Texte

**Files:** Create `ui/__init__.py`, `ui/texts.py`, `ui/view_model.py`; Test `tests/test_view_model.py`

**Interfaces (Produces):** dataclasses `RuleRow(condition, text, prediction, error, fitness,
numerosity, covered: bool)`, `RestRow(count, prediction, fitness, numerosity)`,
`ActionBlock(action, chosen: bool, rows: list[RuleRow], rest: RestRow | None)`,
`ChangeRow(condition, before: Classifier, after: Classifier, subsumed: bool)`,
`UpdateView(title: str, formula: str, rows: list[ChangeRow], total: int)`
- `match_blocks(trace, top: int | None = 3) -> list[ActionBlock]` (Aktion „springen“ zuerst,
  nach Fitness sortiert; `top=None`: alle)
- `update_views(trace, gamma: float) -> list[UpdateView]` (Zeilen nach |Δp| absteigend)
- `event_lines(trace) -> list[str]`
- `scroll_window(rows: int, offset: int, height: int) -> int` (gültiger Offset)
- `number(value: float, digits: int = 0) -> str` (Dezimalkomma)

- [ ] **Step 1: Tests:** `test_rest_row_keeps_prediction_array_reproducible` (aus Zeilen und
  Sammelzeile fitnessgewichtet = `trace.prediction_array`); `test_covered_rules_are_marked`;
  `test_formula_for_previous_set` (`"P = r + γ · max PA = 0 + 0,71 · 500,0 = 355,0"`);
  `test_formula_for_final_step` (`"P = r = 1000,0"`); `test_event_lines_for_ga_and_covering`;
  `test_scroll_is_clamped`; `test_number_uses_comma`.
- [ ] **Step 2–4:** rot, implementieren, grün. **Step 5:** Commit.

### Task 3: Szenarien

**Files:** Create `ui/scenarios.py`; Test `tests/test_scenarios.py`

**Interfaces (Produces):** `DEMO_SEED = 42`;
`@dataclass Session(learner, config, env: FlappyEnv, rng)`;
`stored_session(population_file: Path, seed: int = DEMO_SEED) -> Session`;
`prepared_session(population_file: Path) -> Session`

- [ ] **Step 1: Tests:** `test_stored_session_is_reproducible`;
  `test_prepared_session_shows_covering_ga_and_update` (Schritt 1: `covered` nicht leer;
  bis Schritt 2: `ga_events` und `updates` nicht leer; im Schritt 1 unterscheiden sich die
  beiden Werte des Prediction Arrays um mehr als 50);
  `test_prepared_session_does_not_change_the_file`;
  `test_demo_seed_agent_flies_far` (Seed 42, ohne Lernen: mindestens 50 Rohre);
  `test_demo_seed_random_agent_falls` (0 Rohre).
- [ ] **Step 2–4:** rot, implementieren, grün. Wird eine Bedingung mit Seed 42 nicht erfüllt,
  den nächsten passenden Seed nehmen und im Bericht nennen. **Step 5:** Commit.

### Task 4: Steuerung

**Files:** Create `ui/controller.py`; Test `tests/test_controller.py`

**Interfaces (Produces):**
- `Mode(RANDOM, STEP, TRAINED)`, `Screen(MAIN, HELP, RULES, SUMMARY)`
- `Command`: `MODE_RANDOM, MODE_STEP, MODE_TRAINED, STEP, PRESENTATION, NEXT, BACK, RESET,
  FASTER, SLOWER, TOGGLE_EXPLORE, TRAIN, SAVE, HELP, RULES, EXPAND, UP, DOWN, PREPARED, CLOSE`
- `Demo(population_file: Path, curve_file: Path, save_dir: Path)` mit `handle(command)`,
  `tick()` (ein Bild: Physik bzw. Trainingsscheibe) und lesbaren Feldern `mode`, `screen`,
  `trace`, `snapshot` (Vogel und Rohre für das Spielfeld), `speed`, `explore`, `expanded`,
  `scroll`, `presentation_step: int | None`, `trainer`, `message`, `pipes`, `crashes`
- Tempo-Stufen 0.25, 0.5, 1, 2, 4, 8 Physik-Frames je Bild; Leertaste pausiert in Modus 1 und 3.
- Vortragsschritte: 1 Zufallsagent, 2 Schrittmodus vorbereitet, 3 trainierter Agent,
  4 Regeln, 5 Fazit.

- [ ] **Step 1: Tests:** `test_modes_switch`; `test_space_makes_exactly_one_learning_step`
  (`learner.time` +1, Snapshot passt zu `trace.situation`);
  `test_trained_mode_does_not_learn`; `test_presentation_steps_start_identically`
  (vor und zurück: gleicher Zustand und gleiche Population);
  `test_arrows_outside_presentation_do_nothing`; `test_space_on_summary_does_nothing`;
  `test_speed_is_limited`; `test_training_toggles_and_survives_mode_change`;
  `test_reset_cancels_training`; `test_save_writes_loadable_json`;
  `test_crash_restarts_episode`.
- [ ] **Step 2–4:** rot, implementieren, grün. **Step 5:** Commit.

### Task 5: Zeichnen: Leinwand, Spielfeld, Panel, Kurve

**Files:** Create `ui/canvas.py`, `ui/playfield.py`, `ui/panel.py`, `ui/curve.py`;
Modify `style.py` (`CHOSEN_TINT = "#dce8f7"`, `PIPE = "#cfcfcf"`); Test `tests/test_rendering.py`

**Interfaces (Produces):**
- `Canvas(surface)`: logisches Maß 1280×720, `scale`, `offset` (Ränder); `text(x, y, text,
  font="sans"|"bold"|"mono", size=18, color, anchor="topleft", max_width=None)`,
  `rect(...)`, `line(...)`, `circle(...)`; `texts: list[tuple[str, pygame.Rect]]` je Bild;
  gerenderte Texte werden zwischengespeichert
- `draw_playfield(canvas, snapshot, flappy)`, `draw_panel(canvas, demo)`,
  `draw_curve(canvas, points, marker, caption)`

- [ ] **Step 1: Tests** (SDL-Treiber `dummy`): je Modus und für beide Größen
  `test_no_text_leaves_the_screen`, `test_no_texts_overlap`,
  `test_smallest_font_is_18_logical_pixels`;
  `test_letterbox_for_other_aspect_ratio` (1920×1200: Offset y > 0, Maßstab 1.5).
- [ ] **Step 2–4:** rot, implementieren nach `docs/gestaltung.md`, grün.
- [ ] **Step 5:** Commit.

### Task 6: Weitere Bildschirme und Start

**Files:** Create `ui/screens.py`, `ui/app.py`; Modify `pyproject.toml` (`pygame-ce`,
`[project.scripts] lcs-demo = "lcs_demo.ui.app:main"`)

- Hilfe (alle Tasten), „Gelernte Regeln“ (3 Regeln, gerechnetes Beispiel, [M] alle 20),
  Fazit (Gegenüberstellung aus `docs/gestaltung.md`), Fortschrittspunkte.
- `app.main(argv)`: `--size 1280x720|1920x1080`, [F] Vollbild, 60 fps.

- [ ] **Step 1: Tests:** Überlappungs- und Randtests für HELP, RULES, SUMMARY;
  `test_missing_population_gives_german_message` (Rückgabewert 1, Text enthält
  „nicht gefunden“); `test_every_key_is_listed_in_help`;
  `test_featured_rules_exist_in_the_stored_population`.
- [ ] **Step 2–4:** rot, implementieren, grün.
- [ ] **Step 5:** `uv run lcs-demo` starten; Start ohne Fehler belegen (mit `dummy`-Treiber
  einige Bilder rechnen) und Frame-Zeit grob messen.
- [ ] **Step 6:** Commit `feat(ui): lauffähige Demo`.

### Task 7: Screenshots

**Files:** Create `scripts/screenshots.py`, `docs/screenshots/`

- Alle Modi und alle 5 Vortragsschritte in 1280×720 und 1920×1080 als PNG, dazu je eines für
  Person 1 (Spielfeld mit Sensoren) und Person 2 (Match Set und Action Set markiert).

- [ ] **Step 1:** Skript schreiben und ausführen. **Step 2:** **jedes Bild ansehen** und
  Lesbarkeit, Überlappungen, abgeschnittenen Text prüfen; Befunde per Test beheben.
- [ ] **Step 3:** Commit.
- [ ] **Step 4:** `superpowers:verification-before-completion`:
  `uv run pytest; uv run ruff check .; uv run mypy src tests scripts`.
- [ ] **Step 5:** Phasenbericht (Belege, Screenshots, Abweichungen, Skills), auf OK warten.
  Das Code-Review folgt in Phase 6.
