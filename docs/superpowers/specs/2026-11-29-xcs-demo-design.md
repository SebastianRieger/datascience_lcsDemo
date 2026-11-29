# Design: Interaktive XCS-Demo „Flappy“

Stand: 29.11.2026. Vortrag: 09.12.2026. Verbindliche Projektregeln stehen in `CLAUDE.md`.
Mit **(Setzung)** markierte Punkte hat Claude festgelegt, nicht der Auftraggeber. Bitte prüfen.

## 1. Absicht

Drei Personen halten je 5 Minuten über Learning Classifier Systems.

- Person 1 führt in Reinforcement Learning ein und nutzt Screenshots als Beispiel.
- Person 2 vertieft XCS und nutzt Abbildungen und Screenshots aus dem Schrittmodus.
- Person 3 führt live vor: Zufallsagent, Schrittmodus, trainierter Agent mit Lernkurve,
  gelernte Regeln, Fazit. Gesamtdauer unter 5 Minuten.

Die Demo soll zeigen, dass XCS lernt und dass seine Regeln lesbar sind.

## 2. Ziele und Nicht-Ziele

**Ziele**
- XCS nach Butz & Wilson, „An Algorithmic Description of XCS“.
- Jede Codezeile ist im Vortrag begründbar.
- Begriffe in der Demo sind dieselben wie bei Person 2.
- Lesbar auf dem Beamer, reproduzierbar auf der Bühne.

**Nicht-Ziele**
- Keine Features außerhalb des Auftrags.
- Keine Effekte, die keinem Vortragsteil dienen.
- Keine Geschwindigkeitsoptimierung, die die Erklärbarkeit verschlechtert.

**Gescheitert wäre das Projekt, wenn**
- die Anzeige etwas anderes zeigt, als der Algorithmus tatsächlich rechnet,
- Parameter oder Reward ohne Dokumentation angepasst werden,
- die Live-Vorführung vom Zufall abhängt.

## 3. Randbedingungen

- Python 3.12, uv, Windows. `uv` ist noch nicht installiert (Installation per winget).
- Laufzeit: nur pygame-ce, numpy, matplotlib, pytest. Entwicklung: ruff, mypy.
- Zufall nur über einen übergebenen `numpy.random.Generator`.
- Code englisch, UI-Texte deutsch.
- Mindestschrift 18 px, 1280×720 und 1920×1080.
- 10 Tage bis zum Vortrag, nach jeder Phase ein OK.

## 4. Betrachtete Ansätze

### Bauweise des XCS-Kerns
| Ansatz | Dafür | Dagegen |
|---|---|---|
| **1 Funktionen wie im Paper** | Code und Paper nebeneinander lesbar, einzeln testbar | reine Python-Schleifen, langsamer |
| 2 Population als numpy-Arrays | schneller | schwer erklärbar, weit weg vom Paper |
| 3 XCS-Klasse mit Methoden | bequemer Aufruf | gemeinsamer Zustand, schwerer isoliert zu zeigen |

**Gewählt: 1.** Erklärbarkeit ist Pflicht, die Probleme sind klein.

### Zustandskodierung
| Ansatz | Dafür | Dagegen |
|---|---|---|
| **A Stufenkodierung, 6 Bits** | jeder zusammenhängende Bereich ist mit `#` ausdrückbar | manche Muster kommen nie vor |
| B kompakt, 5 Bits | kürzere Regeln | manche Bereiche brauchen mehrere Regeln |
| C ein Bit pro Stufe | leicht vorzulesen | fast alle Muster unmöglich |

**Gewählt: A.**

### Umgang mit dem Reward
| Ansatz | Dafür | Dagegen |
|---|---|---|
| A nur Lernparameter ändern | einfache Reward-Erklärung | Abweichung vom Literaturwert |
| B nur Reward verdichten | lernt vermutlich leichter | gibt einen Teil der Lösung vor |
| **C beides messen, nach Daten entscheiden** | am besten belegt | kostet mehr Zeit |

**Gewählt: C.**

