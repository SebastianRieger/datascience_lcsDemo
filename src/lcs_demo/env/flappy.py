"""Eigene schlichte Flappy-Umgebung: fester Zeitschritt, ohne Rendering, deterministisch."""

from dataclasses import dataclass

import numpy as np

from lcs_demo.env.encoding import encode
from lcs_demo.env.flappy_config import FlappyConfig


@dataclass
class Pipe:
    x: float  # Vorderkante
    gap_center: float
    passed: bool = False


class FlappyEnv:
    """Aktionen: 0 = nicht springen, 1 = springen. Erfüllt die Environment-Schnittstelle."""

    num_actions = 2

    def __init__(self, rng: np.random.Generator, config: FlappyConfig | None = None) -> None:
        self.config = config or FlappyConfig()
        self._rng = rng
        self.reset()

    def reset(self) -> None:
        self.bird_y = self.config.world_height / 2
        self.bird_velocity = 0.0
        self.crashed = False
        self.pipes_passed = 0
        self.pipes = [self._new_pipe(self.config.first_pipe_x)]
        self._add_pipes()

    def _new_pipe(self, x: float) -> Pipe:
        lowest = self.config.gap_margin + self.config.gap_height / 2
        return Pipe(x, float(self._rng.uniform(lowest, self.config.world_height - lowest)))

    def _add_pipes(self) -> None:
        while self.pipes[-1].x < self.config.world_width:
            self.pipes.append(self._new_pipe(self.pipes[-1].x + self.config.pipe_spacing))

    def next_pipe(self) -> Pipe:
        """Das erste Rohr, dessen Hinterkante der Vogel noch nicht passiert hat."""
        rear = self.config.bird_x - self.config.bird_radius
        return next(p for p in self.pipes if p.x + self.config.pipe_width >= rear)

    def step_frame(self, flap: bool) -> int:
        """Ein Frame Physik. Gibt die Zahl der in diesem Frame passierten Rohre zurück."""
        if self.crashed:
            return 0
        c = self.config
        if flap:
            self.bird_velocity = c.flap_velocity
        self.bird_velocity = min(self.bird_velocity + c.gravity, c.max_fall_velocity)
        self.bird_y += self.bird_velocity
        for pipe in self.pipes:
            pipe.x -= c.pipe_speed
        self._add_pipes()
        self.pipes = [p for p in self.pipes if p.x + c.pipe_width > 0]

        self.crashed = self._collides()
        if self.crashed:
            return 0
        passed = 0
        for pipe in self.pipes:
            if not pipe.passed and pipe.x + c.pipe_width < c.bird_x - c.bird_radius:
                pipe.passed = True
                passed += 1
        self.pipes_passed += passed
        return passed

    def _collides(self) -> bool:
        c = self.config
        top, bottom = self.bird_y - c.bird_radius, self.bird_y + c.bird_radius
        if top < 0 or bottom > c.world_height:
            return True
        for pipe in self.pipes:
            overlaps = (
                pipe.x < c.bird_x + c.bird_radius
                and pipe.x + c.pipe_width > c.bird_x - c.bird_radius
            )
            half_gap = c.gap_height / 2
            if overlaps and (
                top < pipe.gap_center - half_gap or bottom > pipe.gap_center + half_gap
            ):
                return True
        return False

    def observe(self) -> str:
        pipe = self.next_pipe()
        return encode(
            self.bird_y,
            self.bird_velocity,
            pipe.x - self.config.bird_x,
            pipe.gap_center,
            self.config,
        )

    def execute(self, action: int) -> float:
        """Eine Entscheidung: k Frames, gesprungen wird nur im ersten."""
        reward = 0.0
        for frame in range(self.config.decision_interval):
            reward += self.step_frame(action == 1 and frame == 0) * self.config.reward_pass
            if self.crashed:
                break
        return reward + self._state_reward()

    def reward(self, passed_pipes: int) -> float:
        """Reward einer Entscheidung, deren Frames gerade gerechnet wurden."""
        return passed_pipes * self.config.reward_pass + self._state_reward()

    def _state_reward(self) -> float:
        """Der Teil des Rewards, der vom Zustand am Ende der Entscheidung abhängt."""
        if self.crashed:
            return self.config.reward_crash
        reward = 0.0
        half_gap = self.config.gap_height / 2
        if abs(self.bird_y - self.next_pipe().gap_center) < half_gap:
            reward += self.config.reward_in_gap
        return reward + self.config.reward_survive

    def end_of_problem(self) -> bool:
        """Nur ein Absturz beendet das Problem; die Rohrgrenze ist kein Absturz."""
        return self.crashed

    @property
    def truncated(self) -> bool:
        return not self.crashed and self.pipes_passed >= self.config.max_pipes
