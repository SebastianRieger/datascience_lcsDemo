# Phase 2: Flappy-Umgebung und Training Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Eigene deterministische Flappy-Umgebung, nachvollziehbarer Reward-Vergleich, trainierter Agent mit ≥ 50 Rohren und lesbare Regeln.

**Architecture:** `env/flappy.py` enthält nur Physik, `env/encoding.py` Bits und deutsche Texte. `training.py` ist die Trainings- und Messschleife, `rules.py` die kompakte Regelansicht; Skripte sind dünne Aufrufe darauf. Der XCS-Kern bleibt unverändert.

**Tech Stack:** Python 3.12, uv, numpy, pytest.

**Spec:** `docs/superpowers/specs/2026-11-29-xcs-demo-design.md`

## Global Constraints

- Keine neuen Laufzeitabhängigkeiten. Zufall nur über übergebenen `numpy.random.Generator`.
- `env/` ohne pygame, ohne Rendering, deterministisch mit Seed.
- Keine Original-Grafiken oder Markennamen. Code englisch, UI-Texte deutsch.
- Aktionen: 0 = nicht springen, 1 = springen. Entscheidung alle k = 4 Frames.
- Abnahme: trainierter Agent (Exploit) im Mittel ≥ 50 Rohre pro Episode über 20 Test-Seeds.
- Parameter nie „tunen, bis es passt“. Die Varianten unten sind **vor** der Messung festgelegt.
- Test zuerst; `uv run pytest`, `uv run ruff check .`, `uv run mypy src tests scripts` grün.
- Commits mit Pfadangabe (`git commit -- <pfade>`), Branch `phase-2-flappy`.

## Vorab geprüft (Wegwerf-Skript, ohne XCS, 20 Seeds, Grenze 200 Rohre)

| Strategie mit der unten stehenden Physik | Rohre im Mittel |
|---|---|
| zufällig, 50 % springen | 0,0 (0,6 % der Episoden schaffen ≥ 1 Rohr) |
| „unter der Mitte und fällt → springen“ | 8,7 |
| „unter der Mitte → springen“ | 194,4 |
| „(unter der Mitte und fällt) oder unter der Lücke → springen“ | 200,0 |

Folgerung: Die Kodierung reicht aus. Die Hürde ist, dass der Reward beim Explorieren fast nie auftritt.

## Physik und Kodierung (fest, Einheiten Pixel und Frames, y nach unten)

| Größe | Wert | Begründung |
|---|---|---|
| Welt (Breite × Höhe) | 480 × 600 | Hochformat für die linke Bildschirmhälfte |
| Vogel: x, halbe Kantenlänge | 100, 12 | quadratische Trefferfläche, leicht erklärbar |
| Schwerkraft, Sprunggeschwindigkeit, max. Fall | 0,5 / −7 / 10 | Sprunghöhe ca. 46 px, rund ein Drittel der Lücke |
| Rohrbreite, Lücke, Rohrtempo | 70 / 160 / 3 | |
| Rohrabstand (Vorderkante zu Vorderkante) | 240 | 80 Frames = 20 Entscheidungen |
| erstes Rohr bei x | 300 | |
| Lückenmitte | gleichverteilt in [140, 460] | mindestens 60 px Rand |
| „fällt schnell“ | Geschwindigkeit > 4 | über 16 px Fall bis zur nächsten Entscheidung |
| „Rohr nah“ | Rohr-x − Vogel-x < 90 | Kollisionsbereich in höchstens 26 Frames |
| Episodengrenze | 200 Rohre | vierfach über der Abnahme |

Ablauf je Frame: Sprung setzt die Geschwindigkeit → Schwerkraft → Vogel bewegen → Rohre
bewegen und nachschieben → Kollision (auch Decke und Boden) → Passieren zählen.

## Trainings- und Vergleichsprotokoll (vor der Messung festgelegt)

- N = 400 (48 Zustand-Aktions-Paare, reichlich Platz; gleiche Größe wie Phase 1).
- Training durchgehend explorierend (`explore=True`), Budget **200.000 Entscheidungen** je Seed,
  Trainings-Seeds 0–4.
- Alle 10.000 Entscheidungen Bewertung ohne Lernen auf den Validierungs-Seeds 1000–1009.
- Test-Seeds 2000–2019 werden erst für die gewählte Variante benutzt.
- „Zuverlässig“ heißt: Bei mindestens 4 von 5 Trainings-Seeds erreicht die End-Population
  im Mittel ≥ 50 Rohre auf den Validierungs-Seeds.
