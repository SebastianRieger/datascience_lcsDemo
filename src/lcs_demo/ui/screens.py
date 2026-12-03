"""Setzt die Bildschirme zusammen: Hauptansicht, Hilfe, gelernte Regeln, Fazit."""

from lcs_demo import style
from lcs_demo.env.encoding import describe_state
from lcs_demo.ui import texts
from lcs_demo.ui.canvas import Canvas
from lcs_demo.ui.controller import (
    EXPANDED_ROWS,
    PRESENTATION_STEPS,
    Demo,
    Mode,
    Screen,
)
from lcs_demo.ui.curve import draw_curve
from lcs_demo.ui.panel import draw_bits, draw_panel
from lcs_demo.ui.playfield import draw_playfield
from lcs_demo.ui.view_model import (
    ActionBlock,
    RulesView,
    condition_text,
    number,
    parameter_rows,
)
from lcs_demo.xcs.classifier import Classifier

MODE_TITLES = {
    Mode.RANDOM: texts.MODE_RANDOM,
    Mode.STEP: texts.MODE_STEP,
    Mode.TRAINED: texts.MODE_TRAINED,
}


def progress_dot_x(index: int) -> float:
    """Mittelpunkt des Fortschrittspunkts; der letzte endet links von „[H] Hilfe“."""
    return 1128 - (PRESENTATION_STEPS - 1 - index) * 24


def draw(canvas: Canvas, demo: Demo) -> None:
    canvas.begin()
    _draw_header(canvas, demo)
    if demo.screen is Screen.HELP:
        _draw_help(canvas)
    elif demo.screen is Screen.RULES:
        _draw_rules(canvas, demo)
    elif demo.screen is Screen.SUMMARY:
        _draw_summary(canvas)
    elif demo.screen is Screen.PARAMETERS:
        _draw_parameters(canvas, demo)
    elif demo.screen is Screen.WHY:
        _draw_why(canvas)
    elif demo.screen is Screen.BITS:
        draw_playfield(canvas, demo.snapshot, demo.session.env.config, bit_numbers=True)
        draw_bits(canvas, demo)
    else:
        draw_playfield(canvas, demo.snapshot, demo.session.env.config)
        draw_panel(canvas, demo)
        draw_curve(canvas, demo)


def _draw_header(canvas: Canvas, demo: Demo) -> None:
    title = {
        Screen.MAIN: MODE_TITLES[demo.mode],
        Screen.HELP: texts.HELP_TITLE,
        Screen.RULES: texts.RULES_TITLE,
        Screen.SUMMARY: texts.SUMMARY_TITLE,
        Screen.BITS: texts.BITS_TITLE,
        Screen.PARAMETERS: texts.PARAMETERS_TITLE,
        Screen.WHY: texts.WHY_TITLE,
    }[demo.screen]
    if demo.screen is Screen.MAIN and demo.prepared and demo.mode is Mode.STEP:
        title = f"{title}  ·  {texts.PREPARED}"
    width = canvas.text(16, 12, title, "bold", 22)
    if demo.screen is Screen.MAIN:
        parts = [texts.SEED.format(seed=demo.seed)]
        if demo.mode is Mode.STEP:
            parts.insert(0, texts.STEP.format(step=demo.step_count))
        if demo.mode is not Mode.RANDOM:
            parts.append(texts.EXPLORE if demo.explore else texts.EXPLOIT)
        if demo.mode is not Mode.STEP:
            speed = f"{demo.speed:g}".replace(".", ",")
            parts.append(texts.PAUSED if demo.paused else texts.SPEED.format(speed=speed))
        canvas.text(16 + width + 28, 15, "  ·  ".join(parts), color=style.TEXT_MUTED)
    if demo.presentation_step is not None:
        for index in range(PRESENTATION_STEPS):
            active = index + 1 == demo.presentation_step
            canvas.circle(
                progress_dot_x(index),
                26,
                7,
                style.AGENT if active else style.TEXT_MUTED,
                line=0 if active else 2,
            )
    canvas.text(1264, 15, texts.HELP_HINT, color=style.TEXT_MUTED, anchor="topright")
    canvas.line((0, 48), (1280, 48), style.GRID, 2)


def _draw_help(canvas: Canvas) -> None:
    for index, (key, effect) in enumerate(texts.HELP):
        y = 66 + index * 35
        canvas.text(160, y, key, "mono", 22)
        canvas.text(380, y, effect, size=22)


def _draw_why(canvas: Canvas) -> None:
    canvas.text(64, 64, texts.WHY_INTRO, "bold", 22, max_width=1152)
    for index, (heading, lines, kind) in enumerate(texts.WHY_POINTS):
        y = 112 + index * 108
        canvas.text(64, y, heading, "bold", 22)
        measured = kind == texts.WHY_MEASURED
        canvas.text(
            1216,
            y + 2,
            kind,
            "bold" if measured else "sans",
            20,
            style.TEXT if measured else style.TEXT_MUTED,
            anchor="topright",
        )
        for number_, line in enumerate(lines):
            canvas.text(64, y + 34 + number_ * 30, line, size=20, max_width=1152)
    canvas.line((64, 548), (1216, 548), style.GRID, 2)
    for index, line in enumerate(texts.WHY_CLOSING):
        font = "bold" if index == 0 else "sans"
        canvas.text(64, 564 + index * 32, line, font, 20, max_width=1152)


