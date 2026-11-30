# Gestaltung der Demo (Phase 4, Vorschlag zur Freigabe)

Richtung: ruhig, analytisch, wie ein Messinstrument. Heller Grund, wenige Farben, keine
Verläufe, Partikel, Wackeleffekte oder Emojis. Begriffe wie im Auftrag (die Begriffsliste
von Person 2 liegt nicht vor).

## Bildschirmaufbau

![Schrittmodus bei 1280×720](gestaltung/skizze_schrittmodus.png)

Die Skizze ist in Originalgröße (1280×720) gezeichnet, mit Werten aus einem echten
Lernschritt der gespeicherten Population. 1920×1080 ist dasselbe Bild mal 1,5.

| Bereich | Lage (1280×720) | Inhalt |
|---|---|---|
| Kopfzeile | oben, 48 px | Modus, Schritt, Seed, Explore/Exploit, Tempo, Vortragsfortschritt, [H] |
| Spielfeld | links, 412×515 | Rohre, Vogel, die drei Höhengrenzen, Schwelle „Rohr nah“ |
| Regelpanel | rechts, 816 breit | Zustand, Match Set, Prediction Array, Update, GA/Covering |
| Lernkurve | unten, 138 px | gespeicherter Trainingsverlauf mit Marke am verwendeten Stand |

**Match Set:** je Aktion die 3 Regeln mit der höchsten Fitness und eine Sammelzeile
(fitnessgewichtetes p, Summe F und num). Damit lässt sich das Prediction Array nachrechnen.
[M] zeigt alle Regeln, Pfeil hoch/runter blättert.

## Farben und ihre Bedeutung

| Farbe | Bedeutung |
|---|---|
| Blau `#1b64be`, dazu Hellblau `#dce8f7` | **was der Agent gewählt hat:** Action Set (Fläche und Balken), gewählte Aktion (gefüllt) |
| Orange `#c4500f` | **was sich nach dem Reward ändert:** Update, GA, Covering |
| Schwarz, Grau | alles Übrige; das Match Set ist die Tabelle selbst und hat keine eigene Farbe |

Keine Bedeutung hängt nur an der Farbe: Action Set und gewählte Aktion sind beschriftet.
Kontraste: Text auf Hellblau 14,2 : 1, Blau auf Hellblau 4,7 : 1, Orange auf Weiß 4,7 : 1.

## Schrift

Inter (Text), JetBrains Mono (Bitstrings, Regeln, Zahlen). 18 px Mindestgröße, 22 px für
den Modusnamen, 24 px für den Zustand. In der Umsetzung stehen alle Zahlen in festen Spalten.

## Modi

| Modus | Regelpanel | Besonderheit |
|---|---|---|
| [1] Zufallsagent | Zustand, Aktion, Reward, Zähler „Rohre“ und „Abstürze“ | Begriffe für Person 1, keine Regeln |
| [2] Schrittmodus | wie Skizze | Leertaste = eine Entscheidung |
| [3] Trainierter Agent | wie Skizze ohne Update und GA | läuft, ohne zu lernen |

## Ansicht „Gelernte Regeln“ [G]

```
Gelernte Regeln                                    20 Regeln genügen für das Verhalten

  Untere Lückenhälfte      → springen          erwarteter Payoff 321
  Unter der Mitte          → springen          erwarteter Payoff 306
  Unter der Lücke          → nicht springen    erwarteter Payoff 199

  Beispiel: unter der Lücke · fällt schnell · Rohr nah
  Alle passenden Regeln zusammen:   springen 277   |   nicht springen 243   → springen

  [M] alle 20 Regeln
```

Eine Regel ist kein Befehl, sie sagt einen Payoff voraus. Entschieden wird erst im
Prediction Array über **alle** passenden Regeln. Deshalb steht unter den Einzelregeln ein
vollständig gerechnetes Beispiel. Einzelne Regeln dürfen nicht gegeneinander aufgerechnet
werden: 306 gegen 199 klingt deutlich, im Prediction Array liegen die beiden Aktionen
unter der Lücke nur 8 bis 34 Punkte auseinander.

## Fazit-Folie (Inhalt bitte abstimmen)

| | LCS (XCS) | Neuronale Netze |
|---|---|---|
| Stärken | Jede Entscheidung auf lesbare Regeln zurückführbar · 20 Regeln genügen hier · lernt Schritt für Schritt ohne Gradienten · jede Regel trägt Fehler und Fitness | lernt Merkmale selbst aus Rohdaten · skaliert auf Bilder und Sprache |
| Schwächen | hier nicht stabil gelernt · empfindlich bei seltenem Reward · Zustandsbits muss ein Mensch entwerfen | Entscheidungen schwer nachvollziehbar · viele Daten und Rechenzeit |

## Was die Skizze über die Demo zeigt

- Die beiden Werte im Prediction Array liegen oft fast gleichauf (hier 304,4 und 304,7).
  Für die Vorführung wählt Phase 5 einen vorbereiteten Zustand mit deutlichem Unterschied.
- Mit der gespeicherten Population tritt Covering praktisch nie auf (0 von 60 Schritten).
  Dafür braucht der Schrittmodus die vorbereitete Population aus dem Auftrag.
- [T] (im Hintergrund trainieren) wird keinen verlässlich guten Agenten liefern. Die Taste
  bleibt, gehört aber nicht in den Vortragsablauf.

## Offen

1. Freigabe von Aufbau und Farben.
2. Soll das Match Set eine eigene Farbe bekommen? Vorschlag: nein.
3. Regelansicht mit Regelpaaren wie oben?
4. Inhalt der Fazit-Folie.
