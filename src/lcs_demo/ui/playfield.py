"""Das Spielfeld mit den sichtbaren Sensorgrößen."""

from lcs_demo import style
from lcs_demo.env.flappy_config import FlappyConfig
from lcs_demo.ui import texts
from lcs_demo.ui.canvas import Canvas
from lcs_demo.ui.controller import Snapshot

LEFT, TOP, HEIGHT = 16, 56, 515
MIN_SENSOR_LENGTH = 60.0  # so bleiben die Höhengrenzen auch im Rohr sichtbar


def sensor_end(bird_x: float, pipe_front: float) -> float:
    """Die Sensorlinien reichen bis zum nächsten Rohr, mindestens aber ein Stück weit."""
    return max(pipe_front, bird_x + MIN_SENSOR_LENGTH)


def draw_playfield(
    canvas: Canvas, snapshot: Snapshot, flappy: FlappyConfig, bit_numbers: bool = False
) -> None:
    scale = HEIGHT / flappy.world_height

    def x_at(world_x: float) -> float:
        return LEFT + world_x * scale

    def y_at(world_y: float) -> float:
        return TOP + world_y * scale

    width = flappy.world_width * scale
    half = flappy.gap_height / 2
    for x, gap in snapshot.pipes:
        left, right = max(x, 0.0), min(x + flappy.pipe_width, flappy.world_width)
        if right > left:
            top_height = (gap - half) * scale
            canvas.rect(x_at(left), TOP, (right - left) * scale, top_height, style.PIPE)
            bottom = y_at(gap + half)
            canvas.rect(
                x_at(left), bottom, (right - left) * scale, TOP + HEIGHT - bottom, style.PIPE
            )

    # Sensoren: die drei Grenzen der Höhenbits bis zur Vorderkante des nächsten Rohrs.
    rear = flappy.bird_x - flappy.bird_radius
    next_x, next_gap = next((x, g) for x, g in snapshot.pipes if x + flappy.pipe_width >= rear)
    bird_x, bird_y = x_at(flappy.bird_x), y_at(snapshot.bird_y)
    end = sensor_end(bird_x, x_at(min(next_x, flappy.world_width)))
    for level in (next_gap - half, next_gap, next_gap + half):
        position = bird_x
        while position < end:
            canvas.line(
                (position, y_at(level)),
                (min(position + 6, end), y_at(level)),
                style.TEXT_MUTED,
                2 if level == next_gap else 1,
            )
            position += 12
    canvas.text(bird_x + 20, y_at(next_gap) - 24, texts.GAP_CENTER, color=style.TEXT_MUTED)
    if bit_numbers:  # welche Linie zu welchem Bit gehört
        levels = (next_gap - half, next_gap, next_gap + half)
        for number, level in enumerate(levels, start=1):
            label = texts.BIT.format(number=number)
            canvas.text(
                bird_x - 18, y_at(level), label, "bold",
                anchor="midright",
            )

    # Schwelle „Rohr nah“
    near = x_at(flappy.bird_x + flappy.near_distance)
    canvas.line((near, TOP + HEIGHT - 56), (near, TOP + HEIGHT - 6), style.TEXT_MUTED, 2)
    label_y = TOP + HEIGHT - 30
    canvas.text(near - 8, label_y, texts.NEAR, color=style.TEXT_MUTED, anchor="topright")
    canvas.text(near + 8, label_y, texts.FAR, color=style.TEXT_MUTED)
    if bit_numbers:
        label = texts.BIT.format(number=6)
        canvas.text(
            near, TOP + HEIGHT - 60, label, "bold", anchor="midbottom"
        )

    size = 2 * flappy.bird_radius * scale
    canvas.rect(bird_x - size / 2, bird_y - size / 2, size, size, style.TEXT)
    canvas.rect(LEFT, TOP, width, HEIGHT, style.TEXT_MUTED, line=1)
    if snapshot.crashed:
        canvas.text(
            LEFT + width / 2, TOP + 8, texts.CRASH, "bold", 22, style.BASELINE, anchor="midtop"
        )
