"""Alle deutschen Texte der Oberfläche an einer Stelle."""

ACTIONS = ("nicht springen", "springen")
NO_STATE = "(passt zu keinem Zustand)"

MODE_RANDOM = "Zufallsagent"
MODE_STEP = "Schrittmodus"
MODE_TRAINED = "Trainierter Agent"
PREPARED = "vorbereitete Population"

# Regelpanel
STATE = "Zustand"
# Alltagswort zuerst; der Begriff aus dem Paper steht klein dahinter.
MATCH_SET_PLAIN = "Passende Regeln"
ACTION_SET_PLAIN = "Regeln der gewählten Aktion"
PREDICTION_ARRAY_PLAIN = "Vorhersage je Aktion"
MATCH_SET = "Match Set"
ACTION_SET = "Action Set"
PREDICTION_ARRAY = "Prediction Array"
COLUMN_NAMES = ("Erwartung", "Fehler", "Vertrauen", "Kopien")
ACTION = "Aktion"
CHOSEN = "(gewählt)"
RANDOM_CHOICE = "(zufällig)"
EXPAND = "[M] alle"
COLLAPSE = "[M] weniger  ·  ↑↓ blättern"
REST = "+ {count} weitere (zusammen)"
RULES = "Regeln"
NEW = "neu"
REMOVED = "subsumiert"
MORE_CHANGED = "+ {count} geändert"
UPDATE_PREVIOUS = "Lernen aus dem vorigen Schritt (Update)"
UPDATE_CURRENT = "Lernen am Episodenende (Update)"
STEP_HINT = "Leertaste: eine Entscheidung lernen"
STAGE_HINTS = {
    2: "Leertaste: passende Regeln zeigen",
    3: "Leertaste: Vorhersage und Aktion",
    4: "Leertaste: Reward und Update",
    5: "Leertaste: genetischer Algorithmus",
}
# Schrittmodus: was in der Stufe passiert, in einfachen Worten. Stufe 1 und 2 sind fest, die
# übrigen hängen davon ab, was in dem Schritt wirklich geschah (view_model.story_lines).
STAGE_STORY = {
    1: ("Das sieht der Vogel: sechs Ja/Nein-Fragen, zusammen der Zustand.",),
    2: (
        "Diese Regeln passen zur Situation.",
        "„#“ heißt: egal, dieses Bit spielt für die Regel keine Rolle.",
    ),
}
STORY_ESTIMATE = (
    "Jede Regel schätzt, wie viel Reward ihre Aktion bringt. Wer mehr Vertrauen hat, zählt mehr."
)
STORY_GREEDY = "Die Aktion mit dem höchsten Wert wird gewählt."
STORY_EXPLORED = "Diesmal wird die Aktion zufällig gewählt, um Neues auszuprobieren (Explore)."
STORY_NO_UPDATE = (
    "Noch wird nichts angepasst.",
    "Gelernt wird für diese Entscheidung erst, wenn die nächste feststeht.",
)
STORY_COMPARE = "Die Schätzung wird mit dem Ergebnis verglichen."
STORY_ADAPT = "Angepasst werden Erwartung, Fehler und Vertrauen der Regeln {which}."
WHICH_PREVIOUS = "aus der vorigen Entscheidung"
WHICH_CURRENT = "dieser Entscheidung"
WHICH_BOTH = "der vorigen und dieser Entscheidung"
STORY_GA = "Gute Regeln bekommen Nachkommen durch Kreuzung und Mutation."
STORY_SUBSUMPTION = (
    "Eine allgemeinere Regel, die genau und erfahren ist, ersetzt eine speziellere (Subsumption)."
)
NEXT_DECISION = "Leertaste: nächste Entscheidung"
NO_UPDATE = "Noch kein Update: gelernt wird bei der nächsten Entscheidung."
CRASHED = "Absturz. Die nächste Entscheidung beginnt eine neue Episode."
COVERING = "Neue Regeln erfunden (Covering): {count} für „{actions}“"
COVERING_ONE = "Neue Regel erfunden (Covering): 1 für „{actions}“"
GA = (
    "Neue Regeln durch Kreuzung und Mutation (GA): "
    "{offspring} Nachkommen, davon {subsumed} subsumiert"
)
SUBSUMPTION = "Überflüssige Regeln entfernt (Subsumption): {count}"

# Zufallsagent
RANDOM_INTRO = "Lernt nichts: springt bei jeder Entscheidung mit 50 % Wahrscheinlichkeit."
REWARD = "Reward"
REWARD_PASS = "Rohr passiert: {value}"
REWARD_GAP = "Entscheidung endet auf Lückenhöhe: {value}"
REWARD_CRASH = "Absturz: {value} und Ende der Episode"
LAST_ACTION = "Letzte Aktion"
LAST_REWARD = "Letzter Reward"
PIPES = "Rohre"
CRASH = "Absturz"
GAP_CENTER = "Lückenmitte"
NEAR = "Rohr nah"
FAR = "fern"
CRASHES = "Abstürze"

