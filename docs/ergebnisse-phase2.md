# Ergebnisse Phase 2 (Stand 30.11.2026)

## Zusammenfassung

- **Abnahme bestanden mit einem eingefrorenen Stand:** `assets/pretrained.json` erreicht auf
  allen 20 Test-Seeds die Grenze von 200 Rohren (gefordert: im Mittel ≥ 50). Zufallsagent
  auf denselben Seeds: 0.
- **XCS lernt diese Aufgabe nicht stabil.** Am Ende des Trainings erreicht keine Variante
  das Ziel verlässlich. Der ausgelieferte Stand ist ein Zwischenstand, der danach wieder
  verlernt wird.
- Auswahl: bester von 20 Bewertungspunkten des Laufs M1 (Seed 42), nach 90.000
  Entscheidungen. M1 wurde nach neun gemessenen Varianten gewählt, jeweils anhand der
  Validierungs-Seeds. Die Test-Seeds wurden erst für diese Wahl benutzt.
- Trainingsdauer M1, Seed 42: 200.000 Entscheidungen in 90 bis 142 s (je nach Parallellast).
- Im Vortrag nicht sagen: „XCS lernt Flappy zuverlässig“. Die Lernkurve zeigt Spitzen und
  Abstürze.

Ab hier folgen die Messrunden in zeitlicher Reihenfolge.

## Runde 1

**Keine der fünf vorab festgelegten Varianten erreicht die Abnahme.**

## Variantenvergleich

200.000 Entscheidungen je Seed, Seeds 0–4, Bewertung ohne Lernen auf den
Validierungs-Seeds 1000–1009. Die Test-Seeds wurden nicht benutzt.

| Variante | Rohre am Ende (je Seed) | bester Zwischenstand | Seeds ≥ 50 | Makro-Classifier am Ende | Episoden mit ≥ 1 Rohr | Laufzeit (5 Seeds, parallel) |
|---|---|---|---|---|---|---|
| B0 Vorgabe | 0 0 0 0 0 | 0,0 | 0/5 | 2 2 2 2 2 | 0,8 % | 163 s |
| L1 gamma 0,95 | 0 0 0 0 0 | 0,0 | 0/5 | 4 2 2 2 2 | 4,0 % | 165 s |
| L2 p_explr 0,1 | 0 0 0 0 0 | 0,3 | 0/5 | 2 2 2 2 2 | 2,4 % | 150 s |
| L3 beides | 0 0 0 0 0 | 0,0 | 0/5 | 2 2 2 3 2 | 0,7 % | 151 s |
| R1 Überleben 100 | 0 0 0 0 0 | 48,6 (Seed 3, einmalig) | 0/5 | 7 6 8 6 3 | 3,8 % | 198 s |

## Ursachenuntersuchung

Alle Messungen dieses Abschnitts sind Diagnosen mit Wegwerf-Skripten (je 1 Seed),
keine zusätzlichen Varianten. Am Projekt wurde nichts geändert.

**Beobachtung.** Bei B0 besteht die Population nach 2.000 Entscheidungen aus zwei Regeln,
`###### → springen` und `###### → nicht springen`, mit p = 0 und ε = 0. Der Zustand
spielt keine Rolle mehr.

| Prüfung | Ergebnis | Schluss |
|---|---|---|
| Q-Tabelle auf denselben 24 Zuständen, Reward wie B0, gamma 0,71, p_explr 0,5 | 187 Rohre nach 200.000 Entscheidungen (bei p_explr 0,1 bis 200) | Reward und Kodierung reichen zum Lernen |
| XCS-Kern ohne Verallgemeinerung (p_hash = mu = chi = 0, keine Subsumption), B0 | zwischenzeitlich 200 Rohre, am Ende 0; R1: bis 86 | Der Lernmechanismus funktioniert, ist hier aber instabil |
| ohne Action-Set-Subsumption | Zusammenfall langsamer, weiterhin 0 Rohre | Subsumption verschärft, ist nicht allein die Ursache |
| epsilon_0 = 1 | 0 Rohre | Hypothese „nur die Toleranz ist zu groß“ widerlegt |

**Ursache, soweit belegt.** Beim Explorieren liefert fast jede Entscheidung bei B0
denselben Reward 0. Eine Regel, die den Zustand ignoriert, sagt das fehlerfrei voraus und
ist damit für XCS „genau“, und zwar bei jeder Toleranz. XCS bevorzugt genaue allgemeine
Regeln und verdrängt die speziellen. Danach kann die Politik nicht mehr zwischen
Zuständen unterscheiden, sieht kaum noch Rohre und erhält erst recht keinen Reward.
Eine Q-Tabelle verallgemeinert nicht und behält die seltenen Signale.

