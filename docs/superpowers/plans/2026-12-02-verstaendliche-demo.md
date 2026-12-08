# Verständliche Demo: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Die Oberfläche erklärt LCS in einfacher Sprache: Klartext-Begriffe, ein geführter Schrittmodus und ein Vortragsschritt, der erklärt, warum der Agent nicht stabil lernt.

**Architecture:** Nur die Schicht `src/lcs_demo/ui/` ändert sich (Texte in `texts.py`, Anzeigedaten in `view_model.py`, Zeichnen in `panel.py`, `curve.py`, `screens.py`, Zustand in `controller.py`). `xcs/` und `env/` bleiben unberührt. Neue Texte stehen zentral in `texts.py`; welche Spalten eine Stufe zeigt, entscheidet eine reine Funktion in `view_model.py`.

**Tech Stack:** Python 3.12, pygame-ce, pytest, ruff, mypy, uv. Keine neuen Abhängigkeiten.

**Spec:** `docs/superpowers/specs/2026-12-02-verstaendliche-demo-design.md` (Teil 1 bis 3). Zahlenquelle für Teil 3: `docs/ergebnisse-phase2.md`.

## Global Constraints

- Mindestschrift 18 px (`Canvas.smallest_size >= 18`), nichts abgeschnitten, nichts überlappt, in 1280×720 und 1920×1080 (`tests/test_rendering.py::check`).
- UI-Texte Deutsch und zentral in `src/lcs_demo/ui/texts.py`; Bezeichner Englisch.
- Nur Farben aus `style.py`; Blau = vom Agenten gewählt, Orange = Änderung; keine Verläufe, Effekte, Emojis. Ein Unterschied darf nie nur über die Farbe laufen.
- Paper-Begriffe (Match Set, Action Set, Prediction Array, Covering, GA, Subsumption) bleiben sichtbar, nur nach dem Klartext und in `style.TEXT_MUTED`.
- Kein Eingriff in `src/lcs_demo/xcs/` und `src/lcs_demo/env/`; keine neuen Parameter, Animationen, Screens außer `Screen.WHY`.
- Fachlich nichts Falsches vereinfachen; „XCS kann das nicht“ darf nirgends stehen.
- Kommandos: `uv run pytest`, `uv run ruff check .`, `uv run mypy src`.
- Commits nur mit `git add <genaue Pfade>` (im Index liegen fremde `.idea/`-Dateien, die nicht mit committet werden). Commit-Nachricht endet mit `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.

## Review Focus

Nicht von den Aufgabentests nebenbei abgedeckt; jede Zeile hat unten in ihrer Aufgabe einen Test:
1. Stufe 2 ohne Zahlen: neu entstandene Covering-Regeln behalten ihre „neu“-Markierung, und ein aufgeklapptes Match Set (`M`) zeigt dann keine verwaisten Spaltenköpfe. (Aufgabe 3)
2. Stufe 5 gibt es nur, wenn GA oder Subsumption etwas getan haben; ohne sie darf kein GA-Satz erscheinen. Vor der ersten Entscheidung (`trace is None`) und nach Reset darf nichts abstürzen. (Aufgabe 3)
3. Vortragsmodus rückwärts: von Schritt 5 zurück zu Schritt 4 zeigt wieder Modus 3 mit Kurve, von 7 nach 6 die Regeln; Zurück und Weiter ändern nichts am Zustand der Schritte. (Aufgabe 4)
4. Sieben Fortschrittspunkte berühren „[H] Hilfe“ nicht; die Punkte sind Kreise, `check()` prüft sie nicht. (Aufgabe 4)
5. Die Zahlen auf dem Verlern-Bildschirm stimmen mit `docs/ergebnisse-phase2.md` überein und jeder Punkt trägt seine Kennzeichnung. (Aufgabe 4)

---

### Task 1: Klartext im Regelpanel

**Files:**
- Modify: `src/lcs_demo/ui/texts.py`, `src/lcs_demo/ui/panel.py`, `src/lcs_demo/ui/curve.py`
- Test: `tests/test_clarity.py`

**Interfaces:**
- Produces in `texts.py` (alle `str` bzw. `tuple[str, ...]`):
  `MATCH_SET_PLAIN = "Passende Regeln"`, `ACTION_SET_PLAIN = "Regeln der gewählten Aktion"`, `PREDICTION_ARRAY_PLAIN = "Vorhersage je Aktion"`, `COLUMN_NAMES = ("Erwartung", "Fehler", "Vertrauen", "Kopien")`.
  `MATCH_SET`, `ACTION_SET`, `PREDICTION_ARRAY` behalten ihren Wert (Paper-Begriff). `LEGEND_VALUES`, `LEGEND_SETS`, `LEGEND_ARRAY` und `panel.draw_legend` entfallen.
- Consumes: bestehendes `panel.COLUMNS`, `Canvas.text`, `Canvas.width_of`.

- [ ] **Step 1: Tests anpassen und schreiben.** In `tests/test_clarity.py`: `test_terms_are_explained` ersetzen durch `test_terms_are_plain_with_paper_name_behind`: im Schrittmodus nach `MODE_STEP, SPACE, SPACE, SPACE` müssen die Zeilen von `shown(demo).splitlines()` `texts.MATCH_SET_PLAIN`, `texts.PREDICTION_ARRAY_PLAIN`, `texts.MATCH_SET` enthalten (je als eigener Text) und `"Erwartung"`, `"Vertrauen"`, `"Kopien"`; `texts.LEGEND_VALUES` darf es nicht mehr geben (`assert not hasattr(texts, "LEGEND_VALUES")`). In `test_space_reveals_one_stage_at_a_time` die Prüfung `f"{texts.MATCH_SET}  ·"` durch `texts.MATCH_SET_PLAIN` ersetzen (Titelzeile bleibt `"{MATCH_SET_PLAIN}  ·  n Regeln"`), `texts.PREDICTION_ARRAY` durch `texts.PREDICTION_ARRAY_PLAIN`.
- [ ] **Step 2:** `uv run pytest tests/test_clarity.py -q`. Erwartet: FAIL (Konstanten fehlen).
- [ ] **Step 3: Umsetzen.** Titel „Passende Regeln · n Regeln“ und Blocktitel „Aktion „springen““ / „… · Regeln der gewählten Aktion“ zeichnen den Klartext, danach als eigener Text das Paper-Wort in `style.TEXT_MUTED` (z. B. „Match Set“). Das Prediction-Array-Label wird Klartext plus Paper-Wort, nötigenfalls zweizeilig (Label-Platz heute 180 px, `max_width` des Labels prüfen). `COLUMNS` mit `texts.COLUMN_NAMES` neu setzen: gleiche rechte Ränder je Spalte in allen Stufen, rechter Rand ≤ `RIGHT`, Regeltext behält ≥ 380 logische px (`max_width` an der Regeltext-Zeile anpassen). Die Legende und ihren Aufruf in `curve.py` entfernen (der Streifen darunter bleibt für Aufgabe 3 frei); `import draw_legend` in `curve.py` streichen.
- [ ] **Step 4:** `uv run pytest tests/test_clarity.py tests/test_rendering.py -q`. Erwartet: PASS (Überlappung und Mindestschrift in beiden Größen).
- [ ] **Step 5: Commit** `feat(ui): Klartext statt Fachwörtern im Regelpanel` mit `git add src/lcs_demo/ui/texts.py src/lcs_demo/ui/panel.py src/lcs_demo/ui/curve.py tests/test_clarity.py`.

### Task 2: Klartext in Update, Ereignissen und Regelansicht

**Files:**
- Modify: `src/lcs_demo/ui/texts.py`, `src/lcs_demo/ui/view_model.py`, `src/lcs_demo/ui/panel.py` (`_change_line`, `_draw_update`), `src/lcs_demo/ui/screens.py` (Regelansicht)
- Test: `tests/test_clarity.py`

**Interfaces:**
- Produces: `texts.UPDATE_PREVIOUS = "Lernen aus dem vorigen Schritt (Update im vorigen Action Set)"` und `texts.UPDATE_CURRENT = "Lernen am Episodenende (Update im aktuellen Action Set)"`; Zeilen `texts.COVERING`, `COVERING_ONE`, `GA`, `SUBSUMPTION` beginnen mit dem Klartext, der Paper-Begriff steht in Klammern dahinter, z. B. `GA = "Neue Regeln durch Kreuzung und Mutation (GA): {offspring} Nachkommen, davon {subsumed} subsumiert"`, `COVERING = "Neue Regeln erfunden (Covering): {count} für „{actions}“"`, `SUBSUMPTION = "Überflüssige Regeln entfernt (Subsumption): {count}"`, `RULES_PAYOFF = "Erwartung {value}"`. Die Formel `P = r + γ · max PA = …` bleibt unverändert (Paper-Schreibweise).
- Consumes: `view_model.event_lines`, `view_model.update_views`.

- [ ] **Step 1: Tests schreiben.** `test_event_lines_use_plain_words` mit `StepTrace`-Aufbau wie `test_update_lists_the_fittest_rules_first` (oder über `Demo` mit `PREPARED` + 9×`SPACE`): `event_lines(trace)` enthält „Covering“ und „GA“ erst nach dem Klartext (`line.index("Neue Regeln") < line.index("(GA)")`). `test_change_line_uses_column_names`: im Update (`PREPARED`, 9×`SPACE`) steht in `shown(demo)` weder `"p "`-Spalte noch `"ε "`; stattdessen kommen `"Erwartung"`, `"Fehler"`, `"Vertrauen"` vor (die Änderungszeilen schreiben die Wörter statt `p`, `ε`, `F`).
- [ ] **Step 2:** `uv run pytest tests/test_clarity.py -q`, erwartet FAIL.
- [ ] **Step 3: Umsetzen.** Texte ändern; `_change_line(row) -> str` auf `f"Erwartung {…} → {…}  Fehler … → …  Vertrauen … → …"` umstellen und `max_width` dieser Zeile auf höchstens `RIGHT - LEFT - 90` erweitern (Überlauf prüft `check()`). Regelansicht (G): `RULES_PAYOFF` genügt; Spaltenköpfe gibt es dort nicht.
- [ ] **Step 4:** `uv run pytest -q`. Erwartet: PASS.
- [ ] **Step 5: Commit** `feat(ui): Klartext in Update, Ereigniszeilen und Regelansicht` (genaue Pfade wie in Aufgabe 1 plus `view_model.py`, `screens.py`).

### Task 3: Geführter Schrittmodus

**Files:**
- Modify: `src/lcs_demo/ui/texts.py`, `src/lcs_demo/ui/view_model.py`, `src/lcs_demo/ui/panel.py`, `src/lcs_demo/ui/curve.py`
- Test: `tests/test_clarity.py`, `tests/test_view_model.py` (neu, nur für die reine Funktion; falls es schon eine passende Testdatei für `view_model` gibt, dort ergänzen)

**Interfaces:**
- Produces: `view_model.visible_columns(stage: int) -> tuple[int, ...]`: Indizes in `texts.COLUMN_NAMES`; Stufe ≤ 2 → `()`, Stufe 3 → `(0, 2, 3)` (Erwartung, Vertrauen, Kopien), Stufe ≥ 4 → `(0, 1, 2, 3)`.
  `texts.STAGE_STORY: dict[int, tuple[str, ...]]` (Stufe → höchstens 2 Zeilen, je ≤ 100 Zeichen), Wortlaut fest:
  - 1: „Das sieht der Vogel: sechs Ja/Nein-Fragen, zusammen der Zustand.“
  - 2: „Diese Regeln passen zur Situation.“ / „„#“ heißt: egal, dieses Bit spielt für die Regel keine Rolle.“
  - 3: „Jede Regel schätzt, wie viel Reward ihre Aktion bringt. Wer mehr Vertrauen hat, zählt mehr.“ / „Die Aktion mit dem höchsten Wert wird gewählt.“
  - 4: „Das Ergebnis weicht von der Schätzung ab.“ / „Darum werden Erwartung, Fehler und Vertrauen der Regeln angepasst.“
  - 5: „Gute Regeln bekommen Nachkommen: Kreuzung und Mutation mischen ihre Bedingungen.“ / „Ist eine allgemeinere Regel genauso genau, ersetzt sie die speziellere (Subsumption).“
  `panel.draw_story(canvas: Canvas, demo: Demo) -> None`: zeichnet im Streifen unter der Linie bei y = 582 (nur Schrittmodus, nur wenn `demo.trace is not None`) die Zeilen der aktuellen Stufe bei y = 598 und 632, Größe 22, erste Zeile `"bold"`.
- Consumes: `Demo.stage`, `Demo.last_stage`, `Demo.trace`, `Demo.expanded`, `Demo.mode`; aus Aufgabe 1 `panel.COLUMNS`.

- [ ] **Step 1: Tests schreiben.**
  - `test_visible_columns_by_stage`: `visible_columns(1) == visible_columns(2) == ()`, `visible_columns(3) == (0, 2, 3)`, `visible_columns(4) == visible_columns(5) == (0, 1, 2, 3)`.
  - `test_columns_grow_with_the_stages` (`PREPARED`, dann `SPACE` bis Stufe 2/3/4): auf Stufe 2 steht keiner der `COLUMN_NAMES` in `shown(demo).splitlines()`; auf Stufe 3 `Erwartung`, `Vertrauen`, `Kopien` aber nicht `Fehler`; auf Stufe 4 zusätzlich `Fehler`.
  - `test_each_stage_tells_its_story`: für Stufe 1 bis 4 steht `texts.STAGE_STORY[stage][0]` in `shown(demo)`; Stufe 5 erst nach 9×`SPACE` (dort läuft der GA, siehe `test_ga_gets_its_own_stage_only_when_it_ran`).
  - Review Focus 2: `test_no_ga_story_without_ga`: nach `PREPARED` + 4×`SPACE` (`last_stage == 4`) kommt `STAGE_STORY[5][0]` nie vor; `test_story_survives_reset`: `MODE_STEP`, 3×`SPACE`, `RESET`, `shown(demo)` ohne Ausnahme und ohne Story-Zeile.
  - Review Focus 1: `test_stage_two_has_no_orphan_headers_when_expanded`: `PREPARED, SPACE, SPACE, EXPAND` zeigt keinen Eintrag aus `COLUMN_NAMES`; `test_new_rules_keep_their_marker_without_numbers`: auf Stufe 2 der vorbereiteten Population kommt `texts.NEW` in einer Zeile vor (`f"· {texts.NEW}"` als Teil eines Regeltexts).
  - Modus 3 und `RANDOM` zeigen nie `STAGE_STORY`; in Modus 3 stehen alle vier Spaltennamen.
- [ ] **Step 2:** `uv run pytest tests/test_clarity.py tests/test_view_model.py -q`, erwartet FAIL.
- [ ] **Step 3: Umsetzen.** `visible_columns` rein in `view_model.py`. In `panel.py` die Spaltenköpfe (`_draw_header`), `_numbers`, `_draw_rule` und die aufgeklappte Liste nur für `visible_columns(stage)` zeichnen (außerhalb des Schrittmodus alle vier; Spaltenposition je Spalte bleibt in jeder Stufe gleich). Der Regeltext darf auf Stufe 2 bis zur rechten Kante laufen (`max_width` abhängig von den sichtbaren Spalten). `draw_story` anlegen und im Schrittmodus-Zweig von `curve.draw_curve` an der Stelle des früheren `draw_legend` aufrufen.
- [ ] **Step 4:** `uv run pytest -q`. Erwartet: PASS (inklusive aller Ansichten in beiden Größen).
- [ ] **Step 5: Commit** `feat(ui): geführter Schrittmodus mit Satz und Spalten je Stufe`.

### Task 4: Vortragsschritt „Warum verlernt der Agent?“

**Files:**
- Modify: `src/lcs_demo/ui/controller.py` (`PRESENTATION_STEPS`, `Screen`, `_apply_presentation_step`), `src/lcs_demo/ui/screens.py` (`draw`, `_draw_header`, neues `_draw_why`), `src/lcs_demo/ui/texts.py` (`PROGRESS` auf 7)
- Test: `tests/test_clarity.py`, `tests/test_controller.py`, `tests/test_rendering.py`

**Interfaces:**
- Produces: `controller.PRESENTATION_STEPS = 7`; `Screen.WHY`; Vortragsschritte: 1 Zufall, 2 Bits, 3 Schrittmodus, 4 Trainierter Agent, **5 `Screen.WHY` (Modus `TRAINED`)**, 6 `Screen.RULES`, 7 `Screen.SUMMARY`. Keine eigene Taste.
  `screens.progress_dot_x(index: int) -> float` = `1128 - (PRESENTATION_STEPS - 1 - index) * 24` (Mittelpunkt des Punktes; Radius 7).
  `texts.WHY_TITLE = "Warum verlernt der Agent?"`, `texts.WHY_INTRO = "Der gezeigte Agent ist ein ausgewählter Zwischenstand. Bei weiterem Training verliert XCS ihn wieder."`,
  `texts.WHY_MEASURED = "gemessen"`, `texts.WHY_INTERPRETED = "Deutung"`, `texts.WHY_MIXED = "Wirkung gemessen, Erklärung Deutung"`,
  `texts.WHY_POINTS: tuple[tuple[str, tuple[str, str], str], ...]` mit `(Überschrift, (Zeile 1, Zeile 2), Kennzeichnung)`, Wortlaut fest:
  1. „Die Regeln lernen immer weiter“ / „Jede Entscheidung ändert Erwartung, Fehler und Vertrauen der Regeln.“ / „Auch wenn ab der Hälfte des Trainings weder GA noch Exploration laufen, schwankt das Verhalten weiter.“ / `WHY_MEASURED`
  2. „Zwei Aktionen liegen fast gleichauf“ / „Zum Beispiel 289,8 zu 289,7: Eine winzige Änderung dreht die Wahl.“ / „Dreht man die gespeicherte Strategie in einem einzigen Zustand um, fallen 13 von 24 Varianten unter 50 Rohre.“ / `WHY_MEASURED`
  3. „Sechs Fragen vergröbern die Welt“ / „Gleiche Regel, gleiche Aktion, verschiedene Ergebnisse: Der Fehler bleibt hoch, keine Regel gilt als genau.“ / „Gemessen: Wichtige Regeln haben Fehler 50 bis 77, als genau gilt erst ein Fehler unter 10.“ / `WHY_INTERPRETED`
  4. „Allgemeine Regeln mischen Zustände“ / „Ein „#“ heißt egal: Die Regel gilt auch dort, wo eine andere Aktion nötig ist.“ / „Ohne „#“, Mutation und Subsumption erreichen 73 % der Bewertungen mindestens 50 Rohre, mit „#“ nur 20 %.“ / `WHY_MIXED`
  `texts.WHY_CLOSING = ("Gemessen ist nur: Mit diesen sechs Bits und diesen Parametern lernt XCS hier nicht stabil.", "Eine Q-Tabelle auf denselben 24 Zuständen lernt die Aufgabe bei Explore-Rate 0,1 stabil (5 von 5 Seeds).")`.
  (Zeilenlänge der Sätze beim Layout prüfen; zu lange Zeilen umbrechen, nicht kürzen, der Inhalt ist fachlich abgestimmt.)

- [ ] **Step 1: Tests schreiben und alte anpassen.**
  - `tests/test_controller.py::test_presentation_ends_with_rules_and_summary`: 4×`NEXT` → `(5, Screen.WHY)`, 5. → `Screen.RULES`, 6. → `(7, Screen.SUMMARY)`, weiteres `NEXT` bleibt bei 7. `test_presentation_steps_start_identically` bleibt gültig (Schritte 1 bis 4 unverändert).
  - `tests/test_clarity.py::test_presentation_explains_the_bits_second`: Endwert `(7, Screen.SUMMARY)` (nach Schritt 3 neun `NEXT`, gedeckelt bei 7).
  - Neu `test_why_step_explains_instability`: Schritt 5 zeigt `texts.WHY_TITLE`, jede Überschrift und jede Zeile aus `WHY_POINTS` und beide Zeilen aus `WHY_CLOSING` in `shown(demo)`; jeder Punkt hat eine Kennzeichnung aus `{WHY_MEASURED, WHY_INTERPRETED, WHY_MIXED}` und diese steht auf dem Bildschirm; `"13 von 24"`, `"289,8"`, `"289,7"`, `"73 %"`, `"20 %"`, `"50 bis 77"` kommen vor; der Text enthält nirgends „kann das nicht“.
  - Review Focus 3, `test_back_from_why_restores_the_trained_agent`: Schritt 5 → `BACK` → `(4, Screen.MAIN, Mode.TRAINED)` und `texts.CURVE_STORED in shown(demo)`; 7 → `BACK` → `Screen.RULES`.
  - Review Focus 4, `tests/test_rendering.py::test_progress_dots_clear_the_help_hint`: `progress_dot_x(PRESENTATION_STEPS - 1) + 7 < 1264 - Canvas(...).width_of(texts.HELP_HINT) - 8` und `progress_dot_x(0) - 7 > 700`.
  - `tests/test_rendering.py::VIEWS`: `"vortrag_warum": press(Command.PRESENTATION, *[Command.NEXT] * 4)` ergänzen; `"fazit"` auf 6×`NEXT` ändern.
- [ ] **Step 2:** `uv run pytest tests/test_controller.py tests/test_clarity.py tests/test_rendering.py -q`, erwartet FAIL.
- [ ] **Step 3: Umsetzen.** `PRESENTATION_STEPS = 7`; in `_apply_presentation_step` Schritt 5 → `Screen.WHY`, 6 → `Screen.RULES`, 7 → `Screen.SUMMARY` (Modus für 4 bis 7 wie bisher `TRAINED` über `.get(..., Mode.TRAINED)`). `screens.draw` verzweigt auf `Screen.WHY`; `_draw_header` bekommt den Titel `texts.WHY_TITLE`; die Fortschrittspunkte nutzen `progress_dot_x`. `_draw_why`: Einleitung, vier Punkte (Überschrift `bold` ≥ 22, Kennzeichnung rechts in `style.TEXT_MUTED`, Fließtext ≥ 20), am Ende `WHY_CLOSING`. Alles muss in 1280×720 ohne Überlauf passen. `texts.PROGRESS` auf `"Vortrag {step}/7"`.
- [ ] **Step 4:** `uv run pytest -q`. Erwartet: PASS.
- [ ] **Step 5: Zahlen abgleichen.** Jede Zahl der `WHY_POINTS` gegen `docs/ergebnisse-phase2.md` (Z. 143: Fehler 50 bis 77; Z. 215–216: 13 von 24; Z. 208 und 205: 73 % und 20 %; Z. 172–173: GA/Exploration ab der Hälfte; Z. 224: Q-Tabelle 5/5) und `README.md` Z. 91 (289,8 zu 289,7) prüfen und das Ergebnis im Phasenbericht nennen.
- [ ] **Step 6: Commit** `feat(ui): Vortragsschritt erklärt, warum der Agent nicht stabil lernt`.

### Task 5: Dokumentation, Screenshots, Gesamtprüfung

**Files:**
- Modify: `README.md` (Vortragstabelle auf 7 Schritte, Hinweis zu den Klartext-Begriffen), `scripts/screenshots.py`, `docs/screenshots/*.png`
- Test: gesamte Suite

**Interfaces:**
- Consumes: `presentation(step, ...)` in `scripts/screenshots.py`.

- [ ] **Step 1: README.** Tabelle ergänzen: Schritt 5 „Warum verlernt er?“ (Text und Kennzeichnung gemessen/Deutung), 6 „Gelernte Regeln“, 7 „Fazit“. Unter „Ehrlich bleiben“ einen Verweis auf Schritt 5; kurze Tabelle „Klartext ↔ Paper-Begriff“ (Erwartung = p, Fehler = ε, Vertrauen = F, Kopien = num, Passende Regeln = Match Set, Regeln der gewählten Aktion = Action Set, Vorhersage je Aktion = Prediction Array).
- [ ] **Step 2: `scripts/screenshots.py`.** `vortrag5_regeln` → `vortrag6_regeln` (`presentation(6)`), `vortrag6_fazit` → `vortrag7_fazit` (`presentation(7)`), neu `vortrag5_warum` (`presentation(5)`); neu `person2_stufe2` = `after(Command.PREPARED, Command.SPACE, Command.SPACE)` und `person2_stufe3` = `after(Command.PREPARED, *[Command.SPACE] * 3)`.
- [ ] **Step 3:** `git rm docs/screenshots/vortrag5_regeln_*.png docs/screenshots/vortrag6_fazit_*.png`, dann `uv run python scripts/screenshots.py`.
- [ ] **Step 4: Screenshots selbst ansehen** (Read auf die PNGs, beide Auflösungen): `vortrag5_warum`, `person2_stufe2`, `person2_stufe3`, `person2_ga`, `modus2_schritt`, `modus3_trainiert`, `regeln_alle`. Geprüft wird: nichts abgeschnitten, Satz je Stufe lesbar, Spalten stimmen mit der Stufe, kein Fachwort ohne Klartext. Befunde im Bericht nennen, Fehler beheben.
- [ ] **Step 5: Gesamtprüfung.** `uv run pytest`, `uv run ruff check .`, `uv run mypy src`. Erwartet: alle grün; Ausgaben im Bericht zitieren.
- [ ] **Step 6: Commit** `docs: README und Screenshots zur verständlichen Demo` (nur geänderte Dateien unter `README.md`, `scripts/screenshots.py`, `docs/screenshots/`).
- [ ] **Step 7: Phasenbericht** (Deutsch, kurz): was geändert, Testausgaben, Zahlenabgleich aus Aufgabe 4, benutzte Skills (superpowers:brainstorming, writing-plans, executing-plans bzw. subagent-driven-development, verification-before-completion, requesting-code-review). Danach auf OK warten.
