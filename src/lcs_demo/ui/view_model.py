"""Macht aus dem Protokoll eines Lernschritts Anzeigedaten. Ohne pygame."""

from collections.abc import Collection, Iterable, Sequence
from dataclasses import dataclass

from lcs_demo.env.encoding import describe_condition, encode
from lcs_demo.env.flappy_config import FlappyConfig
from lcs_demo.rules import compact_rules, visited_states
from lcs_demo.ui import texts
from lcs_demo.xcs.classifier import Classifier
from lcs_demo.xcs.config import Config
from lcs_demo.xcs.matching import does_match
from lcs_demo.xcs.population import Population
from lcs_demo.xcs.prediction import generate_prediction_array, greedy_action
from lcs_demo.xcs.trace import StepTrace


@dataclass(frozen=True)
class RuleRow:
    condition: str
    text: str
    prediction: float
    error: float
    fitness: float
    numerosity: int
    covered: bool  # in diesem Schritt durch Covering entstanden


@dataclass(frozen=True)
class RestRow:
    """Die übrigen Regeln einer Aktion zusammen."""

    count: int
    prediction: float  # fitnessgewichtet, damit das Prediction Array nachrechenbar bleibt
    fitness: float  # Summe
    numerosity: int  # Summe


@dataclass(frozen=True)
class ActionBlock:
    action: int
    chosen: bool  # diese Regeln bilden das Action Set
    rows: list[RuleRow]
    rest: RestRow | None


@dataclass(frozen=True)
class ChangeRow:
    condition: str
    before: Classifier
    after: Classifier
    subsumed: bool


@dataclass(frozen=True)
class UpdateView:
    title: str
    formula: str
    rows: list[ChangeRow]  # höchste Fitness zuerst
    total: int


def number(value: float, digits: int = 0) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def visible_columns(stage: int) -> tuple[int, ...]:
    """Welche Zahlenspalten (Index in texts.COLUMN_NAMES) eine Stufe des Schrittmodus zeigt.

    Stufe 2: keine, es geht nur um die passenden Regeln. Stufe 3: die Schätzung und wie sehr man
    ihr traut. Ab Stufe 4 kommt der Fehler dazu, an dem das Update ansetzt.
    """
    if stage <= 2:
        return ()
    return (0, 2, 3) if stage == 3 else (0, 1, 2, 3)


def story_lines(trace: StepTrace, stage: int) -> tuple[str, ...]:
    """Die Sätze zur Stufe. Sie behaupten nur, was im Protokoll dieses Schritts steht."""
    if stage <= 2:
        return texts.STAGE_STORY[stage]
    if stage == 3:
        choice = texts.STORY_EXPLORED if trace.explored else texts.STORY_GREEDY
        return (texts.STORY_ESTIMATE, choice)
    if stage == 4:
        targets = {update.target for update in trace.updates}
        if not targets:
            return texts.STORY_NO_UPDATE
        if len(targets) > 1:
            which = texts.WHICH_BOTH
        else:
            which = texts.WHICH_PREVIOUS if "previous" in targets else texts.WHICH_CURRENT
        return (texts.STORY_COMPARE, texts.STORY_ADAPT.format(which=which))
    lines = []
    if trace.ga_events:
        lines.append(texts.STORY_GA)
    if any(update.subsumed for update in trace.updates) or any(
        event.subsumed_by_parent for event in trace.ga_events
    ):
        lines.append(texts.STORY_SUBSUMPTION)
    return tuple(lines)


def condition_text(condition: str) -> str:
    return describe_condition(condition) or texts.NO_STATE


def match_blocks(trace: StepTrace, top: int | None = 2) -> list[ActionBlock]:
    """Match Set je Aktion, „springen“ zuerst, nach Fitness sortiert."""
    covered = {(cl.condition, cl.action) for cl in trace.covered}
    return _blocks(trace.match_set, trace.action, top, covered)


def _blocks(
    match_set: Sequence[Classifier],
    chosen: int | None,
    top: int | None,
    covered: Collection[tuple[str, int]] = (),
    first: Collection[tuple[str, int]] = (),
) -> list[ActionBlock]:
    """first: Regeln (Bedingung, Aktion), die unabhängig von der Fitness oben stehen."""
    blocks = []
    for action in (1, 0):
        rules = sorted(
            (cl for cl in match_set if cl.action == action),
            key=lambda cl: ((cl.condition, cl.action) not in first, -cl.fitness),
        )
        shown = rules if top is None else rules[:top]
        rows = [
            RuleRow(
                cl.condition,
                condition_text(cl.condition),
                cl.prediction,
                cl.error,
                cl.fitness,
                cl.numerosity,
                (cl.condition, cl.action) in covered,
            )
            for cl in shown
        ]
        others = rules[len(shown) :]
        rest = None
        if others:
            fitness = sum(cl.fitness for cl in others)
            rest = RestRow(
                len(others),
                sum(cl.prediction * cl.fitness for cl in others) / fitness,
                fitness,
                sum(cl.numerosity for cl in others),
            )
        blocks.append(ActionBlock(action, action == chosen, rows, rest))
    return blocks