- Beste Population: höchster Validierungsmittelwert über alle Bewertungspunkte und Seeds,
  bei Gleichstand weniger Makro-Classifier.

| Variante | Änderung gegenüber B0 |
|---|---|
| **B0** (Vorgabe) | Rohr 1000, sonst 0; Literaturwerte, `p_explr = 0.5`, `gamma = 0.71` |
| L1 | `gamma = 0.95` |
| L2 | `p_explr = 0.1` |
| L3 | `gamma = 0.95` und `p_explr = 0.1` |
| R1 | zusätzlich 100 je überlebter Entscheidung |

R1 belohnt Überleben, nicht die Höhe in der Lücke, und gibt damit weniger von der Lösung vor
als die in der Design-Phase genannte Idee. Die Höhenbelohnung wird nur nach Rückfrage gemessen.

## Review Focus

1. Erreichen der Rohrgrenze darf nicht als Absturz gelernt werden (Task 3).
2. Vogel genau auf Ober-, Mitte- oder Unterkante: definierte Bits (`>` ist echt größer) (Task 2).
3. Zustand ohne passende Regel in der Bewertung: Aktion 0, kein Fehler (Task 3).
4. Regeln mit in dieser Welt unmöglichen Bedingungen erscheinen nicht in der Regelansicht (Task 7).
5. `assets/pretrained.json` erneut geladen liefert exakt den berichteten Wert (Task 6).

---

### Task 1: Physik

**Files:** Create `src/lcs_demo/env/flappy.py`; Test `tests/test_flappy.py`

**Interfaces (Produces):**
- `@dataclass(frozen=True) FlappyConfig`: alle Werte der Tabelle plus `decision_interval=4`,
  `max_pipes=200`, `reward_pass=1000.0`, `reward_survive=0.0`, `reward_crash=0.0`
- `@dataclass Pipe(x: float, gap_center: float, passed: bool = False)`
- `class FlappyEnv(rng, config=FlappyConfig())`: `num_actions=2`, `reset()`, `observe()`
  (ab Task 2), `step_frame(flap: bool) -> int` (in diesem Frame passierte Rohre),
  `execute(action: int) -> float`, `end_of_problem() -> bool` (**nur Absturz**),
  Eigenschaften `truncated: bool`, `crashed: bool`, `pipes_passed: int`, `bird_y`,
  `bird_velocity`, `pipes: list[Pipe]`, `next_pipe() -> Pipe`

`execute`: Sprung nur im ersten der k Frames; Rückgabe = `reward_pass` je passiertem Rohr
plus `reward_crash` bei Absturz, sonst `reward_survive`. Nach Absturz keine weiteren Frames.
Tests dürfen `bird_y`, `bird_velocity` und `pipes` direkt setzen.

- [ ] **Step 1: Tests**

```python
def test_gravity_one_frame():      # Start y=300, v=0 → nach step_frame(False): v=0.5, y=300.5
def test_flap_sets_velocity():     # step_frame(True): v=-6.5, y=293.5
def test_fall_speed_is_limited():  # v=9.8 → 10.0
def test_floor_and_ceiling_crash():
def test_pipe_collision_outside_gap():   # Rohr bei x=90, gap_center 460, Vogel y=300 → crashed
def test_no_collision_inside_gap():
def test_pass_counts_once():       # Rohr-Hinterkante knapp vor x=88 → 1, im nächsten Frame 0
def test_execute_rewards():        # Passieren 1000; Überleben reward_survive; Absturz reward_crash
def test_pipe_spacing_and_gap_range():   # Abstand 240, 140 <= gap_center <= 460
def test_same_seed_same_run():     # gleiche Aktionsfolge → gleiche Rohre und Höhen
def test_truncated_is_not_end_of_problem():  # max_pipes=1 → truncated True, end_of_problem False
```

- [ ] **Step 2:** rot. **Step 3:** implementieren. **Step 4:** grün. **Step 5:** Commit `feat(env): Flappy-Physik`.

### Task 2: Kodierung und Klartext, Lösbarkeit

**Files:** Create `src/lcs_demo/env/encoding.py`; Modify `flappy.py` (`observe`);
Test `tests/test_encoding.py`

**Interfaces (Produces):**
- `BIT_LABELS: tuple[str, ...]` = („unter der Oberkante der Lücke“, „unter der Mitte der Lücke“,
  „unter der Unterkante der Lücke“, „fällt“, „fällt schnell“, „Rohr nah“)
