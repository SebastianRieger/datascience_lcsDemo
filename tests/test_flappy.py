import pytest
from helpers import rng

from lcs_demo.env.flappy import FlappyEnv, Pipe
from lcs_demo.env.flappy_config import FlappyConfig


def env_with(config: FlappyConfig | None = None, pipe: Pipe | None = None) -> FlappyEnv:
    env = FlappyEnv(rng(), config or FlappyConfig())
    if pipe is not None:
        env.pipes = [pipe]
    return env


def test_gravity_one_frame() -> None:
    env = env_with()
    env.step_frame(False)
    assert (env.bird_velocity, env.bird_y) == (0.5, 300.5)


def test_flap_sets_velocity() -> None:
    env = env_with()
    env.bird_velocity = 3.0
    env.step_frame(True)
    assert (env.bird_velocity, env.bird_y) == (-6.5, 293.5)


def test_fall_speed_is_limited() -> None:
    env = env_with()
    env.bird_velocity = 9.8
    env.step_frame(False)
    assert env.bird_velocity == 10.0


@pytest.mark.parametrize(("y", "velocity"), [(587.0, 5.0), (13.0, -5.0)])
def test_floor_and_ceiling_crash(y: float, velocity: float) -> None:
    env = env_with()
    env.bird_y, env.bird_velocity = y, velocity
    env.step_frame(False)
    assert env.crashed and env.end_of_problem()


def test_pipe_collision_outside_gap() -> None:
    env = env_with(pipe=Pipe(90.0, 460.0))
    env.step_frame(False)
    assert env.crashed


def test_no_collision_inside_gap() -> None:
    env = env_with(pipe=Pipe(90.0, 300.0))
    env.step_frame(False)
    assert not env.crashed


def test_pass_counts_once() -> None:
    env = env_with(pipe=Pipe(20.0, 300.0))
    assert env.step_frame(False) == 1
    assert env.step_frame(False) == 0
    assert env.pipes_passed == 1


def test_execute_reward_for_passing() -> None:
    env = env_with(pipe=Pipe(20.0, 300.0))
    assert env.execute(0) == 1000.0


def test_execute_reward_for_surviving() -> None:
    assert env_with(FlappyConfig(reward_survive=100.0)).execute(0) == 100.0
    assert env_with().execute(0) == 0.0


def test_execute_reward_for_crash() -> None:
    env = env_with(FlappyConfig(reward_survive=100.0, reward_crash=0.0))
    env.bird_y, env.bird_velocity = 585.0, 5.0
    assert env.execute(0) == 0.0
    assert env.crashed


def test_execute_flaps_only_in_first_frame() -> None:
    env = env_with()
    env.execute(1)
    assert env.bird_velocity == -5.0  # -6.5, dann drei Frames Schwerkraft


def test_pipe_spacing_and_gap_range() -> None:
    env = env_with()
    centers = []
    for _ in range(2000):
        env.bird_y, env.bird_velocity = env.next_pipe().gap_center, -0.5
        env.step_frame(False)
        pipes = env.pipes
        gaps = [b.x - a.x for a, b in zip(pipes, pipes[1:], strict=False)]
        assert all(gap == pytest.approx(240.0) for gap in gaps)
        centers += [pipe.gap_center for pipe in pipes]
    assert min(centers) >= 140.0 and max(centers) <= 460.0


def test_same_seed_same_run() -> None:
    def run() -> list[tuple[float, float, int]]:
        env = FlappyEnv(rng())
        states = []
        for step in range(40):
            env.execute(int(step % 3 == 0))
            states.append((env.bird_y, env.next_pipe().gap_center, env.pipes_passed))
        return states

    assert run() == run()


def test_truncated_is_not_end_of_problem() -> None:
    env = env_with(FlappyConfig(max_pipes=1), Pipe(20.0, 300.0))
    assert not env.truncated
    env.execute(0)
    assert env.truncated and not env.end_of_problem()


def test_reward_for_being_at_gap_height() -> None:
    config = FlappyConfig(reward_in_gap=100.0)
    inside = env_with(config, Pipe(300.0, 300.0))
    assert inside.execute(0) == 100.0
    outside = env_with(config, Pipe(300.0, 460.0))  # Lücke 380..540, Vogel bei 300
    assert outside.execute(0) == 0.0


def test_no_gap_reward_on_crash() -> None:
    env = env_with(FlappyConfig(reward_in_gap=100.0), Pipe(90.0, 300.0))
    env.bird_y = 225.0  # Mitte in der Lücke (220..380), Oberkante des Vogels nicht
    assert env.execute(0) == 0.0
    assert env.crashed
