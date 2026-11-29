# Phase 1: XCS-Kern Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** XCS nach Butz & Wilson, testgetrieben, mit bestandener Abnahme am 6-Bit-Multiplexer.

**Architecture:** Jede Prozedur des Papers ist eine gleichnamige Funktion auf einer
`list[Classifier]`. `run_step` bildet eine Iteration von RUN EXPERIMENT ab und liefert ein
Protokoll (`StepTrace`), das später die Oberfläche anzeigt.

**Tech Stack:** Python 3.12, uv, numpy, pytest, ruff, mypy.

**Spec:** `docs/superpowers/specs/2026-11-29-xcs-demo-design.md`

## Global Constraints

- Laufzeitabhängigkeiten nur pygame-ce, numpy, matplotlib, pytest. Phase 1 braucht numpy.
  Entwicklung: ruff, mypy.
- Zufall nur über übergebenen `numpy.random.Generator`. Kein `random`, kein `np.random.<legacy>`.
- Typannotationen überall; `mypy --strict` und ruff fehlerfrei.
- Code und Bezeichner englisch. `xcs/` ohne pygame.
- Startwerte: beta=0.2, alpha=0.1, epsilon_0=10, nu=5, gamma=0.71, theta_GA=25, chi=0.8,
  mu=0.04, theta_del=20, delta=0.1, theta_sub=20, p_hash=0.33.
- Jede Paper-Funktion hat einen Docstring mit Abschnittsnummer aus `docs/paper-notes.md`.
- Test zuerst, rot sehen, dann implementieren.
- Commits immer mit Pfadangabe (`git commit -- <pfade>`): im Index liegen fremde
  `.idea`-Dateien, die nicht mitcommittet werden dürfen. Commit-Nachrichten enden mit
  `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.

## Review Focus

1. Gelöschte oder subsumierte Classifier stehen noch im gemerkten Action Set: Sie dürfen
   nicht mehr aktualisiert werden und nicht in die GA-Auswahl kommen (Test in Task 10).
2. `N` kleiner als die Zahl der Aktionen, oder `theta_mna` größer als sie: klarer Fehler
   statt Endlosschleife aus Covering und Deletion (Tasks 3 und 5).
3. Zustand mit falscher Länge: `ValueError`, kein stilles Teil-Matching (Task 3).
4. JSON mit unbekannter Format-Version oder ungültiger Bedingung: `ValueError` (Task 11).
5. Exploit ohne passende Regel: `None`, Population unverändert (Task 10).

## Dateien

```
pyproject.toml, .gitignore
docs/paper-notes.md
src/lcs_demo/__init__.py
src/lcs_demo/xcs/{__init__,config,classifier,matching,population,covering,prediction,
                  subsumption,update,ga,trace,agent,persistence}.py
