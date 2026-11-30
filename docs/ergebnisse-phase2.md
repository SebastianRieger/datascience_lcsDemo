# Ergebnisse Phase 2 (Zwischenstand 29.11.2026)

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