**Vermutung, nicht belegt.** Bei R1 unterscheidet sich der Reward ebenfalls nur selten
(nur beim Absturz oder Passieren). Hinzu kommt, dass die 6 Bits kontinuierliche Physik
vergröbern: Dieselbe Regel und Aktion führt zu verschiedenen Ergebnissen, was den
Fehler auch für richtige Regeln erhöht.

## Zweite Runde (30.11.2026): ein Trainings-Seed, 42

Varianten und Berichtsgrößen standen vor der Messung fest (Plan, Commit `5f6ee56`).
Budget und Bewertung wie in Runde 1. **Ein Seed zeigt nicht, wie stark das Ergebnis vom
Zufall abhängt.** Die Test-Seeds wurden nicht benutzt.

| Variante | Rohre am Ende | bester Zwischenstand | letzte 10 Bewertungen ≥ 50 | Makro-Classifier am Ende | Laufzeit |
|---|---|---|---|---|---|
| B0 Vorgabe (Vergleich) | 0,0 | 0,0 | 0 | 2 | 35 s |
| N1 Belohnung auf Lückenhöhe | 0,0 | **186,9** nach 70.000 | 0 | 38 | 71 s |
| N2 abwechselnd Explore/Exploit | 0,0 | 0,0 | 0 | 2 | 33 s |
| N3 weniger Verallgemeinerung | 0,0 | 1,7 | 0 | 56 | 122 s |

**N1 lernt und verlernt wieder:** Bewertung nach 60.000 / 70.000 / 80.000 / 90.000
Entscheidungen: 0,0 / 186,9 / 3,7 / 0,0 Rohre.

Der beste N1-Stand (`results/seed42/N1/seed42_best.json`, nicht committet, aus Seed 42
reproduzierbar):
- 200 Rohre auf 9 von 10 Validierungs-Seeds, 69 auf einem.
- 36 Makro-Classifier, Anteil # 0,93, mittlerer Fehler 55 (über epsilon_0 = 10).
- Enthält die Regel `#1#### → springen` („unter der Mitte → springen“, p = 227, F = 0,50).
- `######` hat in beiden Aktionen zusammen 301 von 400 Mikro-Classifiern.
- Die Regelansicht (Sortierung nach Numerosity und Erfahrung) stimmt hier nur zu 23 % mit
  der ganzen Population überein. Die Sortierung muss überarbeitet werden.

## Dritte Runde (30.11.2026): Stabilisierung von N1, Seed 42

Vor der Messung festgelegt (Commit `9ddb9d5`).

| Variante (auf Basis N1) | Rohre am Ende | bester Zwischenstand | letzte 10 Bewertungen ≥ 50 | Laufzeit |
|---|---|---|---|---|
| M1 `beta = 0.05` | 0,0 | 200,0 nach 90.000 | 1 | 142 s |
| M2 `p_hash = 0.1`, keine Subsumption | 52,5 | 200,0 nach 50.000 | 1 | 184 s |
| M3 M1 und M2 | 0,0 | 196,6 nach 50.000 | 1 | 211 s |

**Keine Variante lernt stabil.** M2 liegt am Ende zwar über 50, aber nur an diesem einen
der letzten 10 Bewertungspunkte; das ist kein verlässlicher Erfolg.

Beste Zwischenstände (Validierungs-Seeds, Test-Seeds unbenutzt):

| Stand | bester Wert | Makro-Classifier | Anteil # | `######` (Mikro) | Regelansicht stimmt mit Population überein |
|---|---|---|---|---|---|
| N1 | 186,9 | 36 | 0,93 | 301 | 23 % |
| M1 | 200,0 | 79 | 0,70 | 3 | 73 % |
| M2 | 200,0 | 143 | 0,47 | 0 | 76 % |
| M3 | 196,6 | 146 | 0,50 | 0 | 79 % |

## M1 mit den Seeds 0–4 (für die Abbildungen)

| Seed | bester Zwischenstand | nach Entscheidungen | Rohre am Ende | letzte 10 Bewertungen ≥ 50 |
|---|---|---|---|---|
| 0 | 200,0 | 60.000 | 0,0 | 0 |
| 1 | 200,0 | 70.000 | 0,0 | 0 |
| 2 | 126,1 | 100.000 | 0,0 | 0 |
| 3 | 200,0 | 90.000 | 0,0 | 0 |
| 4 | 200,0 | 30.000 | 0,9 | 2 |

Das Muster aus Seed 42 wiederholt sich: Eine gute Strategie wird gefunden (4 von 5 Seeds
bis 200 Rohre) und nicht gehalten.

## Regelansicht