- `encode(bird_y, velocity, pipe_dx, gap_center, config) -> str`
- `describe_condition(condition: str) -> str | None`: Teile mit „ · “ verbunden; `None`,
  wenn kein Zustand passen kann; „immer“, wenn nichts eingeschränkt ist
- `describe_state(state: str) -> str` (= `describe_condition` für einen vollen Zustand)

Höhenbereiche (Bits 1–3) → Text: {0} „über der Lücke“, {1} „obere Lückenhälfte“,
{2} „untere Lückenhälfte“, {3} „unter der Lücke“, {0,1} „über der Mitte“, {1,2} „in der Lücke“,
{2,3} „unter der Mitte“, {0,1,2} „nicht unter der Lücke“, {1,2,3} „nicht über der Lücke“.
Bits 4–5: {0} „steigt“, {1} „fällt langsam“, {2} „fällt schnell“, {1,2} „fällt“,
{0,1} „fällt nicht schnell“. Bit 6: „Rohr fern“ / „Rohr nah“.

- [ ] **Step 1: Tests**

```python
def test_encode_deep_below_fast_near():  # "111111"
def test_boundaries_are_strict():        # y == Oberkante → Bit 1 = "0"; v == 4 → Bit 5 = "0"
def test_describe_state():
    assert describe_state("111111") == "unter der Lücke · fällt schnell · Rohr nah"
def test_describe_general_condition():
    assert describe_condition("#1####") == "unter der Mitte"
    assert describe_condition("######") == "immer"
def test_describe_impossible_condition():
    assert describe_condition("0#1###") is None
def test_reference_policy_reaches_cap():
    # Aktion 1, wenn (Bit 2 und Bit 4) oder Bit 3; Seeds 1000–1009 → Mittel >= 150
```

- [ ] **Step 2:** rot. **Step 3:** implementieren. **Step 4:** grün. **Step 5:** Commit `feat(env): Zustandskodierung`.

### Task 3: Training und Bewertung

**Files:** Create `src/lcs_demo/training.py`, `src/lcs_demo/xcs/stats.py`;
Test `tests/test_training.py`, `tests/test_stats.py`

**Interfaces (Produces):**
- `stats.mean_error(population) -> float`, `stats.hash_share(population) -> float`
  (beide numerosity-gewichtet; leere Population → 0.0)
- `VALIDATION_SEEDS = range(1000, 1010)`, `TEST_SEEDS = range(2000, 2020)`
- `@dataclass(frozen=True) TrainingSpec(config: Config, flappy: FlappyConfig, decisions: int = 200_000, eval_every: int = 10_000, eval_seeds: Sequence[int] = VALIDATION_SEEDS)`
- `EpisodeRow(seed, episode, pipes, population_size, mean_error, hash_share, decisions)`
- `EvalRow(seed, decisions, episode, mean_pipes, macro_classifiers, micro_classifiers)`
- `TrainingResult(episodes, evaluations, learner, best_learner, best: EvalRow)`
- `train(seed: int, spec: TrainingSpec) -> TrainingResult`
- `evaluate(population, flappy: FlappyConfig, seeds) -> list[int]` (Rohre je Seed, ohne Lernen)
- `random_agent_pipes(flappy, seeds) -> list[int]` (springt mit 50 %)

- [ ] **Step 1: Tests**

```python
def test_hash_share_is_weighted():   # "##0000" n=3 und "000000" n=1 → 0.25
def test_truncation_does_not_update_as_crash():
    # winzige Spec mit max_pipes=1; nach Erreichen der Grenze ist learner.previous None
    # und das letzte Action Set hat kein terminales Update erhalten
def test_evaluate_without_matching_rule_does_not_jump():  # leere Population → wie nie springen
def test_evaluate_does_not_change_population():
def test_train_is_deterministic():   # decisions=2000: zwei Läufe, gleiche Zeilen
def test_train_writes_checkpoints():  # eval_every=500, decisions=2000 → 4 EvalRows
```

- [ ] **Step 2:** rot. **Step 3:** implementieren. Bei `env.truncated`: `learner.previous = None`, dann `reset`.
- [ ] **Step 4:** grün. **Step 5:** Commit `feat: Training und Bewertung`.

### Task 4: Trainingsskript und Messung der Vorgabe B0

**Files:** Create `scripts/train.py`; Test `tests/test_train_script.py`