def update_views(trace: StepTrace, gamma: float) -> list[UpdateView]:
    """Die Updates des Schritts mit ausgeschriebener Payoff-Formel."""
    views = []
    for update in trace.updates:
        if update.target == "previous":
            title = texts.UPDATE_PREVIOUS
            best = max(p for p in trace.prediction_array if p is not None)
            formula = (
                f"P = r + γ · max PA = {number(update.reward)} + {number(gamma, 2)} · "
                f"{number(best, 1)} = {number(update.payoff, 1)}"
            )
        else:
            title = texts.UPDATE_CURRENT
            formula = f"P = r = {number(update.payoff, 1)}"
        rows = [
            ChangeRow(before.condition, before, after, before.condition in update.subsumed)
            for before, after in update.changes
        ]
        # Wie im Match Set davor: die Regeln mit der höchsten Fitness zuerst.
        rows.sort(key=lambda row: -row.before.fitness)
        views.append(UpdateView(title, formula, rows, len(rows)))
    return views


def event_lines(trace: StepTrace) -> list[str]:
    """Hinweise, wenn Covering, GA oder Subsumption in diesem Schritt ausgelöst wurden."""
    lines = []
    if trace.covered:
        actions = "“ und „".join(sorted({texts.ACTIONS[cl.action] for cl in trace.covered}))
        template = texts.COVERING_ONE if len(trace.covered) == 1 else texts.COVERING
        lines.append(template.format(count=len(trace.covered), actions=actions))
    for event in trace.ga_events:
        lines.append(
            texts.GA.format(offspring=len(event.offspring), subsumed=event.subsumed_by_parent)
        )
    removed = sum(len(update.subsumed) for update in trace.updates)
    if removed:
        lines.append(texts.SUBSUMPTION.format(count=removed))
    return lines


def scroll_window(rows: int, offset: int, height: int) -> int:
    """Gültiger Anfang eines Fensters der Höhe height in einer Liste mit rows Zeilen."""
    return max(0, min(offset, rows - height))


# Für den Vortrag ausgewählte Regeln (Bedingung, Aktion), siehe docs/gestaltung.md.
FEATURED = (("#10###", 1), ("11####", 1), ("111###", 0))
EXAMPLE_STATE = "111111"  # unter der Lücke · fällt schnell · Rohr nah


@dataclass(frozen=True)
class RulesView:
    rules: list[Classifier]  # kompaktiert
    featured: list[Classifier]
    example_state: str
    example_predictions: list[float | None]  # über alle passenden Regeln der Population
    example_action: int | None
    example_blocks: list[ActionBlock]  # alle Stimmen, vorgestellte Regeln zuerst


def rules_view(population: Population, flappy: FlappyConfig, seeds: Iterable[int]) -> RulesView:
    """Die gelernten Regeln und ein vollständig gerechnetes Beispiel."""
    rules = compact_rules(population, visited_states(population, flappy, seeds))
    by_key = {(cl.condition, cl.action): cl for cl in rules}
    featured = [by_key[key] for key in FEATURED if key in by_key]
    if len(featured) < len(FEATURED):  # andere Population: die häufigsten Regeln zeigen
        featured = rules[:3]
    matching = [cl for cl in population if does_match(cl, EXAMPLE_STATE)]
    predictions = generate_prediction_array(matching, 2)
    action = greedy_action(predictions)
    blocks = _blocks(matching, action, 3, first=FEATURED)
    return RulesView(rules, featured, EXAMPLE_STATE, predictions, action, blocks)


@dataclass(frozen=True)
class BitView:
    """Der Zustand zusammen mit den Messwerten, aus denen die Bits entstehen."""

    state: str
    below_center: float  # Pixel unter der Lückenmitte (negativ: darüber)
    velocity: float  # Pixel je Frame (negativ: nach oben)
    distance: float  # Vorderkante des nächsten Rohrs minus Vogelposition


def bit_view(
    bird_y: float,
    velocity: float,
    pipes: Sequence[tuple[float, float]],
    flappy: FlappyConfig,
) -> BitView:
    """pipes: (Vorderkante, Lückenmitte), wie im Spielfeld."""
    rear = flappy.bird_x - flappy.bird_radius
    front, gap = next((x, g) for x, g in pipes if x + flappy.pipe_width >= rear)
    distance = front - flappy.bird_x
    state = encode(bird_y, velocity, distance, gap, flappy)
    return BitView(state, bird_y - gap, velocity, distance)


def parameter_rows(config: Config) -> list[tuple[str, str, str]]:
    """(Name, Wert, Erklärung) der wichtigsten Parameter, aus der geladenen Config."""
    return [
        (name, f"{getattr(config, name):g}".replace(".", ","), meaning)
        for name, meaning in texts.PARAMETERS
    ]