Kompaktierung durch Streichen: Regeln mit kleinster Numerosity und Erfahrung zuerst; eine
Regel fällt weg, wenn sich in keinem besuchten Zustand die gewählte Aktion ändert.
Ergebnis für `pretrained.json`: **20 von 79** Makro-Classifiern, die allein 200 Rohre auf
den Validierungs-Seeds fliegen. Gilt für die 21 dort besuchten Zustände.

Zwei frühere Fassungen (die 8 „wichtigsten“ Regeln) sind verworfen: Ihre Auswahl stimmte zu
73 bzw. 80 % mit der Population überein, flog allein aber nur 0 bis 5 Rohre.

Eine Regel sagt einen Payoff voraus, sie ist kein Befehl. Dieselbe Bedingung kann mit
beiden Aktionen vorkommen; die Anzeige muss p mitzeigen.

## Warum das Lernen nicht stabil ist: Vermutungen, nicht belegt

- **Gemessen:** 91,5 % der 10.832 Trainingsepisoden von M1 (Seed 42) schaffen 0 Rohre,
  0,7 % zwei oder mehr, höchstens 4. XCS trainiert also fast nur den Anflug auf das erste
  Rohr, wird aber über 200 Rohre bewertet.
- **Gemessen:** Wichtige Regeln haben ε zwischen 50 und 77, weit über epsilon_0 = 10.
- **Vermutung:** Die 6 Bits vergröbern die Physik, dadurch streuen die Rewards, keine
  Nische wird „genau“, und GA und Deletion verschieben die Politik fortlaufend.
- **Nicht getestet:** ein **größeres** epsilon_0 (getestet wurde nur 1) und weniger
  Exploration je Episode.

## Einschränkung der Diagnosen

Die Messungen mit Q-Tabelle, „XCS ohne Verallgemeinerung“, ohne Action-Set-Subsumption und
epsilon_0 = 1 stammen aus Wegwerf-Skripten, die nicht im Repository liegen. Sie sind aus dem
Repository nicht reproduzierbar.

## Vierte Runde (30.11.2026): Suche nach stabilem Lernen

Vor der Messung festgelegt (Commits `f8aa58d`, `902b2b6`). Seeds 0–4, 200.000
Entscheidungen. **Stabil** = ein Seed erreicht an allen letzten 10 Bewertungspunkten ≥ 50.

| Variante (auf Basis M1) | stabile Seeds | Seeds ≥ 50 am Ende | Bewertungen ≥ 50 gesamt | zweite Hälfte |
|---|---|---|---|---|
| M1 (Vergleich) | 0/5 | 0/5 | 11 % | 4 % |
| S1 `epsilon_0 = 50` | 0/5 | 0/5 | 1 % | 0 % |
| S2 `p_explr = 0.1` | 0/5 | 1/5 | 20 % | 24 % |
| S3 ab der Hälfte ohne GA und Exploration | 0/5 | 0/5 | 15 % | 12 % |
| S4 S2 und S3 | 0/5 | 1/5 | 12 % | 8 % |

**Ergebnis: Keine Variante lernt stabil.** `assets/pretrained.json` bleibt unverändert.

- S1 widerlegt die Vermutung, ein größeres epsilon_0 helfe: Die Population fällt auf 2 bis 6
  Regeln zusammen.
- Auch **ohne GA und ohne Exploration** (S3, S4) schwankt die Politik weiter. Umbau der
  Regeln ist also nicht die alleinige Ursache; die laufenden Parameter-Updates genügen.
- Vermutung, nicht belegt: Weil die 6 Bits den Zustand vergröbern, hängen die Vorhersagen
  davon ab, welche Situationen zuletzt auftraten, und die gierige Wahl kippt.

**Entscheidung (30.11.2026):** Es bleibt beim ausgelieferten M1-Stand. Weitere
Stabilisierungsversuche unterbleiben. In der Vorführung wird nicht live trainiert, um einen
guten Agenten zu erzeugen.

## Fünfte Runde (30.11.2026): Explore-Rate, vorab festgelegt

Anlass: Rückmeldung, die Explore-Rate sei zu hoch. Bei `p_explr = 0.5` und zwei Aktionen
weicht jede vierte Entscheidung zufällig von der besten ab, also etwa fünfmal je Rohr
(ein Rohr alle 20 Entscheidungen). Bei 0,1 ist es einmal, bei 0,02 etwa jedes fünfte Rohr.

Basis M1, Seeds 0–4, 200.000 Entscheidungen, Bewertung wie bisher auf den
Validierungs-Seeds. Die Test-Seeds bleiben unbenutzt.

