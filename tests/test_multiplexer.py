from helpers import rng

from lcs_demo.env.multiplexer import Multiplexer


def test_correct_action() -> None:
    env = Multiplexer(rng())
    assert env.correct_action("001000") == 1  # Adresse 00: erstes Datenbit
    assert env.correct_action("110001") == 1  # Adresse 11: viertes Datenbit
    assert env.correct_action("010000") == 0


def test_reward_and_end_of_problem() -> None:
    env = Multiplexer(rng())
    right = env.correct_action(env.observe())
    assert env.execute(right) == 1000.0
    assert env.end_of_problem()
    env.reset()
    assert not env.end_of_problem()
    wrong = 1 - env.correct_action(env.observe())
    assert env.execute(wrong) == 0.0


def test_observations_are_six_bits() -> None:
    env = Multiplexer(rng())
    situation = env.observe()
    assert len(situation) == 6 and set(situation) <= {"0", "1"}
