"""Zustandskodierung in 6 Bits (Stufenkodierung) und ihr deutscher Klartext.

Bits 1 bis 3 beschreiben die Höhe, Bits 4 und 5 die Geschwindigkeit, Bit 6 den Abstand.
"""

from itertools import product

from lcs_demo.env.flappy_config import FlappyConfig

BIT_LABELS = (
    "unter der Oberkante der Lücke",
    "unter der Mitte der Lücke",
    "unter der Unterkante der Lücke",
    "fällt",
    "fällt schnell",
    "Rohr nah",
)

# Jede Stufe als Bitmuster ihrer Gruppe, von oben nach unten bzw. steigend nach fallend.
_HEIGHT = ("000", "100", "110", "111")
_VELOCITY = ("00", "10", "11")
_DISTANCE = ("0", "1")

# Welche Stufen eine Bedingung zulässt → Klartext. Alle Stufen zugelassen: kein Text.
_HEIGHT_TEXT: dict[tuple[int, ...], str] = {
    (0,): "über der Lücke",
    (1,): "obere Lückenhälfte",
    (2,): "untere Lückenhälfte",
    (3,): "unter der Lücke",
    (0, 1): "über der Mitte",
    (1, 2): "in der Lücke",
    (2, 3): "unter der Mitte",
    (0, 1, 2): "nicht unter der Lücke",
    (1, 2, 3): "nicht über der Lücke",
}
_VELOCITY_TEXT: dict[tuple[int, ...], str] = {
    (0,): "steigt",
    (1,): "fällt langsam",
    (2,): "fällt schnell",
    (1, 2): "fällt",
    (0, 1): "fällt nicht schnell",
}
_DISTANCE_TEXT: dict[tuple[int, ...], str] = {(0,): "Rohr fern", (1,): "Rohr nah"}


def encode(
    bird_y: float, velocity: float, pipe_dx: float, gap_center: float, config: FlappyConfig
) -> str:
    """pipe_dx ist die Vorderkante des nächsten Rohrs minus die Vogelposition."""
    half_gap = config.gap_height / 2
    bits = (
        bird_y > gap_center - half_gap,
        bird_y > gap_center,
        bird_y > gap_center + half_gap,
        velocity > 0,
        velocity > config.fast_fall_velocity,
        pipe_dx < config.near_distance,
    )
    return "".join("1" if bit else "0" for bit in bits)


def _allowed(condition: str, levels: tuple[str, ...]) -> tuple[int, ...]:
    """Nummern der Stufen, die zum Teil der Bedingung passen."""
    return tuple(
        number
        for number, pattern in enumerate(levels)
        if all(c in ("#", bit) for c, bit in zip(condition, pattern, strict=True))
    )


def describe_condition(condition: str) -> str | None:
    """Klartext einer Bedingung. None, wenn kein möglicher Zustand passt."""
    groups = (
        (_allowed(condition[0:3], _HEIGHT), _HEIGHT, _HEIGHT_TEXT),
        (_allowed(condition[3:5], _VELOCITY), _VELOCITY, _VELOCITY_TEXT),
        (_allowed(condition[5:6], _DISTANCE), _DISTANCE, _DISTANCE_TEXT),
    )
    parts = []
    for allowed, levels, texts in groups:
        if not allowed:
            return None
        if len(allowed) < len(levels):
            parts.append(texts[allowed])
    return " · ".join(parts) if parts else "immer"


def describe_state(state: str) -> str:
    text = describe_condition(state)
    if text is None:
        raise ValueError(f"Kein möglicher Zustand: {state!r}")
    return text


ALL_STATES = tuple("".join(parts) for parts in product(_HEIGHT, _VELOCITY, _DISTANCE))