| Variante | Änderung | Zweck |
|---|---|---|
| M1, S2 | `p_explr` 0,5 bzw. 0,1 (schon gemessen) | Vergleich |
| E1 | `p_explr = 0.05` | kleinere Explore-Rate |
| E2 | `p_explr = 0.02` | kleinere Explore-Rate |
| V0 | `p_explr = 0.1`, `p_hash = mu = chi = 0`, keine Subsumption | Kontrolle: liegt es an der Verallgemeinerung? |

Auswahlregel für `p_explr`: höchster Anteil der Bewertungen ≥ 50 in der zweiten Hälfte
unter 0,5 / 0,1 / 0,05 / 0,02; bei Gleichstand mehr stabile Seeds. V0 steht nicht zur Wahl.

### Ergebnis der fünften Runde

| Variante | stabile Seeds | Seeds ≥ 50 am Ende | Bewertungen ≥ 50 gesamt | zweite Hälfte |
|---|---|---|---|---|
| M1 (`p_explr` 0,5) | 0/5 | 0/5 | 11 % | 4 % |
| S2 (0,1) | 0/5 | 1/5 | 20 % | 24 % |
| E1 (0,05) | 0/5 | 1/5 | 20 % | 14 % |
| E2 (0,02) | 0/5 | 0/5 | 8 % | 4 % |
| V0 (0,1, ohne Verallgemeinerung) | 0/5 | 4/5 | 73 % | 66 % |

Nach der Auswahlregel: **`p_explr = 0.1`**. Kleiner ist nicht besser. Die Demo lernt jetzt mit
0,1; `assets/pretrained.json` (trainiert mit 0,5) bleibt unverändert.

## Ursachen, jetzt gemessen (`scripts/diagnose.py`)

1. **Kleine Fehler sind fatal.** Wird die gespeicherte Strategie in einem einzigen Zustand
   umgedreht, liegen 13 von 24 Varianten unter 50 Rohren.
2. **Die Explore-Rate bestimmt, was gelernt wird**, auch ohne XCS:

   | Q-Tabelle, 24 Zustände | Bewertungen ≥ 50 | zweite Hälfte | stabile Seeds |
   |---|---|---|---|
   | 0,5, beta 0,05 | 46 % | 48 % | 0/5 |
   | 0,5, Mittelwert | 36 % | 20 % | 1/5 |
   | 0,1, beta 0,05 | 92 % | 92 % | 2/5 |
   | 0,1, Mittelwert | 97 % | 100 % | 5/5 |

3. **Die Verallgemeinerung kostet am meisten** (V0 gegen S2: 73 % gegen 20 %). Korrektur
   (01.12.2026): V0 wirkt im Wesentlichen nur über das fehlende `#`. Ohne `#` haben alle Regeln
   eines Action Sets dieselbe Bedingung, Crossover und Subsumption können dann nichts ändern.
   Daneben schaltet `mu = 0` auch die Mutation der Aktion ab.

Deutung, nicht eigens belegt: Die 6 Bits vergröbern die Physik, deshalb streuen die Payoffs.
Mit Fehlern weit über epsilon_0 ist keine Regel genau, und allgemeine Regeln mischen Zustände,
die verschiedene Aktionen brauchen. Die Lücke zur Q-Tabelle stützt das.

## Sechste Runde (01.12.2026): Mittelweg, vorab festgelegt

H1 = M1 mit `p_explr = 0.1`, `p_hash = 0.1`, ohne beide Subsumptionen (entspricht M2 mit
kleinerer Explore-Rate). Frage: Bleibt ein Teil der lesbaren Regeln bei deutlich mehr Stabilität?
Seeds 0–4, 200.000 Entscheidungen, Validierungs-Seeds, Test-Seeds unbenutzt.
Vergleich: S2 (20 % / 24 %) und V0 (73 % / 66 %). Berichtet werden dieselben Größen wie in
Runde 5 sowie der Anteil `#`. An der Demo ändert sich durch das Ergebnis nichts ohne Rückfrage.

### Ergebnis der sechsten Runde

| Variante | stabile Seeds | Seeds ≥ 50 am Ende | Bewertungen ≥ 50 gesamt | zweite Hälfte | Anteil `#` | Makro-Classifier |
|---|---|---|---|---|---|---|
| S2 | 0/5 | 1/5 | 20 % | 24 % | 57 % | 144 |
| H1 (Mittelweg) | 0/5 | 2/5 | 17 % | 18 % | 47 % | 180 |
| V0 | 0/5 | 4/5 | 73 % | 66 % | 0 % | 44 |

`#` und Regelzahl: Mittel über die besten Stände je Seed.

**Der Mittelweg hilft nicht.** H1 liegt trotz weniger `#` nicht über S2. Dass am Ende 2 statt
1 Seed über 50 liegen, ist bei 5 Seeds kein belastbarer Unterschied. Die Demo bleibt unverändert.
