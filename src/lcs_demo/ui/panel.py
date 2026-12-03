"""Das Regelpanel rechts. Es zeigt nur, was Protokoll und view_model liefern."""

from dataclasses import replace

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
    bit_view,
    event_lines,
    match_blocks,
    number,
    story_lines,
    update_views,
    visible_columns,
)
from lcs_demo.xcs.trace import StepTrace

LEFT, RIGHT = 448, 1264
ROW = 25
TOP_RULES = 2  # Regeln je Aktion, bevor die Sammelzeile kommt
# Rechte Kante der Spalten (Abstand von LEFT), Namen aus texts.COLUMN_NAMES.
COLUMNS = tuple(zip(texts.COLUMN_NAMES, (582, 647, 743, 814), strict=True))
NUMBER_WIDTH = 52  # größte Zahl (vier Ziffern, Monospace) plus Abstand
BOX = 304  # Breite eines Feldes im Prediction Array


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
    # Außerhalb des Schrittmodus ist immer alles sichtbar.
    stage = demo.stage if demo.mode is Mode.STEP else 5
    if stage < 2:
        canvas.text(LEFT, 100, texts.STAGE_HINTS[2], color=style.TEXT_MUTED)
        return
    columns = visible_columns(stage)
    _draw_header(canvas, demo, trace, columns)
    chosen = stage >= 3
    if demo.expanded:
        _draw_expanded(canvas, demo, trace, chosen, columns)
        if chosen:
            _draw_prediction_array(canvas, 482, trace)
        return
    y = 122.0
    for block in match_blocks(trace, TOP_RULES):
        _draw_block(canvas, y, block if chosen else replace(block, chosen=False), columns)
        y += (TOP_RULES + 2) * ROW
    if chosen:
        _draw_prediction_array(canvas, y + 6, trace)
    if demo.mode is Mode.STEP:
        _draw_learning(canvas, y + 52, demo, trace)
    else:
        canvas.text(LEFT, y + 60, f"{texts.PIPES}: {demo.pipes}", "bold", 22)


def draw_story(canvas: Canvas, demo: Demo) -> None:
    """Im Schrittmodus: was in dieser Stufe passiert, in einfachen Worten."""
    if demo.mode is not Mode.STEP or demo.trace is None or demo.stage < 1:
        return
    for index, line in enumerate(story_lines(demo.trace, demo.stage)):
        font = "bold" if index == 0 else "sans"
        canvas.text(16, 598 + index * 34, line, font, 22, max_width=RIGHT - 16)


def _draw_state(canvas: Canvas, state: str) -> None:
    canvas.text(LEFT, 58, texts.STATE, "bold")
    canvas.text(LEFT + 88, 54, " ".join(state), "mono", 24)
    canvas.text(LEFT + 266, 58, describe_state(state), max_width=RIGHT - LEFT - 266)
    canvas.line((LEFT, 88), (RIGHT, 88), style.GRID, 2)


def _draw_header(
    canvas: Canvas, demo: Demo, trace: StepTrace, columns: tuple[int, ...]
) -> None:
    title = f"{texts.MATCH_SET_PLAIN}  ·  {len(trace.match_set)} {texts.RULES}"
    width = canvas.text(LEFT, 94, title, "bold")
    x = LEFT + width + 12
    x += canvas.text(x, 94, f"({texts.MATCH_SET})", color=style.TEXT_MUTED) + 24
    if demo.expanded:
        canvas.text(RIGHT, 554, texts.COLLAPSE, color=style.TEXT_MUTED, anchor="topright")
    else:
        canvas.text(x, 94, texts.EXPAND, color=style.TEXT_MUTED)
    for index in columns:
        name, right = COLUMNS[index]
        canvas.text(LEFT + right, 94, name, "bold", anchor="topright")


def _rule_text_width(columns: tuple[int, ...]) -> float:
    """Platz für den Klartext einer Regel: bis zur ersten sichtbaren Zahlenspalte."""
    right = LEFT + COLUMNS[columns[0]][1] - NUMBER_WIDTH if columns else RIGHT
    return right - (LEFT + 72)


def _numbers(
    canvas: Canvas,
    y: float,
    values: tuple[str, str, str, str],
    columns: tuple[int, ...],
    color: str = style.TEXT,
) -> None:
    for index in columns:
        x = LEFT + COLUMNS[index][1]
        canvas.text(x, y, values[index], "mono", color=color, anchor="topright")


