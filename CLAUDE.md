# CLAUDE.md – XCS-Demo „Flappy“

Interaktive XCS-Demo (Learning Classifier System) für einen Hochschulvortrag am 09.12.2026
(3 Personen × 5 Minuten). Die Demo muss fachlich korrekt, beamertauglich und vollständig
erklärbar sein: Jede Codezeile muss im Vortrag begründet werden können.

- Person 1: Zufallsagent, erklärt Zustand, Aktion und Reward
- Person 2: XCS-Lernzyklus im Schrittmodus
- Person 3: trainierter Agent, Lernkurve, gelernte Regeln (Interpretierbarkeit)

## Arbeitsweise
- In Phasen arbeiten (siehe unten). Nach jeder Phase: Tests laufen lassen, committen,
  kurz berichten, **auf OK warten**.
- „Fertig“ nur mit Beleg: Testausgabe, Messwerte, Abbildung.
- Bei fachlicher Unklarheit nachfragen statt raten.
- Jeder Phasenbericht nennt die benutzten Skills.
- Keine Features außerhalb des Auftrags ohne Rückfrage.
- Parameter nie „tunen, bis es passt“: jede Änderung dokumentieren und begründen.
- Keine Effekte, die keinem der drei Vortragsteile dienen.

## Skills (verbindlich)
| Phase | Skills |
|---|---|
| Start | superpowers:brainstorming, superpowers:writing-plans |
| 1 XCS-Kern | superpowers:test-driven-development, superpowers:systematic-debugging, superpowers:verification-before-completion |
| 2 Flappy und Training | superpowers:test-driven-development, superpowers:systematic-debugging, superpowers:requesting-code-review |
| 3 Abbildungen | dataviz, matplotlib, create-viz (Modus „presentation“) |
| 4 Gestaltung | dataviz (Farben und Bedeutung) |
| 5 Oberfläche | superpowers:executing-plans, dataviz (Live-Lernkurve) |
| 6 Feinschliff | superpowers:verification-before-completion, superpowers:requesting-code-review, superpowers:receiving-code-review |

Allgemein:
- superpowers:writing-plans: Plan für jede Phase, bevor Code entsteht.
- superpowers:executing-plans: Umsetzung Schritt für Schritt nach Plan.
- superpowers:test-driven-development: verpflichtend für `src/lcs_demo/xcs/` und `src/lcs_demo/env/`.
- superpowers:systematic-debugging: sobald ein Test fehlschlägt oder XCS nicht lernt.
- superpowers:verification-before-completion: vor jedem Phasenbericht.

**Ersetzungen und Abweichungen (vom Auftraggeber freigegeben):**
- `dataviz` (eingebauter Skill) ersetzt den verlangten Skill `data-visualization`.
- `create-viz` und `matplotlib` sind projektbezogen unter `.claude/skills/` installiert.
  `create-viz` schlägt seaborn, pandas und plotly vor. Diese Bibliotheken sind hier nicht
  erlaubt. Es gelten nur die Gestaltungsregeln des Skills (Titel nennt die Aussage, Farbe mit
  Bedeutung, kein Chart-Junk), umgesetzt mit reinem matplotlib und den Farben aus `style.py`.

## Technik
- Python 3.12, `pyproject.toml`, uv. Muss unter Windows laufen.
- Abhängigkeiten **nur**: pygame-ce (Demo), numpy, matplotlib (Abbildungen), pytest.
  Entwicklungswerkzeuge: ruff, mypy.
- Typannotationen überall; dataclasses für Classifier und Config; ruff und mypy fehlerfrei.
- Zufall nur über einen explizit übergebenen `numpy.random.Generator` mit Seed.
  **Kein globaler Zufall** (`random`, `np.random.*` auf Modulebene sind verboten).
- Code und Bezeichner auf Englisch, UI-Texte auf Deutsch.
- Start der Demo: `uv run lcs-demo`

### Struktur
- `src/lcs_demo/xcs/`: XCS-Kern, **keinerlei pygame-Abhängigkeit**
- `src/lcs_demo/env/`: Umgebungen (Multiplexer, Flappy), deterministisch, ohne Rendering
- `src/lcs_demo/ui/`: pygame-Oberfläche
- `src/lcs_demo/style.py`: zentrale Farben, Schriften und Größen für pygame **und** matplotlib
- `scripts/`: Training ohne Oberfläche, Export, Abbildungen
- `tests/`

## Fachliche Regeln
- XCS strikt nach Butz & Wilson (2001), „An Algorithmic Description of XCS“.
  Funktionsnamen und Ablauf wie im Paper: generate_match_set, covering,
  generate_prediction_array, select_action, update_set, run_ga, subsumption, deletion.
  Jede Funktion hat einen Docstring mit Verweis auf den Abschnitt im Paper.
- Config-dataclass mit Parameternamen aus dem Paper: N, beta, alpha, epsilon_0, nu, gamma,
  theta_GA, chi, mu, theta_del, delta, theta_sub, p_hash, p_I, epsilon_I, F_I, p_explr,
  theta_mna, do_GA_subsumption, do_action_set_subsumption.
  Startwerte: beta=0.2, alpha=0.1, epsilon_0=10 (Reward 0–1000), nu=5, gamma=0.71,
  theta_GA=25, chi=0.8, mu=0.04, theta_del=20, delta=0.1, theta_sub=20, p_hash=0.33.
  N passend zur Problemgröße wählen und begründen.
- Ternäres Alphabet 0/1/#. Single-Step- und Multi-Step-Modus.
- Population als JSON speicherbar und ladbar (mit Format-Version und Config).
- Flappy: eigene schlichte Umgebung, **keine Original-Grafiken oder Markennamen**
  von „Flappy Bird“. Feste Physik, fester Zeitschritt, deterministisch mit Seed.
  Entscheidung alle k Frames (Start k=4). Zustand 5–8 Bits, jedes Bit mit deutscher
  Klartextbezeichnung. Aktionen 0 = nicht springen, 1 = springen.

## Abnahmekriterien
- Phase 1: 6-Bit-Multiplexer, mittlere Exploit-Genauigkeit ≥ 95 % nach 10.000
  Explore-Problemen, gemittelt über 10 Seeds.
- Phase 2: trainierter Agent (Exploit) schafft im Mittel ≥ 50 Rohre pro Episode über
  20 Test-Seeds. Trainingsdauer berichten.
- Phase 3: Abbildungen 16:9, SVG und PNG (200 dpi), Titel nennt die Aussage,
  beamertauglich, farbenblindfreundlich, Stil aus `style.py`.
- Phase 4/5: Mindestschrift 18 px, hoher Kontrast, sauber bei 1280×720 und 1920×1080.
  Eine mitgelieferte Open-Source-Schrift (z. B. Inter), Monospace für Bitstrings und Regeln.
  Wenige Farben, jede mit Bedeutung. Keine Verläufe, Partikel, Wackeleffekte oder Emojis.
  Live-Lernkurve direkt mit pygame gezeichnet (kein matplotlib im Render-Loop).
- Phase 6: stabile 60 fps in Modus 3 (gemessen), ruff, mypy und pytest fehlerfrei,
  Screenshots aller Modi in beiden Auflösungen selbst geprüft, README auf Deutsch.

## Befehle
- Tests: `uv run pytest`
- Lint: `uv run ruff check .`
- Typen: `uv run mypy src`
- Demo: `uv run lcs-demo`
