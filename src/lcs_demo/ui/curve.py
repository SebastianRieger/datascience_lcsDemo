"""Die Lernkurve unten, direkt mit pygame gezeichnet."""

from lcs_demo import style
from lcs_demo.ui import texts
from lcs_demo.ui.canvas import Canvas
from lcs_demo.ui.controller import LIVE_PIPE_CAP, Demo, Mode
from lcs_demo.ui.panel import draw_legend

LEFT, RIGHT, TOP, BASE = 70, 1264, 624, 694
BUDGET = 200_000


def draw_curve(canvas: Canvas, demo: Demo) -> None:
    trainer = demo.trainer
    status = demo.message if demo.message != texts.CRASHED else ""
    if trainer is None and demo.mode is not Mode.TRAINED:
        # Die Kurve gehört zum dritten Vortragsteil; sonst nur Legende und Meldung.
        if demo.mode is Mode.STEP:
            canvas.line((0, 582), (1280, 582), style.GRID, 2)
            draw_legend(canvas, 16, 598)
        canvas.text(RIGHT, 690, status, color=style.BASELINE, anchor="topright")
        return
    canvas.line((0, 582), (1280, 582), style.GRID, 2)
    if trainer is not None:
        points = [(row.decisions, row.mean_pipes) for row in trainer.evaluations]
        budget, highest, caption = trainer.spec.decisions, LIVE_PIPE_CAP, texts.CURVE_LIVE
        percent = round(100 * trainer.decisions_done / trainer.spec.decisions)
        status = texts.TRAINING.format(percent=percent)
        marker = None
    else:
        points = demo.stored_curve
        budget, highest, caption = BUDGET, 200, texts.CURVE_STORED
        marker = demo.stored.time if demo.trained is None else None

    canvas.text(LEFT + 8, 588, caption)
    canvas.text(RIGHT, 588, status, color=style.BASELINE, anchor="topright")
    canvas.text(60, TOP - 10, str(highest), color=style.TEXT_MUTED, anchor="topright")
    canvas.text(60, BASE - 18, "0", color=style.TEXT_MUTED, anchor="topright")
    canvas.text(LEFT, 696, "0", color=style.TEXT_MUTED)
    axis = texts.CURVE_AXIS.format(value=f"{budget:,}".replace(",", "."))
    canvas.text(RIGHT, 696, axis, color=style.TEXT_MUTED, anchor="topright")
    canvas.line((LEFT, BASE), (RIGHT, BASE), style.TEXT_MUTED)

    def at(decisions: float, pipes: float) -> tuple[float, float]:
        x = LEFT + (RIGHT - LEFT) * decisions / budget
        return x, BASE - (BASE - TOP) * min(pipes, highest) / highest

    line = [at(decisions, pipes) for decisions, pipes in points]
    canvas.lines(line, style.AGENT, 3)
    for x, y in line:
        canvas.circle(x, y, 3, style.AGENT)
    if marker is not None:
        value = next((pipes for decisions, pipes in points if decisions == marker), None)
        if value is not None:
            x, y = at(marker, value)
            canvas.circle(x, y, 7, style.AGENT)
            canvas.text(x + 12, y - 10, texts.CURVE_STORED_MARK, color=style.AGENT)