def _draw_rule(canvas: Canvas, y: float, row: RuleRow, columns: tuple[int, ...]) -> None:
    # Durch Covering neu entstandene Regeln sind eine Änderung: orange.
    color = style.BASELINE if row.covered else style.TEXT
    canvas.text(LEFT, y, row.condition, "mono", color=color)
    text = row.text
    room = _rule_text_width(columns)
    if row.covered:
        marked = f"{text}  ·  {texts.NEW}"
        # Bei der längsten Beschreibung bleibt für „neu“ kein Platz: dann nur die Farbe.
        text = marked if canvas.width_of(marked) <= room else text
    canvas.text(LEFT + 72, y, text, color=color, max_width=room)
    _numbers(
        canvas,
        y,
        (
            number(row.prediction),
            number(row.error),
            number(row.fitness, 2),
            str(row.numerosity),
        ),
        columns,
        color,
    )


def _draw_block_title(canvas: Canvas, y: float, block: ActionBlock) -> None:
    title = f"{texts.ACTION} „{texts.ACTIONS[block.action]}“"
    if not block.chosen:
        canvas.text(LEFT, y, title, "bold")
        return
    x = LEFT + canvas.text(LEFT, y, f"{title}  ·  ", "bold", color=style.AGENT)
    x += canvas.text(x, y, texts.ACTION_SET_PLAIN, "bold", color=style.AGENT) + 12
    canvas.text(x, y, f"({texts.ACTION_SET})", color=style.TEXT_MUTED)


def _background(canvas: Canvas, y: float, height: float) -> None:
    canvas.rect(LEFT - 8, y - 2, RIGHT - LEFT + 14, height, style.CHOSEN_TINT)
    canvas.rect(LEFT - 8, y - 2, 4, height, style.AGENT)


def _draw_block(
    canvas: Canvas, y: float, block: ActionBlock, columns: tuple[int, ...]
) -> None:
    if block.chosen:
        _background(canvas, y, (TOP_RULES + 2) * ROW)
    _draw_block_title(canvas, y, block)
    for index, row in enumerate(block.rows):
        _draw_rule(canvas, y + (index + 1) * ROW, row, columns)
    if block.rest:
        last = y + (TOP_RULES + 1) * ROW
        label = texts.REST.format(count=block.rest.count)
        canvas.text(LEFT + 72, last, label, color=style.TEXT_MUTED)
        _numbers(
            canvas,
            last,
            (
                number(block.rest.prediction),
                "",
                number(block.rest.fitness, 2),
                str(block.rest.numerosity),
            ),
            columns,
            style.TEXT_MUTED,
        )


def _draw_expanded(
    canvas: Canvas, demo: Demo, trace: StepTrace, chosen: bool, columns: tuple[int, ...]
) -> None:
    """Das ganze Match Set als eine Liste mit Überschriften, blätterbar."""
    lines: list[tuple[ActionBlock, RuleRow | None]] = []
    for block in match_blocks(trace, None):
        if not chosen:
            block = replace(block, chosen=False)
        lines.append((block, None))
        lines += [(block, row) for row in block.rows]
    for index, (block, row) in enumerate(lines[demo.scroll : demo.scroll + EXPANDED_ROWS]):
        y = 122 + index * ROW
        if block.chosen:
            _background(canvas, y, ROW)
        if row is None:
            _draw_block_title(canvas, y, block)
        else:
            _draw_rule(canvas, y, row, columns)


def _draw_prediction_array(canvas: Canvas, y: float, trace: StepTrace) -> None:
    canvas.text(LEFT, y, texts.PREDICTION_ARRAY_PLAIN, "bold")
    canvas.text(LEFT, y + 21, f"({texts.PREDICTION_ARRAY})", color=style.TEXT_MUTED)
    for slot, action in enumerate((1, 0)):
        left = LEFT + 192 + slot * (BOX + 10)
        chosen = action == trace.action
        canvas.rect(
            left,
            y,
            BOX,
            38,
            style.AGENT if chosen else style.TEXT_MUTED,
            line=0 if chosen else 2,
        )
        color = style.BACKGROUND if chosen else style.TEXT
        label = texts.ACTIONS[action]
        if chosen:
            label += f"  {texts.RANDOM_CHOICE if trace.explored else texts.CHOSEN}"
        canvas.text(left + 12, y + 8, label, "bold", color=color, max_width=BOX - 80)
        value = trace.prediction_array[action]
        shown = "–" if value is None else number(value, 1)
        canvas.text(left + BOX - 12, y + 8, shown, "mono", color=color, anchor="topright")


def _change_line(row: ChangeRow) -> str:
    before, after = row.before, row.after
    names = texts.COLUMN_NAMES
    return (
        f"{names[0]} {number(before.prediction)} → {number(after.prediction)}  "
        f"{names[1]} {number(before.error)} → {number(after.error)}  "
        f"{names[2]} {number(before.fitness, 2)} → {number(after.fitness, 2)}"
    )


