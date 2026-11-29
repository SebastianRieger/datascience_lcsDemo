# Abgleich mit Butz & Wilson

**Das Paper selbst lag nicht vor** (kein Zugriff, keine freie Fassung gefunden).
Bibliografie: Butz, M. V. & Wilson, S. W. (2001). An Algorithmic Description of XCS.
LNAI 1996, Springer, S. 253–272. Zeitschriftenfassung: Soft Computing 6 (2002), 144–153.

Geprüft wurde gegen Sekundärquellen:

- **[B04]** Butz, Kovacs, Lanzi, Wilson (2004): Toward a Theory of Generalization and
  Learning in XCS. IEEE Trans. Evol. Comp. 8(1). Mitautoren sind Butz und Wilson.
  https://uni-tuebingen.de/fileadmin/Uni_Tuebingen/Fakultaeten/InfoKogni/WSI/KogModel/ext00209/user_upload/Publications/2004/ButzKovacsLanziWilson2004TowardsATheoryOfGeneralizationAndLearningInXCS.pdf
- **[H]** hosford42/xcs, öffentliche Python-Implementierung, die auf das Paper verweist
  (kein Anspruch auf zeilengenaue Umsetzung).
  https://raw.githubusercontent.com/hosford42/xcs/master/xcs/algorithms/xcs.py

| Nr. | Punkt | Stand | Umsetzung |
|---|---|---|---|
| V1 | erst p, dann ε mit neuem p | belegt [B04] (Text), [H] | wie angenommen |
| V2 | Werte der GA-Kinder | **nur [H]** | p, ε = Elternmittel; F = 0,1 · Elternmittel; auch ohne Crossover. Abweichung vom Plan: kein Faktor 0,25 auf ε |
| V3 | p_I, epsilon_I, F_I | **nur [H]** | je 0,00001 (Plan: 0 / 0 / 0,01) |
| V4 | p_explr = 0,5; theta_mna = Zahl der Aktionen | belegt [H], theta_mna auch [B04] | wie angenommen; beide Subsumptionen an (nicht eigens belegt) |
| V5 | GA, wenn mittlere Zeit seit letztem GA > theta_GA | belegt [B04], [H] | wie angenommen |
| V6 | Roulette-Rad, Nischenmutation | belegt [B04] | Zwei-Punkt-Crossover und Aktionsmutation **nicht belegt** |
| V7 | Deletion-Vote | belegt [H], qualitativ [B04] | wie angenommen: as · n |
| V8 | N = 400 für den 6-Multiplexer | **nicht belegt** | Setzung |
| – | exp neuer Classifier = 0 | belegt [B04] | wie angenommen |

**Abschnittsnummern** des Papers sind ohne den Text unbekannt. Die Docstrings nennen
stattdessen den Namen der Prozedur im Paper. Sobald das PDF vorliegt: Nummern ergänzen
und V2, V3, V6, V8 prüfen.
