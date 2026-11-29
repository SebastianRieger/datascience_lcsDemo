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