# Kopfzeile
SEED = "Seed {seed}"
STEP = "Schritt {step}"
EXPLORE = "Explore"
EXPLOIT = "Exploit"
SPEED = "{speed}×"
PAUSED = "Pause"
HELP_HINT = "[H] Hilfe"

# Lernkurve
CURVE_STORED = "Rohre je Bewertung während des Trainings (Seed 42)"
CURVE_STORED_MARK = "gespeicherter Stand"
CURVE_LIVE = "Training läuft: Bewertung bis höchstens 20 Rohre"
CURVE_AXIS = "{value} Entscheidungen"
TRAINING = "Training {percent} %  ·  [T] abbrechen"
TRAINING_DONE = "Training beendet. Die neue Population ist geladen, [R] stellt zurück."
SAVED = "Gespeichert: {path}"
LOAD_ERROR = "Population nicht gefunden oder defekt: {detail}"

# Vortragsmodus
PROGRESS = "Vortrag {step}/7"

# Hilfe: Taste und Wirkung
HELP_TITLE = "Tasten"
HELP = (
    ("1 / 2 / 3", "Zufallsagent / Schrittmodus / trainierter Agent"),
    ("Leertaste", "Schrittmodus: nächster Teilschritt. Sonst: Pause"),
    ("V", "Vortragsmodus ein/aus"),
    ("→ / ←", "Vortragsmodus: nächster / voriger Schritt"),
    ("R", "Reset"),
    ("+ / −", "schneller / langsamer"),
    ("E", "Explore / Exploit"),
    ("T", "im Hintergrund trainieren / abbrechen"),
    ("S", "Population als JSON speichern"),
    ("G", "gelernte Regeln"),
    ("B", "Zustandsbits erklären"),
    ("K", "wichtigste Parameter"),
    ("M", "Match Set bzw. alle Regeln aufklappen"),
    ("↑ / ↓", "aufgeklappte Liste blättern"),
    ("P", "Schrittmodus mit vorbereiteter Population"),
    ("F", "Vollbild"),
    ("H", "Hilfe"),
    ("Esc", "Überlagerung schließen, sonst beenden"),
)

# Gelernte Regeln
RULES_TITLE = "Gelernte Regeln"
RULES_ENOUGH = "{count} Regeln genügen für dieses Verhalten"
RULES_PAYOFF = "Erwartung {value}"
RULES_EXAMPLE = "Beispiel: {state}"
RULES_ALL_TOGETHER = "Alle passenden Regeln stimmen mit. Mehr Vertrauen (Fitness), mehr Gewicht:"
RULES_VOTE = "sagt {value}"
RULES_WEIGHT = "Gewicht {value} %"
RULES_EXPAND = "[M] alle {count} Regeln"
RULES_SHOWN = "Regeln {first}–{last} von {count}  ·  ↑↓ blättern"
RULES_NOTE = "Eine Regel allein entscheidet nicht: Je Aktion zählt der gewichtete Mittelwert."

# Fazit
SUMMARY_TITLE = "Fazit"
SUMMARY_LCS = "LCS (XCS)"
SUMMARY_NN = "Neuronale Netze"
STRENGTHS = "Stärken"
WEAKNESSES = "Schwächen"
LCS_STRENGTHS = (
    "Jede Entscheidung auf lesbare Regeln zurückführbar",
    "Wenige Regeln genügen",
    "Lernt Schritt für Schritt ohne Gradienten",
    "Jede Regel trägt Fehler und Vertrauen (Fitness)",
)
LCS_WEAKNESSES = (
    "Hier nicht stabil gelernt",
    "Empfindlich bei seltenem Reward",
    "Zustandsbits muss ein Mensch entwerfen",
)
NN_STRENGTHS = (
    "Lernt Merkmale selbst aus Rohdaten",
    "Skaliert auf Bilder und Sprache",
)
NN_WEAKNESSES = (
    "Entscheidungen schwer nachvollziehbar",
    "Braucht viele Daten und Rechenzeit",
)