def _draw_update(canvas: Canvas, y: float, view: UpdateView, rows: int) -> float:
    width = canvas.text(LEFT, y, view.title, "bold", color=style.BASELINE)
    x = max(LEFT + 296, LEFT + width + 20)
    canvas.text(x, y, view.formula, max_width=RIGHT - x)
    y += ROW
    shown = view.rows[:rows]
    for row in shown:
        canvas.text(LEFT, y, row.condition, "mono")
        canvas.text(LEFT + 90, y, _change_line(row), max_width=RIGHT - LEFT - 90)
        if row.subsumed:
            canvas.text(RIGHT, y, texts.REMOVED, color=style.BASELINE, anchor="topright")
        y += ROW
    if view.total > len(shown):
        more = texts.MORE_CHANGED.format(count=view.total - len(shown))
        canvas.text(LEFT + 90, y, more, color=style.BASELINE)
        y += ROW
    return y


def _draw_note(canvas: Canvas, y: float, note: str) -> float:
    canvas.rect(LEFT - 8, y, 4, 22, style.BASELINE)
    canvas.text(LEFT, y, note, "bold", color=style.BASELINE, max_width=RIGHT - LEFT)
    return y + 24


def _draw_learning(canvas: Canvas, y: float, demo: Demo, trace: StepTrace) -> None:
    """Je Stufe: Covering, dann Update (vorher → nachher), dann GA und Subsumption."""
    events = event_lines(trace)
    covering = 1 if trace.covered else 0
    notes = events[:covering]
    if demo.stage >= 4:
        views = update_views(trace, demo.session.config.gamma)
        if not views:
            canvas.text(LEFT, y, texts.NO_UPDATE, color=style.TEXT_MUTED)
            y += ROW
        for view in views:
            y = _draw_update(canvas, y, view, 1 if len(views) > 1 else TOP_RULES)
        if demo.message:
            notes.append(demo.message)
    if demo.stage >= 5:
        notes += events[covering:]
    if len(notes) > 3:
        notes = notes[:2] + ["  ·  ".join(notes[2:])]
    for note in notes:
        y = _draw_note(canvas, y, note)
    hint = texts.NEXT_DECISION
    if demo.stage < demo.last_stage:
        hint = texts.STAGE_HINTS[demo.stage + 1]
    canvas.text(16, 672, hint, color=style.TEXT_MUTED)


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


def draw_bits(canvas: Canvas, demo: Demo) -> None:
    """Die sechs Fragen mit ihrer Antwort und den Messwerten dahinter."""
    flappy = demo.session.env.config
    snapshot = demo.snapshot
    view = bit_view(snapshot.bird_y, snapshot.bird_velocity, snapshot.pipes, flappy)
    _draw_state(canvas, view.state)
    canvas.text(LEFT, 100, texts.BITS_INTRO)
    limits = {"fast": number(flappy.fast_fall_velocity), "near": number(flappy.near_distance)}
    rows = zip(view.state, texts.BIT_QUESTIONS, strict=True)
    for index, (bit, (question, seen)) in enumerate(rows):
        y = 138 + index * 50
        yes = bit == "1"
        if yes:
            # Grau, nicht Blau: Blau heißt in der Demo „vom Agenten gewählt“.
            canvas.rect(LEFT - 8, y - 8, RIGHT - LEFT + 14, 44, style.GRID)
        canvas.text(LEFT, y, texts.BIT.format(number=index + 1), "bold")
        canvas.text(LEFT + 70, y - 4, bit, "mono", 24)
        canvas.text(LEFT + 108, y, question, max_width=330)
        canvas.text(LEFT + 452, y, seen.format(**limits), color=style.TEXT_MUTED, max_width=300)
        canvas.text(RIGHT, y, texts.YES if yes else texts.NO, "bold", anchor="topright")
    canvas.text(LEFT, 448, texts.BITS_MEASURED, "bold")
    height = texts.BITS_BELOW if view.below_center > 0 else texts.BITS_ABOVE
    lines = (
        height.format(value=number(abs(view.below_center))),
        texts.BITS_VELOCITY.format(value=number(view.velocity, 1)),
        texts.BITS_DISTANCE.format(value=number(view.distance)),
    )
    for index, line in enumerate(lines):
        canvas.text(LEFT, 478 + index * 28, line)
    canvas.line((0, 582), (1280, 582), style.GRID, 2)
    canvas.text(16, 602, texts.BITS_RULES)
    canvas.text(16, 636, texts.BITS_COUNT, color=style.TEXT_MUTED)