src/lcs_demo/env/{__init__,base,multiplexer}.py
scripts/multiplexer.py
tests/test_<modul>.py, tests/helpers.py, tests/test_acceptance_multiplexer.py
```

`tests/helpers.py` enthält `make_classifier(condition="###", action=0, **felder) -> Classifier`
mit den Vorgaben prediction=0, error=0, fitness=0.5, experience=0, time_stamp=0,
action_set_size=1, numerosity=1.

---

### Task 1: Projektgerüst

**Files:** Create `pyproject.toml`, `.gitignore`, die `__init__.py`-Dateien, `tests/test_package.py`

- [ ] **Step 1:** `winget install --id astral-sh.uv -e`; neue Shell; `uv --version` gibt eine Version aus.
- [ ] **Step 2:** `pyproject.toml`: `requires-python = ">=3.12,<3.13"`, Dependency `numpy`,
  Dev-Gruppe `pytest`, `ruff`, `mypy`; src-Layout, Paket `lcs_demo`. mypy `strict = true`.
  ruff `select = ["E","F","I","B","UP","NPY","TID"]`, `line-length = 100`,
  banned-api für `random`. pytest-Marker `acceptance`.
  Der Startbefehl `lcs-demo` kommt erst in Phase 5.
- [ ] **Step 3:** `.gitignore`: `.venv/`, `__pycache__/`, `results/`, `docs/*.pdf`
  (das Paper ist urheberrechtlich geschützt und wird nicht committet).
- [ ] **Step 4:** Test `test_import`: `import lcs_demo.xcs, lcs_demo.env`.
- [ ] **Step 5:** `uv sync; uv run pytest; uv run ruff check .; uv run mypy src` → alles grün.
- [ ] **Step 6:** Commit `chore: Projektgerüst` (inklusive `uv.lock`, `.claude/skills`, `skills-lock.json`).

### Task 2: Abgleich mit dem Paper (Sperre für Task 3 bis 12)

**Files:** Create `docs/paper-notes.md`

Der Auftraggeber legt das PDF unter `docs/` ab (Springer-Zugang der Hochschule,
DOI 10.1007/3-540-44640-0_15). Die Werte in diesem Plan stammen aus dem Gedächtnis.

- [ ] **Step 1:** PDF lesen. In `docs/paper-notes.md` verwendete Fassung und je Funktion die
  Abschnittsnummer notieren.
- [ ] **Step 2:** Jeden Punkt bestätigen oder korrigieren, mit Fundstelle:

| Nr. | Annahme dieses Plans |
|---|---|
| V1 | UPDATE SET: erst p, dann ε (ε nutzt das neue p) |
| V2 | GA-Kinder: p, ε, F = Elternmittel bei Crossover; Abschläge ε·0.25 und F·0.1 (**unsicher**: Faktoren und ob nur bei Crossover) |
| V3 | p_I=0.0, epsilon_I=0.0, F_I=0.01 |
| V4 | p_explr=0.5, theta_mna = Zahl der Aktionen, beide Subsumptionen an |
| V5 | GA läuft, wenn t − Σ(ts·n)/Σn > theta_GA |
| V6 | Roulette-Rad-Selektion, Zwei-Punkt-Crossover, Mutation nur auf passende Werte |
| V7 | Deletion-Vote as·n, mit Faktor F̄/(F/n), wenn exp > theta_del und F/n < delta·F̄ |
| V8 | Übliches N für den 6-Bit-Multiplexer: 400 |

- [ ] **Step 3:** Abweichungen in diesem Plan (Testwerte) korrigieren und dem Auftraggeber nennen.
- [ ] **Step 4:** Commit `docs: Abgleich mit Butz & Wilson`.

### Task 3: Config, Classifier, Matching

**Files:** Create `config.py`, `classifier.py`, `matching.py`, `tests/helpers.py`;
Test `tests/test_matching.py`, `tests/test_config.py`

**Interfaces (Produces):**
- `@dataclass(frozen=True) Config`: `N: int` (Pflicht), alle Namen aus der Spec mit den
  Startwerten, `theta_mna: int = 2`. `__post_init__` wirft `ValueError` bei `N < theta_mna`
  oder Wahrscheinlichkeiten außerhalb [0, 1].
- `@dataclass(eq=False) Classifier`: `condition: str, action: int, prediction: float,
  error: float, fitness: float, experience: int, time_stamp: int, action_set_size: float,
  numerosity: int`; Docstring ordnet die Paper-Symbole zu (p, ε, F, exp, ts, as, n).
  `eq=False`, damit Entfernen aus Listen nach Identität geschieht.
  Methode `copy() -> Classifier`.
- `does_match(classifier: Classifier, situation: str) -> bool`
- `is_more_general(general: Classifier, specific: Classifier) -> bool`

- [ ] **Step 1: Tests**

```python
def test_hash_matches_both_values():
    cl = make_classifier("1#0")
    assert does_match(cl, "100") and does_match(cl, "110")
    assert not does_match(cl, "111")

def test_wrong_length_raises():
    with pytest.raises(ValueError):
        does_match(make_classifier("1#0"), "10")

def test_is_more_general():
    assert is_more_general(make_classifier("1##"), make_classifier("10#"))
    assert not is_more_general(make_classifier("10#"), make_classifier("1##"))
    assert not is_more_general(make_classifier("1##"), make_classifier("1##"))
    assert not is_more_general(make_classifier("0##"), make_classifier("10#"))

def test_config_rejects_too_small_population():
    with pytest.raises(ValueError):
        Config(N=1)
```

- [ ] **Step 2:** `uv run pytest tests/test_matching.py tests/test_config.py` → FAIL (Import).
- [ ] **Step 3:** Implementieren.
- [ ] **Step 4:** pytest, ruff, mypy grün.
- [ ] **Step 5:** Commit `feat(xcs): Config, Classifier, Matching`.

### Task 4: Population (Einfügen und Deletion)

**Files:** Create `population.py`; Test `tests/test_population.py`

**Interfaces (Produces):**
- `Population = list[Classifier]`
- `insert_in_population(population, classifier) -> None` (gleiche Bedingung und Aktion → numerosity+1)
- `deletion_vote(classifier, average_fitness: float, config) -> float`
- `delete_from_population(population, config, rng: np.random.Generator) -> None`

- [ ] **Step 1: Tests**

```python
def test_deletion_votes():
    cfg = Config(N=400)
    young = make_classifier(fitness=0.5, experience=0, action_set_size=2)
    bad = make_classifier(fitness=0.001, experience=30, action_set_size=2)
    average = 0.501 / 2
    assert deletion_vote(young, average, cfg) == pytest.approx(2.0)
    assert deletion_vote(bad, average, cfg) == pytest.approx(501.0)

def test_no_deletion_below_limit():  # Σn = N → unverändert
def test_deletion_lowers_numerosity():  # N=2, ein Classifier n=3 → danach n=2
def test_deletion_removes_last_copy():  # N=2, drei Classifier n=1 → Länge 2
def test_insert_identical_raises_numerosity():  # Länge 1, numerosity 2
def test_insert_other_action_appends():  # Länge 2
```

- [ ] **Step 2:** rot. **Step 3:** implementieren (Roulette über die Votes). **Step 4:** grün.
- [ ] **Step 5:** Commit `feat(xcs): Einfügen und Deletion`.

### Task 5: Covering und Match Set

**Files:** Create `covering.py`; Test `tests/test_covering.py`

**Interfaces (Produces):**
- `generate_covering_classifier(match_set, situation: str, num_actions: int, time: int, config, rng) -> Classifier`
- `generate_match_set(population, situation, num_actions, time, config, rng) -> tuple[list[Classifier], list[Classifier]]`
  (Match Set, Kopien der durch Covering erzeugten Classifier)

- [ ] **Step 1: Tests**

```python
def test_covering_without_hash_copies_situation():
    cl = generate_covering_classifier([], "101", 2, 7, Config(N=400, p_hash=0.0), rng())
    assert cl.condition == "101"
    assert (cl.experience, cl.time_stamp, cl.numerosity, cl.action_set_size) == (0, 7, 1, 1)
    assert (cl.prediction, cl.error, cl.fitness) == (0.0, 0.0, 0.01)

def test_covering_only_hash():            # p_hash=1.0 → "###"
def test_covering_picks_missing_action(): # Match Set enthält Aktion 0 → neue Aktion 1
def test_match_set_covers_all_actions():  # leere Population → Aktionen {0,1}, zwei covered
def test_match_set_without_covering():    # beide Aktionen vorhanden → covered == []
def test_theta_mna_above_actions_raises():  # theta_mna=3, num_actions=2 → ValueError
```

`rng()` steht in `tests/helpers.py`: `np.random.default_rng(0)`.

- [ ] **Step 2:** rot. **Step 3:** implementieren; Ablauf wie GENERATE MATCH SET: nach
  Covering `delete_from_population` und Match Set neu bilden. **Step 4:** grün.
- [ ] **Step 5:** Commit `feat(xcs): Covering und Match Set`.

### Task 6: Prediction Array, Aktionswahl, Action Set

**Files:** Create `prediction.py`; Test `tests/test_prediction.py`

**Interfaces (Produces):**
- `generate_prediction_array(match_set, num_actions) -> list[float | None]`
- `select_action(prediction_array, explore: bool, config, rng) -> tuple[int, bool]`
  (Aktion, wurde zufällig gewählt)
- `generate_action_set(match_set, action: int) -> list[Classifier]`

- [ ] **Step 1: Tests**

```python
def test_prediction_is_fitness_weighted():
    ms = [make_classifier(action=1, prediction=1000, fitness=0.9),
          make_classifier(action=1, prediction=0, fitness=0.1)]
    assert generate_prediction_array(ms, 2) == [None, pytest.approx(900.0)]

def test_greedy_ignores_missing_action():
    assert select_action([None, 5.0], False, Config(N=400), rng()) == (1, False)

def test_explore_probability_one_is_random():
    # p_explr=1.0, 100 Züge aus [10.0, 0.0]: beide Aktionen kommen vor, Flag True

def test_action_set_filters_by_action():
```

Bei Gleichstand wählt die gierige Auswahl die kleinste Aktionsnummer (bei Flappy: nicht
springen); Test `test_greedy_tie_takes_lowest_action`.

- [ ] **Step 2:** rot. **Step 3:** implementieren. **Step 4:** grün.
- [ ] **Step 5:** Commit `feat(xcs): Prediction Array und Aktionswahl`.

### Task 7: Subsumption

**Files:** Create `subsumption.py`; Test `tests/test_subsumption.py`

**Interfaces (Produces):**
- `could_subsume(classifier, config) -> bool`
- `does_subsume(subsumer, candidate, config) -> bool`
- `do_action_set_subsumption(action_set, population, config, rng) -> None`
  (verändert beide Listen)

- [ ] **Step 1: Tests**

```python
def test_does_subsume():
    cfg = Config(N=400)
    narrow = make_classifier("10#")
    good = make_classifier("1##", experience=21, error=1.0)
    assert does_subsume(good, narrow, cfg)
    assert not does_subsume(make_classifier("1##", experience=20, error=1.0), narrow, cfg)
    assert not does_subsume(make_classifier("1##", experience=21, error=10.0), narrow, cfg)
    assert not does_subsume(make_classifier("1##", 1, experience=21), narrow, cfg)

def test_action_set_subsumption_moves_numerosity():
    # good (n=1) und narrow (n=2) in beiden Listen → nur good bleibt, numerosity 3
```

- [ ] **Step 2:** rot. **Step 3:** implementieren; allgemeinster Subsumierer, Gleichstand per rng.
- [ ] **Step 4:** grün. **Step 5:** Commit `feat(xcs): Subsumption`.

### Task 8: Update

**Files:** Create `update.py`; Test `tests/test_update.py`

**Interfaces (Produces):**
- `update_fitness(action_set, config) -> None`
- `update_set(action_set, payoff: float, population, config, rng) -> None`

- [ ] **Step 1: Tests (nachgerechnet; hängen an V1)**

```python
def test_first_update_uses_average():          # exp 0→1 < 1/beta
    cl = make_classifier(experience=0)
    update_set([cl], 1000.0, [cl], Config(N=400, do_action_set_subsumption=False), rng())
    assert (cl.experience, cl.prediction, cl.error) == (1, 1000.0, 0.0)

def test_experienced_update_uses_beta():       # p: 500 + 0.2·500 = 600; ε: 100 + 0.2·(400−100) = 160
    cl = make_classifier(experience=9, prediction=500, error=100)
    update_set([cl], 1000.0, [cl], Config(N=400, do_action_set_subsumption=False), rng())
    assert cl.prediction == pytest.approx(600.0)
    assert cl.error == pytest.approx(160.0)

def test_action_set_size_estimate():
    # numerosity 2 und 3, beide as=1, experience=9 → as = 1 + 0.2·(5−1) = 1.8

def test_fitness():                            # κ_a = 1, κ_b = 0.1·2^-5 = 0.003125
    a = make_classifier(error=0.0, fitness=0.5, numerosity=1)
    b = make_classifier(error=20.0, fitness=0.5, numerosity=2)
    update_fitness([a, b], Config(N=400))
    assert a.fitness == pytest.approx(0.598757764)
    assert b.fitness == pytest.approx(0.401242236)
```

- [ ] **Step 2:** rot. **Step 3:** implementieren. **Step 4:** grün.
- [ ] **Step 5:** Commit `feat(xcs): Update-Formeln`.

### Task 9: Genetischer Algorithmus

**Files:** Create `ga.py`, `trace.py`; Test `tests/test_ga.py`

**Interfaces (Produces):**
- in `trace.py`: `@dataclass(frozen=True) GAEvent(offspring: list[Classifier], subsumed_by_parent: int)`
- `select_offspring(action_set, rng) -> Classifier`
- `apply_crossover(first, second, rng) -> None`
- `apply_mutation(child, situation, num_actions, config, rng) -> None`
- `run_ga(action_set, situation, population, num_actions, time, config, rng) -> GAEvent | None`

- [ ] **Step 1: Tests**

```python
def test_full_mutation_flips_towards_situation():
    child = make_classifier("1#0", action=0)
    apply_mutation(child, "110", 2, Config(N=400, mu=1.0), rng())
    assert (child.condition, child.action) == ("#1#", 1)

def test_crossover_swaps_one_segment():
    # "000000" × "111111": je Position Summe erhalten, getauschte Positionen zusammenhängend

def test_selection_prefers_fitness():   # fitness 0.9 gegen 0.1, 1000 Züge: Anteil 0.85–0.95
def test_ga_waits_for_theta_ga():       # time − mittlerer ts = 25 → None, ts unverändert
def test_ga_runs_after_theta_ga():      # 26 → Event, ts der Eltern = time
def test_offspring_discount():          # chi=0, mu=0: Werte nach V2
def test_ga_subsumption_raises_parent_numerosity():
    # erfahrener, genauer, allgemeiner Elternteil; mu=0, chi=0 → keine neue Regel
def test_ga_respects_population_limit():  # Σ numerosity <= N
```

- [ ] **Step 2:** rot. **Step 3:** implementieren, Reihenfolge wie RUN GA. **Step 4:** grün.
- [ ] **Step 5:** Commit `feat(xcs): genetischer Algorithmus`.

### Task 10: Lernschritt und Protokoll

**Files:** Modify `trace.py`; Create `agent.py`, `env/base.py`; Test `tests/test_agent.py`

**Interfaces (Produces):**
- `env/base.py`: `Environment(Protocol)`: `num_actions: int`, `reset() -> None`,
  `observe() -> str`, `execute(action: int) -> float`, `end_of_problem() -> bool`
- `trace.py`: `SetUpdate(target: Literal["previous", "current"], payoff: float,
  changes: list[tuple[Classifier, Classifier]])` (Kopien vorher, nachher);
  `StepTrace(situation: str, match_set: list[Classifier], covered: list[Classifier],
  prediction_array: list[float | None], action: int, explored: bool, reward: float,
  end_of_problem: bool, updates: list[SetUpdate], ga_events: list[GAEvent])`.
  `match_set` enthält Kopien vom Zeitpunkt der Aktionswahl; das Action Set sind darin die
  Einträge mit `action`.
- `agent.py`: `PreviousStep(action_set, reward: float, situation: str)`;
  `Learner(population: Population, time: int = 0, previous: PreviousStep | None = None)`;
  `run_step(learner, env, config, rng, explore: bool = True) -> StepTrace`;
  `exploit_action(population, situation, num_actions) -> int | None`
- `run_step` setzt die Umgebung nicht zurück, das tut der Aufrufer.

- [ ] **Step 1: Tests**

```python
def test_multi_step_updates():
    # Skript-Umgebung: "0" → Reward 0 → "1" → Reward 1000, Ende.
    # Population (exp=10, F=0.5, ε=0): ("0",0,p=100), ("0",1,p=0), ("1",0,p=500), ("1",1,p=0).
    # theta_GA=10**9, do_action_set_subsumption=False, explore=False.
    first = run_step(...)
    assert first.updates == []
    second = run_step(...)
    previous, current = second.updates
    assert (previous.target, current.target) == ("previous", "current")
    assert previous.payoff == pytest.approx(355.0)          # 0 + 0.71·500
    assert previous.changes[0][1].prediction == pytest.approx(151.0)
    assert current.payoff == 1000.0
    assert current.changes[0][1].prediction == pytest.approx(600.0)
    assert learner.previous is None

def test_trace_is_a_snapshot():
    # spätere Updates ändern trace.match_set nicht

def test_removed_classifier_in_previous_set_is_ignored():
    # einen Classifier nach Schritt 1 aus der Population entfernen:
    # er taucht in keinem SetUpdate auf und bleibt unverändert

def test_exploit_without_match_returns_none():
    # population = [] → None, population bleibt []

def test_same_seed_same_population():
    # zweimal 500 Schritte Multiplexer-artige Skript-Umgebung → identische Felder
```

- [ ] **Step 2:** rot.
- [ ] **Step 3:** Implementieren, Reihenfolge wie RUN EXPERIMENT: Zeit +1; Match Set;
  Prediction Array; Aktion; Action Set; ausführen; falls `previous`: Payoff
  ρ₋₁ + γ·max(PA), Update und GA auf `previous`; bei Ende: Payoff ρ, Update und GA auf dem
  aktuellen Set, `previous = None`; sonst merken. Vor jedem Update und GA nur Classifier
  verwenden, die per Identität noch in der Population stehen.
- [ ] **Step 4:** grün. **Step 5:** Commit `feat(xcs): Lernschritt mit Protokoll`.

### Task 11: Speichern und Laden

**Files:** Create `persistence.py`; Test `tests/test_persistence.py`

**Interfaces (Produces):**
- `FORMAT_VERSION = 1`
- `save_population(path: Path, learner: Learner, config: Config) -> None`
- `load_population(path: Path) -> tuple[Learner, Config]` (`previous` ist `None`)

JSON-Schlüssel: `format_version`, `config`, `time`, `classifiers`.

- [ ] **Step 1: Tests:** `test_roundtrip` (alle Felder, Config, time gleich);
  `test_unknown_version_raises` (2 → ValueError);
  `test_invalid_condition_raises` (`"1x0"` → ValueError).
- [ ] **Step 2:** rot. **Step 3:** implementieren (`json`, `dataclasses.asdict`, UTF-8). **Step 4:** grün.
- [ ] **Step 5:** Commit `feat(xcs): Population als JSON`.

### Task 12: Multiplexer und Abnahme

**Files:** Create `env/multiplexer.py`, `scripts/multiplexer.py`;
Test `tests/test_multiplexer.py`, `tests/test_acceptance_multiplexer.py`

**Interfaces (Produces):**
- `Multiplexer(rng, address_bits: int = 2)` erfüllt `Environment`; Reward 1000 oder 0,
  nach jeder Aktion `end_of_problem() == True`; `correct_action(situation: str) -> int`
- `scripts/multiplexer.py`: `train_run(seed: int, problems: int = 10_000, eval_every: int = 200)`
  → Zeilen `seed, problems, accuracy, macro_classifiers, micro_classifiers`;
  Ausgabe `results/multiplexer.csv` (Grundlage für Abbildung 5).

Messverfahren: Training mit reiner Exploration (`p_explr=1.0`, Abweichung vom Config-Standard,
wie im klassischen Multiplexer-Experiment), N=400. Genauigkeit = Anteil richtiger
`exploit_action`-Antworten über alle 64 Eingaben; `None` zählt als falsch.

- [ ] **Step 1: Tests**

```python
def test_correct_action():
    env = Multiplexer(rng())
    assert env.correct_action("001000") == 1   # Adresse 00 → erstes Datenbit
    assert env.correct_action("110001") == 1   # Adresse 11 → viertes Datenbit
    assert env.correct_action("010000") == 0

def test_reward():  # richtige Aktion 1000.0, falsche 0.0, end_of_problem True

@pytest.mark.acceptance
def test_six_multiplexer_accuracy():
    finals = [train_run(seed)[-1].accuracy for seed in range(10)]
    assert sum(finals) / 10 >= 0.95
```

- [ ] **Step 2:** rot. **Step 3:** implementieren.
- [ ] **Step 4:** `uv run pytest -m acceptance -v` → PASS. Bei FAIL:
  `superpowers:systematic-debugging`; Parameter nicht ändern, ohne es zu begründen und zu melden.
- [ ] **Step 5:** `uv run python scripts/multiplexer.py` → Genauigkeit je Seed, Mittel, Laufzeit notieren.
- [ ] **Step 6:** `superpowers:verification-before-completion`:
  `uv run pytest; uv run ruff check .; uv run mypy src` → fehlerfrei.
- [ ] **Step 7:** Commit `feat(env): Multiplexer und Abnahme Phase 1`.
- [ ] **Step 8:** Phasenbericht (Testausgabe, Werte je Seed, Laufzeit, Abweichungen,
  benutzte Skills) und auf OK warten.