### Match Set im Regelpanel
**Gewählt:** Standardansicht mit den wichtigsten Regeln und Sammelzeile, per Taste
vollständig aufklappbar und blätterbar. Verworfen: immer seitenweise (Bühnenzeit),
kleinere Schrift (verletzt die 18-px-Regel).

## 5. Aufbau

```
src/lcs_demo/
  xcs/      config, classifier, matching, prediction, update, ga, deletion,
            subsumption, agent (Ablauf), trace, persistence
  env/      multiplexer, flappy, encoding (Bits und Klartext)
  ui/       pygame
  style.py
scripts/    train.py, figures.py, screenshots.py
tests/
assets/     pretrained.json, Schrift
```

### 5.1 XCS-Kern
- `Classifier` und `Config` sind dataclasses. Parameternamen wie im Paper.
- Die Prozeduren heißen wie im Paper und sind einzelne Funktionen. Jeder Docstring
  nennt den Abschnitt der verwendeten Fassung.
- Single-Step und Multi-Step.
- Jeder Lernschritt liefert ein **Protokoll** (`trace`): Zustand, Match Set,
  Prediction Array, gewählte Aktion, Action Set, aktualisierte Classifier mit Werten
  vorher und nachher, Covering ausgelöst, GA ausgelöst. Die Oberfläche zeigt nur dieses
  Protokoll und rechnet nichts selbst.
- Multi-Step: Nach Schritt t wird das Action Set von t−1 aktualisiert, beim
  Episodenende zusätzlich das letzte. Das Protokoll sagt, welches Set gemeint ist.
- JSON mit Format-Version, Config, Zeitzähler und Classifiern.
- Umgebungen haben eine gemeinsame Schnittstelle: Zustand als String aus 0/1,
  Aktion ausführen, Reward und Episodenende zurückgeben.

### 5.2 Multiplexer (Abnahme Phase 1)
6 Bits, Single-Step, Reward 1000 oder 0. **(Setzung)** N = 400, ein in der Literatur
üblicher Wert für diese Größe; wird beim Planen am Paper bzw. an der Quelle geprüft.
Abnahme: Exploit-Genauigkeit ≥ 95 % nach 10.000 Explore-Problemen, Mittel über 10 Seeds.

### 5.3 Flappy-Umgebung
Eigene Umgebung ohne Rendering, fester Zeitschritt, deterministisch mit Seed.
Entscheidung alle k = 4 Frames. Aktionen: 0 nicht springen, 1 springen.

| Bit | Frage (1 = ja) |
|---|---|
| 1 | unter der Oberkante der Lücke? |
| 2 | unter der Mitte der Lücke? |
| 3 | unter der Unterkante der Lücke? |
| 4 | fällt? |
| 5 | fällt schnell? |
| 6 | Rohr nah? |

Von 64 Mustern kommen 4 × 3 × 2 = 24 vor.

- **(Setzung)** Maßgeblich ist die Mitte des Vogels. „Nächstes Rohr“ ist das erste,
  dessen Hinterkante noch nicht passiert ist. Die Schwellen für „fällt schnell“ und
  „nah“ sind konfigurierbar und werden im Phase-2-Plan begründet.
- **(Setzung)** Episoden haben eine Obergrenze an Rohren, damit Training und Test enden.
  Sie liegt deutlich über 50 und wird mit den Messwerten genannt. Das Erreichen der
  Grenze zählt nicht als Absturz.

### 5.4 Reward-Verfahren
1. Vorgabe messen: Rohr = 1000, Absturz = 0 mit Episodenende, sonst 0; Parameter aus
   der Literatur. Trainingsbudget, Seeds und Abbruchkriterium werden **vor** der
   Messung im Phase-2-Plan festgeschrieben.
2. Wird die Abnahme (im Mittel ≥ 50 Rohre über 20 Test-Seeds) verfehlt: Ursache
   untersuchen, dann mit gleichen Seeds und gleichem Budget vergleichen:
   (a) Lernparameter einzeln ändern, zuerst gamma; (b) dichterer Reward.
3. Zahlen vorlegen, der Auftraggeber entscheidet.