def _draw_parameters(canvas: Canvas, demo: Demo) -> None:
    for index, (name, value, meaning) in enumerate(parameter_rows(demo.session.config)):
        y = 84 + index * 54
        canvas.text(64, y, name, "mono", 24)
        canvas.text(340, y, value, "mono", 24, anchor="topright")
        canvas.text(390, y, meaning, size=22, max_width=826)
    canvas.line((64, 578), (1216, 578), style.GRID, 2)
    canvas.text(64, 598, texts.PARAMETERS_EXPLORE, size=20)
    stored = f"{demo.trained_p_explr:g}".replace(".", ",")
    note = texts.PARAMETERS_STORED.format(value=stored)
    canvas.text(64, 636, note, size=20, color=style.TEXT_MUTED)


def _rule_line(canvas: Canvas, y: float, rule: Classifier, size: int) -> None:
    canvas.text(64, y, rule.condition, "mono", size)
    canvas.text(180, y, condition_text(rule.condition), size=size, max_width=580)
    canvas.text(780, y, f"→ {texts.ACTIONS[rule.action]}", "bold", size)
    payoff = texts.RULES_PAYOFF.format(value=number(rule.prediction))
    canvas.text(1216, y, payoff, size=size, color=style.TEXT_MUTED, anchor="topright")


def _draw_rules(canvas: Canvas, demo: Demo) -> None:
    view: RulesView = demo.rules_view()
    canvas.text(64, 72, texts.RULES_ENOUGH.format(count=len(view.rules)), "bold", 22)
    if demo.expanded:
        shown = view.rules[demo.scroll : demo.scroll + EXPANDED_ROWS]
        for index, rule in enumerate(shown):
            _rule_line(canvas, 118 + index * 36, rule, 20)
        canvas.text(64, 640, texts.RULES_NOTE, color=style.TEXT_MUTED)
        position = texts.RULES_SHOWN.format(
            first=demo.scroll + 1, last=demo.scroll + len(shown), count=len(view.rules)
        )
        canvas.text(1216, 74, position, color=style.TEXT_MUTED, anchor="topright")
        return
    for index, rule in enumerate(view.featured):
        _rule_line(canvas, 128 + index * 56, rule, 22)
    canvas.line((64, 290), (1216, 290), style.GRID, 2)
    state = describe_state(view.example_state)
    canvas.text(64, 308, texts.RULES_EXAMPLE.format(state=state), "bold", 22)
    canvas.text(64, 346, texts.RULES_ALL_TOGETHER, size=20)
    for slot, block in enumerate(view.example_blocks):
        _draw_votes(canvas, 64 + slot * 596, block, view.example_predictions[block.action])
    canvas.text(64, 600, texts.RULES_NOTE, color=style.TEXT_MUTED)
    canvas.text(64, 640, texts.RULES_EXPAND.format(count=len(view.rules)), color=style.TEXT_MUTED)


def _draw_votes(canvas: Canvas, left: float, block: ActionBlock, value: float | None) -> None:
    """Eine Aktion: ihr Wert und darunter die Regeln, aus denen er entsteht."""
    color = style.BACKGROUND if block.chosen else style.TEXT
    canvas.rect(
        left, 384, 556, 52, style.AGENT if block.chosen else style.TEXT_MUTED,
        line=0 if block.chosen else 2,
    )
    canvas.text(left + 16, 396, texts.ACTIONS[block.action], "bold", 22, color)
    shown = "–" if value is None else number(value)
    canvas.text(left + 540, 396, shown, "mono", 22, color, anchor="topright")
    total = sum(row.fitness for row in block.rows) + (block.rest.fitness if block.rest else 0)
    lines = [(row.condition, "mono", row.prediction, row.fitness) for row in block.rows]
    if block.rest:
        label = texts.REST.format(count=block.rest.count)
        lines.append((label, "sans", block.rest.prediction, block.rest.fitness))
    for index, (label, font, prediction, fitness) in enumerate(lines):
        y = 450 + index * 32
        canvas.text(left + 16, y, label, font, max_width=270)
        vote = texts.RULES_VOTE.format(value=number(prediction))
        canvas.text(left + 390, y, vote, anchor="topright")
        weight = texts.RULES_WEIGHT.format(value=number(100 * fitness / total))
        canvas.text(left + 540, y, weight, color=style.TEXT_MUTED, anchor="topright")


def _draw_summary(canvas: Canvas) -> None:
    columns = (
        (64, texts.SUMMARY_LCS, texts.LCS_STRENGTHS, texts.LCS_WEAKNESSES),
        (700, texts.SUMMARY_NN, texts.NN_STRENGTHS, texts.NN_WEAKNESSES),
    )
    for x, heading, strengths, weaknesses in columns:
        canvas.text(x, 88, heading, "bold", 30, style.AGENT if x == 64 else style.TEXT)
        canvas.line((x, 136), (x + 520, 136), style.GRID, 2)
        for top, label, items in ((164, texts.STRENGTHS, strengths),
                                  (412, texts.WEAKNESSES, weaknesses)):
            canvas.text(x, top, label, "bold", 24)
            for index, item in enumerate(items):
                canvas.text(x, top + 44 + index * 40, item, size=22, max_width=560)
