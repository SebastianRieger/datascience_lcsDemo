"""Setzt die Bildschirme zusammen: Hauptansicht, Hilfe, gelernte Regeln, Fazit."""

from lcs_demo import style
from lcs_demo.env.encoding import describe_state
from lcs_demo.ui import texts
from lcs_demo.ui.canvas import Canvas
from lcs_demo.ui.controller import EXPANDED_ROWS, Demo, Mode, Screen
from lcs_demo.ui.curve import draw_curve
from lcs_demo.ui.panel import draw_panel
from lcs_demo.ui.playfield import draw_playfield
from lcs_demo.ui.view_model import RulesView, condition_text, number
from lcs_demo.xcs.classifier import Classifier

MODE_TITLES = {
    Mode.RANDOM: texts.MODE_RANDOM,
    Mode.STEP: texts.MODE_STEP,
    Mode.TRAINED: texts.MODE_TRAINED,
}


def draw(canvas: Canvas, demo: Demo) -> None:
    canvas.begin()
    _draw_header(canvas, demo)
    if demo.screen is Screen.HELP:
        _draw_help(canvas)
    elif demo.screen is Screen.RULES:
        _draw_rules(canvas, demo)
    elif demo.screen is Screen.SUMMARY:
        _draw_summary(canvas)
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
        for index in range(5):
            active = index + 1 == demo.presentation_step
            canvas.circle(
                1040 + index * 24,
                26,
                7,
                style.AGENT if active else style.TEXT_MUTED,
                line=0 if active else 2,
            )
    canvas.text(1264, 15, texts.HELP_HINT, color=style.TEXT_MUTED, anchor="topright")
    canvas.line((0, 48), (1280, 48), style.GRID, 2)


def _draw_help(canvas: Canvas) -> None:
    for index, (key, effect) in enumerate(texts.HELP):
        y = 72 + index * 39
        canvas.text(160, y, key, "mono", 22)
        canvas.text(380, y, effect, size=22)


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
    canvas.line((64, 308), (1216, 308), style.GRID, 2)
    state = describe_state(view.example_state)
    canvas.text(64, 332, texts.RULES_EXAMPLE.format(state=state), "bold", 22)
    canvas.text(64, 376, texts.RULES_ALL_TOGETHER, size=20)
    for slot, action in enumerate((1, 0)):
        left = 64 + slot * 372
        chosen = action == view.example_action
        canvas.rect(
            left, 416, 352, 52, style.AGENT if chosen else style.TEXT_MUTED,
            line=0 if chosen else 2,
        )
        color = style.BACKGROUND if chosen else style.TEXT
        canvas.text(left + 16, 428, texts.ACTIONS[action], "bold", 22, color)
        value = view.example_predictions[action]
        shown_value = "–" if value is None else number(value)
        canvas.text(left + 336, 428, shown_value, "mono", 22, color, anchor="topright")
    canvas.text(64, 520, texts.RULES_NOTE, color=style.TEXT_MUTED)
    canvas.text(64, 560, texts.RULES_EXPAND.format(count=len(view.rules)), color=style.TEXT_MUTED)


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