Risiko: Bei angenommenen 20 Entscheidungen zwischen zwei Rohren ist
1000 · 0,71^20 ≈ 1 und liegt unter epsilon_0 = 10. Das ist eine Rechnung, keine Messung.

### 5.5 Skripte und Abbildungen
- `train.py`: mehrere Seeds, CSV je Episode (Seed, Episode, Rohre, Populationsgröße,
  mittlerer Fehler, Anteil #), beste Population nach `assets/pretrained.json`.
  **(Setzung)** „Beste“ wird auf eigenen Validierungs-Seeds bestimmt, nicht auf den
  20 Test-Seeds der Abnahme.
- Kompaktierte Regelansicht nach Numerosity und Erfahrung als lesbarer Text.
- `figures.py`: die fünf Abbildungen aus dem Auftrag, 16:9, SVG und PNG mit 200 dpi,
  Titel nennt die Aussage, farbenblindfreundlich, Stil aus `style.py`.
- `screenshots.py`: Spielfeld mit Sensoren, Schrittmodus mit Match Set und Action Set.

### 5.6 Oberfläche
Links Spielfeld mit sichtbaren Sensoren, rechts Regelpanel, unten Live-Lernkurve.
Die genaue Skizze wird in Phase 4 vorgelegt und freigegeben.

- Modi [1] Zufallsagent, [2] Schrittmodus, [3] trainierter Agent.
- Schrittmodus: Leertaste = eine Entscheidung (k Frames). Fester Seed. Option mit
  vorbereiteter Population, in der Covering und GA sichtbar werden.
- Regelpanel: wie in Abschnitt 4. **(Setzung)** [M] klappt auf, Pfeil hoch/runter
  blättert. Die Sammelzeile zeigt je Aktion Anzahl, fitnessgewichtetes p und Summe F
  der übrigen Regeln.
- [G] gelernte Regeln, [V] Vortragsmodus (Pfeil rechts/links, 5 Schritte,
  Fortschrittsanzeige, jeder Schritt startet gleich).
- [R] Reset, [+]/[-] Tempo, [E] Explore/Exploit, [T] Training im Hintergrund,
  [S] speichern, [F] Vollbild, [H] Hilfe.
- **(Setzung)** Die Lernkurve in Modus 3 zeigt den gespeicherten Verlauf des
  Trainingslaufs zu `pretrained.json`, bei [T] den laufenden.

## 6. Prüfung

- Testgetrieben für `xcs/` und `env/`: Matching mit #, Covering, Subsumption, Deletion,
  Update-Formeln an nachgerechneten Beispielen, Determinismus bei gleichem Seed.
- Je Phase: pytest, ruff, mypy, Bericht mit Belegen und benutzten Skills.
- Phase 6: Screenshots aller Modi und Schritte in beiden Auflösungen, Dauer je
  Vortragsschritt, Frame-Zeiten für 60 fps, Code-Review, deutsches README.
  PyInstaller-.exe optional.

## 7. Zeitplan **(Setzung)**

| Phase | fertig bis |
|---|---|
| 1 XCS-Kern | 30.11. |
| 2 Flappy und Training | 02.12. |
| 3 Abbildungen | 03.12. (Person 2 braucht sie) |
| 4 Gestaltung | 04.12. |
| 5 Oberfläche | 06.12. |
| 6 Feinschliff | 07.12. |
| Puffer und Probe | 08.12. |

Reicht die Zeit nicht, entfällt zuerst die optionale .exe. Weitere Kürzungen nur nach
Rückfrage.

## 8. Offene Punkte

| Punkt | Nötig bis |
|---|---|
| Volltext von Butz & Wilson (PDF unter `docs/` oder frei verfügbare Fassung) | Phase-1-Plan |
| Begriffsliste oder Folien von Person 2 | Phase 4 |
| Freigabe der Bildschirmskizze | Phase 4 |
| Inhalt der Fazit-Folie | Phase 5 |

## 9. Der Umsetzung überlassen

Interne Aufteilung der Funktionen auf Dateien, Hilfsfunktionen, Testaufbau,
Physikkonstanten (im Phase-2-Plan begründet), Farbwerte (Phase 4, mit `dataviz`).
