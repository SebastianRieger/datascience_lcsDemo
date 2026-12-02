# Design: Demo in einfacher Sprache erklären

Stand: 2026-12-02 · Status: Entwurf, wartet auf OK

## Anlass und Ziel
Wunsch: „Mach die Demo so, dass man LCS damit versteht. Erkläre alles relativ einfach.“
Wer den Vortrag (09.12.2026, 3 × 5 Minuten) sieht, soll nachvollziehen, wie ein LCS lernt.
Das Publikum kennt maschinelles Lernen grob, aber kein LCS.

Heute stehen im Schrittmodus und in Modus 3 gleichzeitig Fachbegriffe (Match Set, Action Set,
Prediction Array, Payoff, ε, F, num, Covering, Subsumption, „#“), vier Zahlenspalten und eine
dreizeilige Legende auf dem Bildschirm. Die Stufen des Schrittmodus sagen nicht in einem Satz,
was gerade passiert und warum.

## Ziele
- Jeder Begriff ist im Moment des Sehens in Alltagssprache erklärt.
- Der Schrittmodus erzählt je Stufe einen Satz und zeigt nur, was in dieser Stufe gebraucht wird.

## Nicht-Ziele
- Kein Eingriff in `src/lcs_demo/xcs/` und `src/lcs_demo/env/`. Der Algorithmus bleibt unverändert.
- Keine neuen Parameter, keine neuen Effekte, keine Animationen.
- Kein Grundkurs zu Reinforcement Learning.
- Kein neuer Einstiegsbildschirm „Was ist eine Regel?“ (zuerst erwogen, auf Wunsch gestrichen).

## Anti-Ziel
Vereinfachen darf nichts fachlich Falsches sagen. Ein Satz, der kürzer, aber falsch ist, zählt als Fehler.

## Rahmen (aus CLAUDE.md, gilt weiter)
Mindestschrift 18 px, hoher Kontrast, wenige Farben mit fester Bedeutung (Blau = vom Agenten gewählt,
Orange = Änderung), Monospace für Bitstrings und Regeln, keine Verläufe oder Emojis, sauber bei
1280×720 und 1920×1080, UI-Texte Deutsch, Texte zentral in `ui/texts.py`, nur pygame-ce und
bestehende Abhängigkeiten, 60 fps in Modus 3 bleiben erhalten.

## Ansätze
- **A, nur Klartext-Schicht:** wenig Risiko, aber der Bildschirm bleibt voll.
- **B, Klartext plus geführter Schrittmodus:** Empfehlung der Beratung.
- **C, B plus Einstiegsbildschirm „Was ist eine Regel?“:** zuerst gewählt, dann gestrichen („doch ohne 3“).

Gewählt: **B** plus Vortragsschritt zum Verlernen (Teil 3).

## Entscheidungen

### Teil 1: Klartext-Schicht
Deutsche Alltagsbezeichnung zuerst, der Paper-Begriff klein dahinter. Vorschlag (Feinwortlaut
entscheidet der Umsetzer, Länge der Spaltenköpfe beachten):

| Paper | Anzeige |
|---|---|
| Match Set | Passende Regeln (Match Set) |
| Action Set | Regeln der gewählten Aktion (Action Set) |
| Prediction Array | Vorhersage je Aktion (Prediction Array) |
| p / ε / F / num | Erwartung / Fehler / Vertrauen / Kopien (Symbol bleibt als Zusatz erkennbar) |
| # | „egal“ |
| Covering | neue Regel erfunden (Covering) |
| GA | neue Regeln durch Kreuzung und Mutation (GA) |
| Subsumption | überflüssige Regel entfernt (Subsumption) |

- Die dreizeilige Legende entfällt. Die Beschriftung selbst erklärt, dazu je Stufe eine Zeile (Teil 2).
- Gilt für Schrittmodus, Modus 3, Regelansicht (G), Parameter (K) und Hilfe.
- Die Paper-Begriffe bleiben sichtbar, weil Rückfragen aus dem Publikum sie nutzen.

### Teil 2: Geführter Schrittmodus
Je Stufe ein großer Satz (mindestens 22 px) unter der Zustandszeile:

| Stufe | Satz (Richtung) | Sichtbare Spalten |
|---|---|---|
| 1 Zustand | Das sieht der Vogel: sechs Ja/Nein-Fragen | – |
| 2 Passende Regeln | Diese Regeln passen zur Situation | keine Zahlen |
| 3 Vorhersage und Wahl | Jede Regel schätzt, wie viel Reward ihre Aktion bringt. Wer mehr Vertrauen hat, zählt mehr. | Erwartung, Vertrauen, Kopien |
| 4 Reward und Update | Das Ergebnis weicht von der Schätzung ab, also werden die Regeln angepasst | zusätzlich Fehler, Vorher → Nachher |
| 5 GA | Gute Regeln bekommen Nachkommen, schlechte werden verdrängt | wie Stufe 4 |

- Die Update-Formel bleibt, bekommt aber einen Satz in Worten davor.
- Außerhalb des Schrittmodus (Modus 3) sind alle Spalten sichtbar, die Sätze entfallen.
- Die Spaltenzuordnung ist ein Vorschlag: der Umsetzer prüft sie am Screenshot.

### Teil 3: Vortragsschritt „Warum verlernt der Agent?“
Anlass: Die Lernkurve in Schritt 4 zeigt Spitzen und Abstürze, und das Fazit nennt „Hier nicht stabil
gelernt“. Das Publikum fragt dann zwangsläufig, warum. Bisher beantwortet das nur die README.

Neuer Vortragsschritt direkt nach „Trainierter Agent“ (aus 6 werden 7 Schritte; „Gelernte Regeln“
und „Fazit“ rücken auf 6 und 7). Textbildschirm mit vier kurzen Punkten, je mit Kennzeichnung
**gemessen** oder **Deutung**. Quelle der Zahlen ist `docs/ergebnisse-phase2.md`.

| Punkt (einfach) | Beleg | Kennzeichnung |
|---|---|---|
| Die Regeln lernen bei jeder Entscheidung weiter und ändern dabei ihre Werte | Auch ohne GA und ohne Exploration schwankt das Verhalten weiter (Runde 4, S3/S4) | gemessen |
| Die beiden Aktionen liegen oft fast gleichauf (z. B. 289,8 zu 289,7), eine winzige Änderung dreht die Wahl | Wird die Strategie in einem einzigen Zustand umgedreht, liegen 13 von 24 Varianten unter 50 Rohren | gemessen |
| Sechs Ja/Nein-Fragen vergröbern die Welt: gleiche Regel, gleiche Aktion, verschiedene Ergebnisse. Darum ist keine Regel „genau“. | Wichtige Regeln haben einen Fehler von 50 bis 77 (Grenze für „genau“: 10); die Q-Tabelle auf denselben Zuständen bleibt stabiler | Deutung, nicht eigens belegt |
| Allgemeine Regeln mit „egal“ (#) mischen Zustände, die verschiedene Aktionen brauchen | Ohne `#`: 73 % der Bewertungen ≥ 50 Rohre, mit `#`: 20 % (V0 gegen S2) | gemessen (Wirkung), Mechanismus Deutung |

- Schlusszeile: Der gezeigte Agent ist ein ausgewählter Zwischenstand, kein stabil gelernter.
- Nicht behaupten: „XCS kann das nicht“. Gemessen ist nur: Mit diesen sechs Bits und diesen
  Parametern lernt XCS hier nicht stabil. Die Q-Tabelle auf denselben Zuständen zeigt, dass die
  Aufgabe lösbar ist.
- Keine neuen Messungen für diesen Schritt. Gezeigt wird nur, was in `ergebnisse-phase2.md` steht.
- Satzlänge, Reihenfolge und Layout entscheidet der Umsetzer, Mindestschrift 18 px.
- Der Vortragsmodus-Zähler, die Tests (`PRESENTATION_STEPS`) und die README-Tabelle werden angepasst.

## Dem Umsetzer überlassen
Feinwortlaut, Spaltenbreiten, Tastenbelegung, Layout-Details, Tests und Screenshots in beiden
Auflösungen. Tests prüfen die Texte und die Sichtbarkeit je Stufe (`tests/test_clarity.py`
erweitern). Die Screenshots in `docs/screenshots/` werden neu erzeugt. Phasenbericht mit Skills.
