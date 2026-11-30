"""Das Regelpanel rechts. Es zeigt nur, was Protokoll und view_model liefern."""

from lcs_demo import style
from lcs_demo.env.encoding import describe_state
from lcs_demo.ui import texts
from lcs_demo.ui.canvas import Canvas
from lcs_demo.ui.controller import EXPANDED_ROWS, Demo, Mode
from lcs_demo.ui.view_model import (
    ActionBlock,
    ChangeRow,
    RuleRow,
    UpdateView,
    event_lines,
    match_blocks,
    number,
    update_views,
)
from lcs_demo.xcs.trace import StepTrace

LEFT, RIGHT = 448, 1264
ROW = 25
TOP_RULES = 3  # Regeln je Aktion, bevor die Sammelzeile kommt
COLUMNS = (("p", 650), ("ε", 706), ("F", 762), ("num", 814))


def draw_panel(canvas: Canvas, demo: Demo) -> None:
    if demo.mode is Mode.RANDOM:
        _draw_random(canvas, demo)
        return
    trace = demo.trace
    state = trace.situation if trace else demo.session.env.observe()
    _draw_state(canvas, state)
    if trace is None:
        canvas.text(LEFT, 100, texts.STEP_HINT, color=style.TEXT_MUTED)
        return
    _draw_header(canvas, demo, trace)
    if demo.expanded:
        _draw_expanded(canvas, demo, trace)
        _draw_prediction_array(canvas, 482, trace)
        return
    y = 122.0
    for block in match_blocks(trace, TOP_RULES):
        _draw_block(canvas, y, block)
        y += (TOP_RULES + 2) * ROW
    _draw_prediction_array(canvas, y + 6, trace)
    if demo.mode is Mode.STEP:
        _draw_learning(canvas, y + 52, demo, trace)
    else:
        canvas.text(LEFT, y + 60, f"{texts.PIPES}: {demo.pipes}", "bold", 22)


def _draw_state(canvas: Canvas, state: str) -> None:
    canvas.text(LEFT, 58, texts.STATE, "bold")
    canvas.text(LEFT + 88, 54, " ".join(state), "mono", 24)
    canvas.text(LEFT + 266, 58, describe_state(state), max_width=RIGHT - LEFT - 266)
    canvas.line((LEFT, 88), (RIGHT, 88), style.GRID, 2)


def _draw_header(canvas: Canvas, demo: Demo, trace: StepTrace) -> None:
    title = f"{texts.MATCH_SET}  ·  {len(trace.match_set)} {texts.RULES}"
    canvas.text(LEFT, 94, title, "bold")
    hint = texts.COLLAPSE if demo.expanded else texts.EXPAND
    canvas.text(LEFT + 552, 94, hint, color=style.TEXT_MUTED, anchor="topright")
    for name, x in COLUMNS:
        canvas.text(LEFT + x, 94, name, "bold", anchor="topright")


def _numbers(
    canvas: Canvas, y: float, values: tuple[str, str, str, str], color: str = style.TEXT
) -> None:
    for value, (_, x) in zip(values, COLUMNS, strict=True):
        canvas.text(LEFT + x, y, value, "mono", color=color, anchor="topright")


def _draw_rule(canvas: Canvas, y: float, row: RuleRow) -> None:
    # Durch Covering neu entstandene Regeln sind eine Änderung: orange.
    color = style.BASELINE if row.covered else style.TEXT
    canvas.text(LEFT, y, row.condition, "mono", color=color)
    text = f"{row.text}  ·  {texts.NEW}" if row.covered else row.text
    canvas.text(LEFT + 80, y, text, color=color, max_width=512)
    _numbers(
        canvas,
        y,
        (
            number(row.prediction),
            number(row.error),
            number(row.fitness, 2),
            str(row.numerosity),
        ),
        color,
    )


def _block_title(block: ActionBlock) -> str:
    title = f"{texts.ACTION} „{texts.ACTIONS[block.action]}“"
    return f"{title}  ·  {texts.ACTION_SET}" if block.chosen else title


def _background(canvas: Canvas, y: float, height: float) -> None:
    canvas.rect(LEFT - 8, y - 2, RIGHT - LEFT + 14, height, style.CHOSEN_TINT)
    canvas.rect(LEFT - 8, y - 2, 4, height, style.AGENT)


def _draw_block(canvas: Canvas, y: float, block: ActionBlock) -> None:
    if block.chosen:
        _background(canvas, y, (TOP_RULES + 2) * ROW)
    color = style.AGENT if block.chosen else style.TEXT
    canvas.text(LEFT, y, _block_title(block), "bold", color=color)
    for index, row in enumerate(block.rows):
        _draw_rule(canvas, y + (index + 1) * ROW, row)
    if block.rest:
        last = y + (TOP_RULES + 1) * ROW
        label = texts.REST.format(count=block.rest.count)
        canvas.text(LEFT + 80, last, label, color=style.TEXT_MUTED)
        _numbers(
            canvas,
            last,
            (
                number(block.rest.prediction),
                "",
                number(block.rest.fitness, 2),
                str(block.rest.numerosity),
            ),
            style.TEXT_MUTED,
        )


