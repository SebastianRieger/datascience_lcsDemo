# XCS-Demo „Flappy“

Interaktive Demo eines Learning Classifier Systems (XCS) für einen Hochschulvortrag.
Ein Agent lernt, durch Rohre zu fliegen. Die Demo zeigt, welche Regeln passen, wie
entschieden wird und was sich nach dem Reward ändert.

## Starten

### Mit der .exe (Präsentationsrechner)

`dist\lcs-demo.exe` auf den Rechner kopieren und doppelklicken. Es muss nichts installiert
sein. Der Start dauert einige Sekunden.

Die `.exe` liegt nicht im Repository. Sie wird so gebaut (siehe Installation):

```powershell
uv run python scripts/build_exe.py
```

Windows kann vor einer unsignierten `.exe` warnen. Deshalb vor dem Vortrag einmal auf dem
Präsentationsrechner starten.

### Aus dem Quellcode

```powershell
uv run lcs-demo                     # Fenster 1280×720
uv run lcs-demo --size 1920x1080    # größeres Fenster
```

[F] schaltet auf Vollbild in der Auflösung des Bildschirms.

## Installation

Voraussetzungen: Windows, [uv](https://docs.astral.sh/uv/). Python 3.12 holt uv bei Bedarf.

```powershell
winget install --id astral-sh.uv -e
# Terminal (bei einer IDE: die ganze IDE) neu starten, dann im Projektordner:
uv sync
uv run lcs-demo
```

„uv is not recognized“ heißt: Das Terminal wurde vor der Installation geöffnet. Neu starten.

## Tasten

| Taste | Wirkung |
|---|---|
| 1 / 2 / 3 | Zufallsagent / Schrittmodus / trainierter Agent |
| Leertaste | Schrittmodus: nächster Teilschritt. Sonst: Pause |
| V | Vortragsmodus ein/aus |
| → / ← | Vortragsmodus: nächster / voriger Schritt |
| R | Reset |
| + / − | schneller / langsamer |
| E | Explore / Exploit |
| T | im Hintergrund trainieren / abbrechen |
| S | Population als JSON speichern (Ordner `saves`) |
| G | gelernte Regeln |
| B | Zustandsbits erklären |
| K | wichtigste Parameter |
| M | Match Set bzw. alle Regeln aufklappen |
| ↑ / ↓ | aufgeklappte Liste blättern |
| P | Schrittmodus mit vorbereiteter Population |
| F | Vollbild |
| H | Hilfe |
| Esc | Überlagerung schließen, sonst beenden |

## Vortragsmodus

[V] einschalten, dann mit → weiter. Jeder Schritt beginnt immer im selben Zustand.

| Schritt | Bildschirm | Was zu sagen und zu tun ist |
|---|---|---|
| 1 | Zufallsagent | Ohne Lernen stürzt er sofort ab |
| 2 | Zustandsbits | Sechs Ja/Nein-Fragen an einem Beispiel |
| 3 | Schrittmodus, vorbereitet | Je Leertaste eine Stufe, siehe unten |
| 4 | Trainierter Agent | Er fliegt; unten der Trainingsverlauf mit Spitzen und Abstürzen |
| 5 | Warum verlernt der Agent? | Vier Gründe, je mit „gemessen“ oder „Deutung“, siehe `docs/ergebnisse-phase2.md` |
| 6 | Gelernte Regeln | Drei Regeln und ein gerechnetes Beispiel; [M] zeigt alle |
| 7 | Fazit | Stärken und Schwächen gegenüber neuronalen Netzen |

**Stufen im Schrittmodus:** Zustand → passende Regeln → Vorhersage und Aktion → Reward und
Update → GA (nur wenn ausgelöst). Unten steht je Stufe ein Satz in einfachen Worten, und die
Zahlenspalten erscheinen erst, wenn sie gebraucht werden (Stufe 2 keine, Stufe 3 Erwartung,
Vertrauen und Kopien, ab Stufe 4 auch der Fehler). In Schritt 3 zeigt die erste Entscheidung nach 2 Tastendrücken
das Covering (noch ohne Update), die zweite nach 9 insgesamt Update und GA.

**Ehrlich bleiben:**
- Der gezeigte Agent ist ein **ausgewählter Zwischenstand**. XCS lernt diese Aufgabe nicht
  stabil. „Lernt zuverlässig“ stimmt nicht.
- Die Population in Schritt 2 ist **vorbereitet**, nicht gelernt: Regeln wurden entfernt und
  GA-Zeitstempel zurückgesetzt, damit Covering und GA sofort sichtbar werden.
- Warum der Agent nicht stabil lernt, erklärt Schritt 5. Nicht sagen: „XCS kann das nicht“. Gemessen ist
  nur: Mit diesen sechs Bits und diesen Parametern lernt XCS hier nicht stabil.
- Das Training per [T] liefert meist keinen guten Agenten und gehört nicht in den Vortrag.
- Im trainierten Agenten liegen die beiden Vorhersagen oft fast gleichauf (z. B. 289,8 zu
  289,7). Das ist kein Anzeigefehler, sondern der Grund für die Instabilität.

## Begriffe in der Oberfläche

Die Oberfläche nennt zuerst das Alltagswort, der Begriff aus dem Paper steht klein dahinter.

| Oberfläche | Paper (Butz & Wilson 2001) |
|---|---|
| Passende Regeln | Match Set |
| Regeln der gewählten Aktion | Action Set |
| Vorhersage je Aktion | Prediction Array |
| Erwartung | p (erwarteter Payoff) |
| Fehler | ε |
| Vertrauen | F (Fitness) |
| Kopien | num (Numerosity) |
| „egal“ | # |

## Wie es funktioniert

### Zustand: 6 Bits

| Bit | Frage (1 = ja) |
|---|---|
| 1 | unter der Oberkante der Lücke? |
| 2 | unter der Mitte der Lücke? |
| 3 | unter der Unterkante der Lücke? |
| 4 | fällt? |
| 5 | fällt schnell? (mehr als 4 Pixel je Frame) |
| 6 | Rohr nah? (weniger als 90 Pixel) |

In der Demo erklärt [B] jedes Bit mit der aktuellen Antwort und den Messwerten.

Regelbedingungen nutzen `0`, `1` und `#` („egal“). Aktionen: nicht springen, springen.
Entschieden wird alle 4 Frames.

### Reward und Parameter

Rohr passiert: 1000. Zusätzlich 100 je Entscheidung, die auf Lückenhöhe endet. Absturz: 0
und Ende der Episode. **Der Bonus auf Lückenhöhe gibt einen Teil der Lösung vor**; nur mit
„Rohr = 1000“ lernt XCS hier nicht.

N = 400, beta = 0,05, alpha = 0,1, epsilon_0 = 10, nu = 5, gamma = 0,71, theta_GA = 25,
chi = 0,8, mu = 0,04, theta_del = 20, delta = 0,1, theta_sub = 20, p_hash = 0,33,
p_explr = 0,5, beide Subsumptionen an. Abweichung von den Startwerten: beta (statt 0,2).
Das sind die Werte des gespeicherten Stands. **Beim Lernen in der Demo ([E], [T]) gilt
p_explr = 0,1**: 0,5 war zu hoch (siehe unten).

### Aufbau des Codes

| Ordner | Inhalt |
|---|---|
| `src/lcs_demo/xcs/` | XCS-Kern, Funktionen wie im Paper, ohne pygame |
| `src/lcs_demo/env/` | Multiplexer, Flappy, Zustandskodierung |
| `src/lcs_demo/ui/` | Oberfläche |
| `src/lcs_demo/training.py`, `rules.py` | Training und Regelansicht |
| `scripts/` | Training, Abbildungen, Screenshots, `.exe` |
| `docs/` | Messergebnisse, Gestaltung, Pläne, Abbildungen |

## Ergebnisse

**6-Bit-Multiplexer** (Nachweis, dass der Kern lernt): 100 % richtige Antworten nach 10.000
Problemen in allen 10 Seeds (gefordert: mindestens 95 % im Mittel).

**Flappy:** Der gespeicherte Stand erreicht auf allen 20 Test-Seeds die Grenze von 200
Rohren (gefordert: im Mittel mindestens 50). Der Zufallsagent schafft dort keines. Der Stand
entstand nach 90.000 von 200.000 Entscheidungen; ein Trainingslauf dauert 90 bis 142 s. Bis
zum Trainingsende geht die gute Strategie wieder verloren. Alle Messreihen:
[`docs/ergebnisse-phase2.md`](docs/ergebnisse-phase2.md).

### Warum Flappy nicht stabil gelernt wird

- **Die Strategie ist empfindlich:** Dreht man in nur einem der 24 Zustände die Aktion um,
  fallen 13 von 24 solchen Varianten unter 50 Rohre.
- **Explore-Rate:** Eine Q-Tabelle auf denselben Zuständen erreicht mit 0,5 in 46 % der
  Bewertungen 50 Rohre, mit 0,1 in 92 %. XCS: 11 % bzw. 20 %.
- **Verallgemeinerung:** XCS ohne `#`, Crossover, Mutation und Subsumption (p_explr 0,1)
  erreicht 73 %. Stabil nach der strengen Definition ist auch diese Variante nicht (0 von 5).

Die Abbildungen zeigen die Läufe mit p_explr = 0,5.

![Lernkurve](docs/abbildungen/1_lernkurve.png)
![Population](docs/abbildungen/2_population.png)
![Vergleich](docs/abbildungen/3_vergleich.png)
![Generalisierung](docs/abbildungen/4_generalisierung.png)
![Multiplexer](docs/abbildungen/5_multiplexer.png)

## Befehle

```powershell
uv run pytest                        # alle Tests, auch die Abnahmen (ca. 1 Minute)
uv run ruff check .                  # Lint
uv run mypy src tests scripts        # Typen
uv run python scripts/multiplexer.py # Multiplexer, schreibt results/multiplexer.csv
uv run python scripts/train.py --variant M1 --output results/multi  # Seeds 0-4, ca. 10 min
uv run python scripts/figures.py     # Abbildungen (braucht die beiden Läufe davor)
uv run python scripts/screenshots.py # Screenshots aller Ansichten
uv run python scripts/rules.py       # gelernte Regeln als Text
uv run python scripts/diagnose.py    # Ursachen der Instabilität, ca. 2 min
```

## Quelle und Grenzen

Butz, M. V. & Wilson, S. W. (2001). *An Algorithmic Description of XCS.* LNAI 1996, Springer.

**Der Volltext lag bei der Entwicklung nicht vor.** Der Kern wurde nach Sekundärquellen
umgesetzt; einige Details (vor allem die Startwerte der GA-Nachkommen) sind nicht am Original
geprüft. Siehe [`docs/paper-notes.md`](docs/paper-notes.md).

Schriften: Inter und JetBrains Mono, SIL Open Font License (`assets/fonts/`).
