"""Macht aus dem Protokoll eines Lernschritts Anzeigedaten. Ohne pygame."""

from dataclasses import dataclass

from lcs_demo.env.encoding import describe_condition
from lcs_demo.ui import texts
from lcs_demo.xcs.classifier import Classifier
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
    rows: list[ChangeRow]  # größte Änderung von p zuerst
    total: int


def number(value: float, digits: int = 0) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def condition_text(condition: str) -> str:
    return describe_condition(condition) or texts.NO_STATE


def match_blocks(trace: StepTrace, top: int | None = 3) -> list[ActionBlock]:
    """Match Set je Aktion, „springen“ zuerst, nach Fitness sortiert."""
    covered = {(cl.condition, cl.action) for cl in trace.covered}
    blocks = []
    for action in (1, 0):
        rules = sorted(
            (cl for cl in trace.match_set if cl.action == action), key=lambda cl: -cl.fitness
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
        blocks.append(ActionBlock(action, action == trace.action, rows, rest))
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
        rows.sort(key=lambda row: -abs(row.after.prediction - row.before.prediction))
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