**Interfaces (Produces):** `VARIANTS: dict[str, TrainingSpec]` mit B0, L1, L2, L3, R1;
`main(argv)`; Aufruf `uv run python scripts/train.py --variant B0 [--seeds 5]`;
schreibt `results/<variant>/episodes.csv`, `evaluations.csv`, `seed<i>_best.json`,
`summary.txt` (Endwerte je Seed, Zahl der Seeds ≥ 50, Laufzeit).

- [ ] **Step 1: Test** `test_variants_match_protocol`: je Variante genau die Werte der Tabelle.
- [ ] **Step 2:** rot. **Step 3:** implementieren. **Step 4:** grün; Commit `feat: Trainingsskript`.
- [ ] **Step 5:** B0 laufen lassen. Ausgabe und Laufzeit festhalten.
- [ ] **Step 6:** Falls nicht zuverlässig: `superpowers:systematic-debugging`. Messen, wie oft
  Reward auftritt und wie weit er zurückwirkt (Vorhersagen je Zustand), Ursache in
  `docs/ergebnisse-phase2.md` festhalten. Keine Änderung an B0.

### Task 5: Varianten vergleichen, **Halt für Entscheidung**

**Files:** Create/Modify `docs/ergebnisse-phase2.md`

- [ ] **Step 1:** L1, L2, L3, R1 mit gleichem Budget und gleichen Seeds laufen lassen
  (je Variante ein Prozess, parallel erlaubt).
- [ ] **Step 2:** Tabelle: Variante, Endmittel je Seed, Seeds ≥ 50, bester Validierungswert,
  Makro-Classifier, Laufzeit. Commit `docs: Reward-Vergleich`.
- [ ] **Step 3:** Auftraggeber entscheidet. Erreicht keine Variante das Ziel: Ursache berichten
  und Vorschläge machen, nichts eigenmächtig ändern.

### Task 6: Export und Abnahme

**Files:** Modify `scripts/train.py` (`--export`); Create `assets/pretrained.json`,
`assets/training_curve.csv`; Test `tests/test_acceptance_flappy.py`

- [ ] **Step 1: Test**

```python
@pytest.mark.acceptance
def test_pretrained_agent_passes_fifty_pipes():
    learner, _ = load_population(PRETRAINED)
    pipes = evaluate(learner.population, CHOSEN_FLAPPY, TEST_SEEDS)
    assert sum(pipes) / len(pipes) >= 50

def test_pretrained_is_reproducible():  # zweimal evaluate → identische Listen
```

- [ ] **Step 2:** rot (Datei fehlt). **Step 3:** `--export <variant>` kopiert die beste
  Population und die Bewertungskurve ihrer Variante nach `assets/`.
- [ ] **Step 4:** grün. Werte je Test-Seed, Mittel, Trainingsdauer und Zufallsagent
  (gleiche Seeds) in `docs/ergebnisse-phase2.md`. Commit `feat: trainierte Population`.

### Task 7: Kompakte Regelansicht

**Files:** Create `src/lcs_demo/rules.py`, `scripts/rules.py`; Test `tests/test_rules.py`

**Interfaces (Produces):**
- `visited_states(population, flappy, seeds) -> dict[str, int]` (Zustand → Häufigkeit)
- `compact_rules(population, visits, config, top: int = 8) -> list[Classifier]`:
  nur Regeln mit `experience > theta_sub`, möglicher Bedingung und in einem besuchten
  Zustand Teil des gewählten Action Sets; sortiert nach (numerosity, experience) absteigend
- `agreement(rules, population, visits) -> float`: Anteil der Entscheidungen, bei denen
  die Auswahl dieselbe Aktion wählt wie die ganze Population
- `rule_to_text(classifier) -> str`: „<Bedingung> → springen“ bzw. „→ nicht springen“

- [ ] **Step 1: Tests:** `test_rule_to_text`
  (`"#1####", 1` → „unter der Mitte → springen“); `test_impossible_rule_is_excluded`;
  `test_inexperienced_rule_is_excluded`; `test_sorted_by_numerosity_then_experience`;
  `test_agreement_full_population_is_one`.
- [ ] **Step 2:** rot. **Step 3:** implementieren. **Step 4:** grün.
- [ ] **Step 5:** `uv run python scripts/rules.py` → Regeln und Übereinstimmung ausgeben,
  in `docs/ergebnisse-phase2.md` übernehmen. Commit `feat: Regelansicht`.

