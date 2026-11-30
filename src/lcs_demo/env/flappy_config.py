"""Alle Konstanten der Flappy-Umgebung. Einheiten: Pixel und Frames, y wächst nach unten."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FlappyConfig:
    world_width: float = 480.0
    world_height: float = 600.0
    bird_x: float = 100.0
    bird_radius: float = 12.0  # halbe Kantenlänge der quadratischen Trefferfläche
    gravity: float = 0.5
    flap_velocity: float = -7.0
    max_fall_velocity: float = 10.0
    pipe_width: float = 70.0
    gap_height: float = 160.0
    pipe_speed: float = 3.0
    pipe_spacing: float = 240.0  # Vorderkante zu Vorderkante: 80 Frames
    first_pipe_x: float = 300.0
    gap_margin: float = 60.0  # Mindestabstand der Lücke zu Decke und Boden
    fast_fall_velocity: float = 4.0  # darüber gilt „fällt schnell“
    near_distance: float = 90.0  # darunter gilt „Rohr nah“
    decision_interval: int = 4  # k: eine Entscheidung alle k Frames
    max_pipes: int = 200  # Episodengrenze, kein Absturz
    reward_pass: float = 1000.0
    reward_survive: float = 0.0
    reward_crash: float = 0.0
    reward_in_gap: float = 0.0  # je Entscheidung, die in Lückenhöhe endet
