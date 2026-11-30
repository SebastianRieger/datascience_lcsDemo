import numpy as np

from lcs_demo.env.encoding import BIT_LABELS, describe_condition, describe_state, encode
from lcs_demo.env.flappy import FlappyEnv
from lcs_demo.env.flappy_config import FlappyConfig

CONFIG = FlappyConfig()


def test_encode_deep_below_fast_near() -> None:
    assert encode(450.0, 6.0, 50.0, 300.0, CONFIG) == "111111"
    assert encode(150.0, -3.0, 200.0, 300.0, CONFIG) == "000000"


def test_boundaries_are_strict() -> None:
    # Lücke 220..380, Mitte 300
    assert encode(220.0, 0.0, 90.0, 300.0, CONFIG) == "000000"
    assert encode(300.0, 4.0, 89.9, 300.0, CONFIG) == "100101"
    assert encode(380.0, 4.1, 200.0, 300.0, CONFIG) == "110110"


def test_every_bit_has_a_label() -> None:
    assert len(BIT_LABELS) == 6


def test_describe_state() -> None:
    assert describe_state("111111") == "unter der Lücke · fällt schnell · Rohr nah"
    assert describe_state("100000") == "obere Lückenhälfte · steigt · Rohr fern"


def test_describe_general_condition() -> None:
    assert describe_condition("#1####") == "unter der Mitte"
    assert describe_condition("##0###") == "nicht unter der Lücke"
    assert describe_condition("1#0#0#") == "in der Lücke · fällt nicht schnell"
    assert describe_condition("###1##") == "fällt"
    assert describe_condition("######") == "immer"


def test_describe_impossible_condition() -> None:
    assert describe_condition("0#1###") is None
    assert describe_condition("###01#") is None


def test_reference_policy_reaches_cap() -> None:
    """Beleg, dass die Kodierung für das Ziel ausreicht (handgeschriebene Regel)."""
    results = []
    for seed in range(1000, 1010):
        env = FlappyEnv(np.random.default_rng(seed))
        while not (env.crashed or env.truncated):
            state = env.observe()
            env.execute(int((state[1] == "1" and state[3] == "1") or state[2] == "1"))
        results.append(env.pipes_passed)
    assert sum(results) / len(results) >= 150
