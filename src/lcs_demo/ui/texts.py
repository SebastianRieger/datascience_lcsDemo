"""Alle deutschen Texte der Oberfläche an einer Stelle."""

ACTIONS = ("nicht springen", "springen")
NO_STATE = "(passt zu keinem Zustand)"

MODE_RANDOM = "Zufallsagent"
MODE_STEP = "Schrittmodus"
MODE_TRAINED = "Trainierter Agent"
PREPARED = "vorbereitete Population"

# Regelpanel
STATE = "Zustand"
MATCH_SET = "Match Set"
ACTION_SET = "Action Set"
ACTION = "Aktion"
PREDICTION_ARRAY = "Prediction Array"
CHOSEN = "(gewählt)"
RANDOM_CHOICE = "(zufällig)"
EXPAND = "[M] alle"
COLLAPSE = "[M] weniger  ·  ↑↓ blättern"
REST = "+ {count} weitere (zusammen)"
RULES = "Regeln"
NEW = "neu"
REMOVED = "subsumiert"
MORE_CHANGED = "+ {count} geändert"
UPDATE_PREVIOUS = "Update im vorigen Action Set"
UPDATE_CURRENT = "Update im aktuellen Action Set (Episodenende)"
STEP_HINT = "Leertaste: eine Entscheidung lernen"
CRASHED = "Absturz. Die nächste Entscheidung beginnt eine neue Episode."
COVERING = "Covering: {count} neue Regeln für „{actions}“"
COVERING_ONE = "Covering: 1 neue Regel für „{actions}“"
GA = "GA ausgelöst: {offspring} Nachkommen, davon {subsumed} subsumiert"
SUBSUMPTION = "Action-Set-Subsumption: {count} Regeln entfernt"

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
PROGRESS = "Vortrag {step}/5"

# Hilfe: Taste und Wirkung
HELP_TITLE = "Tasten"
HELP = (
    ("1 / 2 / 3", "Zufallsagent / Schrittmodus / trainierter Agent"),
    ("Leertaste", "Schrittmodus: ein Lernschritt. Sonst: Pause"),
    ("V", "Vortragsmodus ein/aus"),
    ("→ / ←", "Vortragsmodus: nächster / voriger Schritt"),
    ("R", "Reset"),
    ("+ / −", "schneller / langsamer"),
    ("E", "Explore / Exploit"),
    ("T", "im Hintergrund trainieren / abbrechen"),
    ("S", "Population als JSON speichern"),
    ("G", "gelernte Regeln"),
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
RULES_PAYOFF = "erwarteter Payoff {value}"
RULES_EXAMPLE = "Beispiel: {state}"
RULES_ALL_TOGETHER = "Alle passenden Regeln zusammen (Prediction Array):"
RULES_EXPAND = "[M] alle {count} Regeln"
RULES_SHOWN = "Regeln {first}–{last} von {count}  ·  ↑↓ blättern"
RULES_NOTE = "Eine Regel sagt einen Payoff voraus. Entschieden wird über alle passenden Regeln."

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
    "Jede Regel trägt Fehler und Fitness",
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