# Zustandsbits
BITS_TITLE = "Zustandsbits"
BITS_INTRO = "Jedes Bit ist eine Ja/Nein-Frage (1 = ja)."
BIT = "Bit {number}"
YES = "ja"
NO = "nein"
BIT_QUESTIONS = (
    ("Unter der Oberkante der Lücke?", "obere Linie"),
    ("Unter der Mitte der Lücke?", "mittlere Linie"),
    ("Unter der Unterkante der Lücke?", "untere Linie"),
    ("Fällt der Vogel?", "Geschwindigkeit über 0"),
    ("Fällt er schnell?", "Geschwindigkeit über {fast}"),
    ("Ist das Rohr nah?", "Abstand unter {near}"),
)
BITS_MEASURED = "Gemessen"
BITS_BELOW = "{value} Pixel unter der Lückenmitte"
BITS_ABOVE = "{value} Pixel über der Lückenmitte"
BITS_VELOCITY = "Geschwindigkeit {value} Pixel je Frame (positiv = nach unten)"
BITS_DISTANCE = "Abstand zum Rohr {value} Pixel"
BITS_RULES = "In Regeln heißt # „egal“:  #1#### = unter der Mitte  ·  1#0### = in der Lücke"
BITS_COUNT = "Möglich sind 4 Höhen × 3 Bewegungen × 2 Abstände = 24 Zustände."

# Parameter: Name wie im Paper und Erklärung
PARAMETERS_TITLE = "Wichtigste Parameter"
PARAMETERS = (
    ("N", "Höchstzahl der Regeln (mit Kopien)"),
    ("beta", "Lernrate: wie stark ein Update die Werte ändert"),
    ("gamma", "wie viel der nächste Schritt zum Payoff beiträgt"),
    ("epsilon_0", "Fehler, bis zu dem eine Regel als genau gilt"),
    ("p_explr", "Explore: Anteil zufällig gewählter Aktionen"),
    ("p_hash", "Anteil „#“ (egal) in neuen Regeln beim Covering"),
    ("mu", "Mutation: Änderung je Stelle im GA"),
    ("chi", "Crossover: Eltern tauschen Teile"),
    ("theta_GA", "so viele Schritte Abstand bis zum nächsten GA"),
)
PARAMETERS_EXPLORE = "p_explr gilt, wenn beim Lernen Explore an ist ([E] oder Training mit [T])."
PARAMETERS_STORED = "Der gespeicherte Agent wurde mit p_explr = {value} trainiert."

# Vortragsschritt: warum der Agent nicht stabil lernt (Zahlen: docs/ergebnisse-phase2.md)
WHY_TITLE = "Warum verlernt der Agent?"
WHY_INTRO = (
    "Der gezeigte Agent ist ein ausgewählter Zwischenstand. "
    "Bei weiterem Training verliert XCS ihn wieder."
)
WHY_MEASURED = "gemessen"
WHY_INTERPRETED = "Deutung"
WHY_MIXED = "Wirkung gemessen, Erklärung Deutung"
WHY_POINTS = (
    (
        "Die Regeln lernen immer weiter",
        (
            "Jede Entscheidung ändert Erwartung, Fehler und Vertrauen der Regeln.",
            "Auch wenn ab der Hälfte des Trainings weder GA noch Exploration laufen, "
            "schwankt das Verhalten weiter.",
        ),
        WHY_MEASURED,
    ),
    (
        "Zwei Aktionen liegen fast gleichauf",
        (
            "Zum Beispiel 289,8 zu 289,7: Eine winzige Änderung dreht die Wahl.",
            "Dreht man die gespeicherte Strategie in einem einzigen Zustand um, "
            "fallen 13 von 24 Varianten unter 50 Rohre.",
        ),
        WHY_MEASURED,
    ),
    (
        "Sechs Fragen vergröbern die Welt",
        (
            "Gleiche Regel, gleiche Aktion, verschiedene Ergebnisse: Der Fehler bleibt oft hoch.",
            "Viele Regeln liegen dann über der Grenze, bis zu der eine Regel als genau gilt "
            "(Fehler unter 10).",
        ),
        WHY_INTERPRETED,
    ),
    (
        "Allgemeine Regeln mischen Zustände",
        (
            "Ein „#“ heißt egal: Die Regel gilt auch dort, wo eine andere Aktion nötig ist.",
            "Ohne „#“, Mutation und Subsumption erreichen 73 % der Bewertungen mindestens "
            "50 Rohre, mit „#“ nur 20 %.",
        ),
        WHY_MIXED,
    ),
)
WHY_CLOSING = (
    "Gemessen ist nur: Mit diesen sechs Bits und diesen Parametern lernt XCS hier nicht stabil.",
    "Zum Vergleich eine Q-Tabelle auf denselben 24 Zuständen, Explore-Rate 0,1: "
    "Die Aufgabe ist lösbar.",
    "Stabil mit Mittelwert-Update in 5 von 5 Seeds, mit Lernrate 0,05 nur in 2 von 5.",
)
