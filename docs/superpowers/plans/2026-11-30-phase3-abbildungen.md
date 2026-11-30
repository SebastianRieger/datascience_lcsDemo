# Phase 3: Abbildungen Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fünf beamertaugliche, ehrliche Folienabbildungen und die gemeinsame Stildatei.

**Architecture:** `style.py` hält Farben, Schriften und Größen für pygame und matplotlib.
`scripts/figures.py` liest nur CSV-Dateien und die gespeicherte Population, rechnet die
Reihen aus und zeichnet. Jede Abbildung prüft vor dem Zeichnen, ob ihre Daten die Aussage
im Titel stützen.

**Tech Stack:** matplotlib (neu in `pyproject.toml`), numpy, csv. Kein seaborn, pandas, plotly.

**Spec:** `docs/superpowers/specs/2026-11-29-xcs-demo-design.md`

## Global Constraints

- 16:9, SVG und PNG mit 200 dpi (`figsize=(12.8, 7.2)`), Ausgabe in `docs/abbildungen/`.
- Titel nennt die Aussage. Kleinste Schrift 18 pt. Hoher Kontrast, farbenblindfreundlich.
- Farben und Schriften nur aus `style.py`. Wenige Farben, jede mit Bedeutung.
- Eine y-Achse je Diagramm. Kein Chart-Junk, keine Verläufe.
- Skills: `dataviz`, `matplotlib`, `create-viz` (Modus „presentation“; nur dessen
  Gestaltungsregeln). Palette mit `scripts/validate_palette.js` aus `dataviz` prüfen.
- Code englisch, Beschriftungen deutsch. Test zuerst für das Rechnen der Reihen.
- Commits mit Pfadangabe, Branch `phase-3-abbildungen`.

## Datenquellen

| Datei | Erzeugt durch | Dauer |
|---|---|---|
| `results/multi/M1/{episodes,evaluations}.csv` | `scripts/train.py --variant M1 --output results/multi` | ca. 10 min |
| `results/multiplexer.csv` | `scripts/multiplexer.py` | ca. 35 s |
| `assets/pretrained.json` | liegt im Repository | |

`results/` wird nicht committet; die Läufe sind mit festen Seeds reproduzierbar.

## Die Abbildungen (Aussagen gegen die vorhandenen Daten geprüft)

| Datei | Titel | Inhalt | Prüfung vor dem Zeichnen |
|---|---|---|---|
| `1_lernkurve` | XCS findet gute Strategien, hält sie aber nicht | Rohre je Bewertung ohne Exploration über Trainingsentscheidungen; Punkte je Seed, Linie Mittelwert, Band Minimum bis Maximum, Linie an der Grenze 200 | mindestens 4 Seeds erreichen irgendwann ≥ 150 und enden unter 50 |
| `2_population` | Die Population wächst und wird dann kleiner | zwei Felder nebeneinander: Flappy (5 Seeds) und Multiplexer (10 Seeds); Makro-Classifier, Mittel und Band | in beiden liegt der Endwert unter 80 % des Höchstwerts des Mittels |
| `3_vergleich` | Der gewählte Stand fliegt bis zur Grenze, der Zufallsagent scheitert sofort | Rohre je Episode für 100 neue Rohrfolgen (Seeds 3000–3099), ein Punkt je Episode | Median trainiert = 200, Median Zufall = 0 |
| `4_generalisierung` | Die Regeln werden allgemeiner | Anteil # in den Bedingungen über Trainingsentscheidungen, Flappy, Mittel und Band | Endmittel mindestens 0,2 über dem Anfangsmittel |
| `5_multiplexer` | XCS löst den 6-Multiplexer vollständig | Genauigkeit über Explore-Probleme, 10 Seeds, Linie bei 95 % | alle Seeds enden bei 100 % |

Abbildung 3 trägt die Fußzeile „Gewählter Zwischenstand (bester von 20 Bewertungspunkten),
nicht das Trainingsende“. Abbildung 1 nennt in der Fußzeile die Variante und die
Belohnung auf Lückenhöhe.

## Review Focus

1. Fehlende CSV: Meldung mit dem Befehl, der sie erzeugt, kein Traceback-Rätsel (Task 2).
2. Daten stützen den Titel nicht (z. B. neu trainiert): Abbruch statt falscher Folie (Task 3).
3. Seeds mit unterschiedlich vielen Episoden: Reihen auf gemeinsame Entscheidungszahlen
   bringen (Task 2).
