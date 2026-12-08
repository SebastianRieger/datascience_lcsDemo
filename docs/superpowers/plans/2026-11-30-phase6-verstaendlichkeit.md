# Verständlichkeit für den Vortrag: Implementation Plan

**Goal:** Pro Tastendruck erscheint nur eine neue Sache, und kein Bildschirm wirkt widersprüchlich.
Freigegeben am 30.11.2026 („alle machen“, Punkte 1–7). Ausführung: selbst, in dieser Sitzung.

**Global Constraints:** Mindestschrift 18 px, keine Überlappung in 1280×720 und 1920×1080,
UI-Texte deutsch in `ui/texts.py`, XCS-Kern unverändert, keine neuen Abhängigkeiten.

## Aufgaben (je erst Test, dann Code)

- [ ] **1 Regelbeispiel** (`view_model.rules_view`, `screens._draw_rules`):
      `RulesView.example_blocks: list[ActionBlock]` über alle passenden Regeln; vorgestellte Regeln
      stehen zuerst, je Aktion 3 Zeilen plus Rest, mit Anteil an der Fitness in Prozent. Test: das
      Prediction Array ist aus den Blöcken nachrechenbar, `11####` und `111###` sind sichtbar.
- [ ] **2 Teilschritte** (`controller`, `panel`): `Demo.stage` 1 Zustand, 2 Match Set (Covering),
      3 Prediction Array und Aktion, 4 Reward und Update, 5 GA/Subsumption (nur wenn ausgelöst).
      Gelernt wird beim Übergang zu Stufe 1. Test: ein Lernschritt je Durchlauf, Stufenfolge.
- [ ] **3 Lernkurve** (`screens`, `curve`): nur beim trainierten Agenten und während [T];
      sonst nur die Statusmeldung.
- [ ] **4/5 Begriffe** (`texts`, `panel`): Legende für p, ε, F, num, Match Set, Action Set.
- [ ] **6 Vortrag** (`controller`, `screens`): 6 Schritte, neu Schritt 2 „Zustandsbits“ mit
      festem Zustand `110101`. README anpassen.
- [ ] **7 Weniger Zeilen** (`panel`, `view_model`): 2 Regeln je Aktion; Update-Zeilen nach
      Fitness vor dem Update sortiert, also dieselben Regeln wie im Match Set davor.
- [ ] **Abschluss:** pytest, ruff, mypy, Screenshots neu erzeugen und selbst ansehen.