def _draw_expanded(canvas: Canvas, demo: Demo, trace: StepTrace) -> None:
    """Das ganze Match Set als eine Liste mit Überschriften, blätterbar."""
    lines: list[tuple[ActionBlock, RuleRow | None]] = []
    for block in match_blocks(trace, None):
        lines.append((block, None))
        lines += [(block, row) for row in block.rows]
    for index, (block, row) in enumerate(lines[demo.scroll : demo.scroll + EXPANDED_ROWS]):
        y = 122 + index * ROW
        if block.chosen:
            _background(canvas, y, ROW)
        if row is None:
            color = style.AGENT if block.chosen else style.TEXT
            canvas.text(LEFT, y, _block_title(block), "bold", color=color)
        else:
            _draw_rule(canvas, y, row)


def _draw_prediction_array(canvas: Canvas, y: float, trace: StepTrace) -> None:
    canvas.text(LEFT, y + 8, texts.PREDICTION_ARRAY, "bold")
    for slot, action in enumerate((1, 0)):
        left = LEFT + 180 + slot * 322
        chosen = action == trace.action
        canvas.rect(
            left,
            y,
            310,
            38,
            style.AGENT if chosen else style.TEXT_MUTED,
            line=0 if chosen else 2,
        )
        color = style.BACKGROUND if chosen else style.TEXT
        label = texts.ACTIONS[action]
        if chosen:
            label += f"  {texts.RANDOM_CHOICE if trace.explored else texts.CHOSEN}"
        canvas.text(left + 12, y + 8, label, "bold", color=color, max_width=224)
        value = trace.prediction_array[action]
        shown = "–" if value is None else number(value, 1)
        canvas.text(left + 298, y + 8, shown, "mono", color=color, anchor="topright")


def _change_line(row: ChangeRow) -> str:
    before, after = row.before, row.after
    return (
        f"p {number(before.prediction):>4} → {number(after.prediction):<4}  "
        f"ε {number(before.error):>3} → {number(after.error):<3}  "
        f"F {number(before.fitness, 2)} → {number(after.fitness, 2)}"
    )


def _draw_update(canvas: Canvas, y: float, view: UpdateView, rows: int) -> float:
    width = canvas.text(LEFT, y, view.title, "bold", color=style.BASELINE)
    x = max(LEFT + 296, LEFT + width + 20)
    canvas.text(x, y, view.formula, max_width=RIGHT - x)
    y += ROW
    shown = view.rows[:rows]
    for row in shown:
        canvas.text(LEFT, y, row.condition, "mono")
        canvas.text(LEFT + 90, y, _change_line(row), "mono", max_width=600)
        notes = [texts.REMOVED] if row.subsumed else []
        if row is shown[-1] and view.total > len(shown):
            notes.append(texts.MORE_CHANGED.format(count=view.total - len(shown)))
        if notes:
            canvas.text(RIGHT, y, "  ".join(notes), color=style.BASELINE, anchor="topright")
        y += ROW
    return y


def _draw_learning(canvas: Canvas, y: float, demo: Demo, trace: StepTrace) -> None:
    """Geänderte Werte (vorher → nachher) und Hinweise auf Covering, GA, Absturz."""
    views = update_views(trace, demo.session.config.gamma)
    notes = event_lines(trace) + ([demo.message] if demo.message else [])
    if len(notes) > 3:
        notes = notes[:2] + ["  ·  ".join(notes[2:])]
    rows = 1 if len(views) > 1 else 3 if len(notes) <= 2 else 2
    if not views:
        canvas.text(LEFT, y, texts.STEP_HINT, color=style.TEXT_MUTED)
        y += ROW
    for view in views:
        y = _draw_update(canvas, y, view, rows)
    for note in notes:
        canvas.rect(LEFT - 8, y, 4, 22, style.BASELINE)
        canvas.text(LEFT, y, note, "bold", color=style.BASELINE, max_width=RIGHT - LEFT)
        y += 24


def _draw_random(canvas: Canvas, demo: Demo) -> None:
    """Für den Einstieg: Zustand, Aktion und Reward ohne Regeln."""
    _draw_state(canvas, demo.session.env.observe())
    canvas.text(LEFT, 104, texts.RANDOM_INTRO)
    flappy = demo.session.env.config
    canvas.text(LEFT, 150, texts.REWARD, "bold", 22)
    rules = [texts.REWARD_PASS.format(value=number(flappy.reward_pass))]
    if flappy.reward_in_gap:
        rules.append(texts.REWARD_GAP.format(value=number(flappy.reward_in_gap)))
    rules.append(texts.REWARD_CRASH.format(value=number(flappy.reward_crash)))
    for index, line in enumerate(rules):
        canvas.text(LEFT, 184 + index * 28, line)
    action = "–" if demo.last_action is None else texts.ACTIONS[demo.last_action]
    reward = "–" if demo.last_reward is None else number(demo.last_reward)
    values = (
        (texts.LAST_ACTION, action),
        (texts.LAST_REWARD, reward),
        (texts.PIPES, str(demo.pipes)),
        (texts.CRASHES, str(demo.crashes)),
    )
    for index, (label, value) in enumerate(values):
        y = 300 + index * 44
        canvas.text(LEFT, y, label, "bold", 22)
        canvas.text(LEFT + 220, y, value, "mono", 22)