4. Lauf ohne installierte Schrift auf dem Rechner: Schrift kommt aus `assets/fonts` (Task 1).
5. Graustufendruck: Reihen sind auch ohne Farbe unterscheidbar (Form oder Beschriftung) (Task 3).

---

### Task 1: `style.py` und Schriften

**Files:** Create `src/lcs_demo/style.py`, `assets/fonts/` (Inter, JetBrains Mono, je mit
OFL-Lizenzdatei, aus den offiziellen GitHub-Releases); Modify `pyproject.toml`;
Test `tests/test_style.py`

**Interfaces (Produces):** Konstanten als Hex-Strings: `BACKGROUND`, `TEXT`, `TEXT_MUTED`,
`GRID`, `AGENT` (der lernende Agent), `BASELINE` (Zufall, Vergleich), `MATCH_SET`,
`ACTION_SET`, `CHOSEN`; `FONT_SANS: Path`, `FONT_MONO: Path`; `MIN_FONT_SIZE = 18`;
`apply_matplotlib_style() -> None`. Heller Hintergrund (Beamer).
`style.py` importiert matplotlib erst in der Funktion, damit pygame es nicht braucht.

- [ ] **Step 1: Tests:** `test_font_files_exist`; `test_text_contrast`
  (Kontrast TEXT zu BACKGROUND ≥ 7, TEXT_MUTED ≥ 4,5); `test_apply_sets_font_and_size`.
- [ ] **Step 2:** rot. **Step 3:** implementieren.
- [ ] **Step 4:** Palette mit dem `dataviz`-Validator prüfen (braucht `node`; sonst
  `winget install OpenJS.NodeJS.LTS` und das nennen). Ausgabe in den Bericht.
- [ ] **Step 5:** grün; Commit `feat: gemeinsamer Stil und Schriften`.

### Task 2: Reihen aus den Daten

**Files:** Create `scripts/figure_data.py`; Test `tests/test_figure_data.py`

**Interfaces (Produces):**
- `read_rows(path: Path, command: str) -> list[dict[str, str]]` (fehlt die Datei:
  `FileNotFoundError` mit `command` in der Meldung)
- `@dataclass(frozen=True) Series(x: np.ndarray, values: np.ndarray)` mit `values`
  in der Form (Seeds, Punkte); Eigenschaften `mean`, `low`, `high`
- `series_at(rows, x_key: str, y_key: str, grid: np.ndarray) -> Series`: je Seed der
  letzte Wert mit x ≤ Gitterpunkt, davor der erste Wert

- [ ] **Step 1: Tests:** `test_missing_file_names_command`; `test_series_uses_last_value_before`
  (zwei Seeds mit verschiedenen x-Werten, erwartete Matrix ausgeschrieben); `test_mean_low_high`.
- [ ] **Step 2:** rot. **Step 3:** implementieren. **Step 4:** grün; Commit.

### Task 3: Abbildungen

**Files:** Create `scripts/figures.py`, `docs/abbildungen/`; Test `tests/test_figures.py`

**Interfaces (Produces):** je Abbildung eine Funktion
`figure_<name>(data..., output: Path) -> None`, die `<name>.svg` und `<name>.png` schreibt
und bei nicht gestützter Aussage `ValueError` wirft; `main()`.

- [ ] **Step 1: Tests:** je Abbildung `test_writes_svg_and_png` mit kleinen künstlichen
  Daten (PNG ist 2560 × 1440) und `test_refuses_unsupported_title` mit Gegendaten.
- [ ] **Step 2:** rot. **Step 3:** implementieren, mit `create-viz` (presentation) und `matplotlib`.
- [ ] **Step 4:** `uv run python scripts/figures.py`; **jede PNG ansehen**: Überlappungen,
  abgeschnittene Texte, Lesbarkeit verkleinert; gegen `dataviz` anti-patterns prüfen.
- [ ] **Step 5:** `superpowers:verification-before-completion`; Commit
  `feat: Folienabbildungen`.
- [ ] **Step 6:** Abbildungen dem Auftraggeber zeigen und **auf OK warten**.

## Nicht in diesem Plan

`scripts/screenshots.py` braucht die Zeichenfunktionen der Oberfläche, die erst nach der
Freigabe der Skizze (Phase 4) in Phase 5 entstehen. Vorschlag: am Ende von Phase 5
erzeugen. Braucht jemand die Screenshots früher, muss das entschieden werden.