### Task 8: Prüfung und Review

- [ ] **Step 1:** `superpowers:requesting-code-review` über Phase 1 **und** 2.
- [ ] **Step 2:** Befunde mit `superpowers:receiving-code-review` prüfen, berechtigte per TDD beheben.
- [ ] **Step 3:** `superpowers:verification-before-completion`:
  `uv run pytest; uv run ruff check .; uv run mypy src tests scripts`.
- [ ] **Step 4:** Phasenbericht (Belege, Trainingsdauer, Abweichungen, Skills), auf OK warten.

## Zweite Runde (30.11.2026, vor der Messung festgelegt)

Vom Auftraggeber freigegeben, nachdem keine Variante der ersten Runde die Abnahme erreicht hat.

- **Ein** Trainings-Seed, 42, für alle Varianten (Vorgabe des Auftraggebers). B0 läuft als
  Vergleich mit. Budget, N und Bewertung (Validierungs-Seeds 1000–1009) wie bisher.
- Statt „4 von 5 Seeds“ wird berichtet: Endwert, bester Zwischenstand und wie viele der
  letzten 10 Bewertungspunkte ≥ 50 Rohre erreichen (Maß für Stabilität).
- Einschränkung: Ein Seed zeigt nicht, wie stark das Ergebnis vom Zufall abhängt.

| Variante | Änderung gegenüber B0 |
|---|---|
| N1 | zusätzlich 100 je Entscheidung, nach der der Vogel (Mitte) in der Lückenhöhe des nächsten Rohrs ist; nicht beim Absturz. Gleiche Höhe wie R1 |
| N2 | Episoden abwechselnd explorierend (1, 3, …) und gierig (2, 4, …); in beiden wird gelernt |
| N3 | `p_hash = 0.1`, GA- und Action-Set-Subsumption aus |

## Dritte Runde (30.11.2026, vor der Messung festgelegt)

Vom Auftraggeber freigegeben (letzte, zeitlich begrenzte Runde bis zum Abend des 30.11.;
Rückfall: bester Stand von N1). Seed 42, Budget, Bewertung und Berichtsgrößen wie in Runde 2.

| Variante | Änderung gegenüber N1 | Begründung |
|---|---|---|
| M1 | `beta = 0.05` | Die Kodierung vergröbert die Physik, Rewards streuen; eine hohe Lernrate lässt Vorhersagen springen |
| M2 | `p_hash = 0.1`, beide Subsumptionen aus | gegen die Übermacht der `######`-Regeln |
| M3 | M1 und M2 zusammen | |

Für die Abbildungen wird die gewählte Variante zusätzlich mit den Seeds 0–4 trainiert
(Freigabe des Auftraggebers).

## Vierte Runde (30.11.2026, vor der Messung festgelegt)

Vom Auftraggeber freigegeben. Zeitgrenze: 01.12. abends.

- Seeds 0–4 je Variante, Budget 200.000 Entscheidungen, Bewertung wie bisher.
- **Stabil** heißt: mindestens 4 von 5 Seeds schaffen an **allen** letzten 10
  Bewertungspunkten im Mittel ≥ 50 Rohre.
- `assets/pretrained.json` wird nur ersetzt, wenn eine Variante stabil ist.
- Einzeln messen, danach höchstens eine Kombination der Ansätze, die geholfen haben.
- Vergleich: M1 mit Seeds 0–4 ist bereits gemessen (0 stabile Seeds).

| Variante | Änderung gegenüber M1 | Begründung |
|---|---|---|
| S1 | `epsilon_0 = 50` | wichtige Regeln haben ε 50–77; derzeit gilt keine als genau |
| S2 | `p_explr = 0.1` | 91,5 % der Trainingsepisoden schaffen kein Rohr |
| S3 | ab Entscheidung 100.001 GA und Exploration aus | die Regeln werden nicht mehr umgebaut |

S3 ist nicht die „Condensation“ der Literatur (dort nach unserem Stand nur Crossover und
Mutation aus); sie behandelt eher das Symptom als die Ursache.

### Kombination S4 (vor der Messung festgelegt)

S2 und S3 haben gegenüber M1 geholfen (Anteil Bewertungen ≥ 50: 11 % → 20 % bzw. 15 %),
S1 nicht (1 %). **S4 = M1 + `p_explr = 0.1` + ab Entscheidung 100.001 weder GA noch
Exploration.** Das ist die letzte Variante dieser Runde.
