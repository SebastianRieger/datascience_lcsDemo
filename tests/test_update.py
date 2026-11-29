import pytest
from helpers import make_classifier, rng

from lcs_demo.xcs.config import Config
from lcs_demo.xcs.update import update_fitness, update_set

NO_SUBSUMPTION = Config(N=400, do_action_set_subsumption=False)


def test_first_update_uses_average() -> None:
    cl = make_classifier(experience=0)
    update_set([cl], 1000.0, [cl], NO_SUBSUMPTION, rng())
    assert (cl.experience, cl.prediction, cl.error) == (1, 1000.0, 0.0)


def test_experienced_update_uses_beta() -> None:
    # p: 500 + 0.2*(1000-500) = 600; ε mit neuem p: 100 + 0.2*(400-100) = 160
    cl = make_classifier(experience=9, prediction=500, error=100)
    update_set([cl], 1000.0, [cl], NO_SUBSUMPTION, rng())
    assert cl.prediction == pytest.approx(600.0)
    assert cl.error == pytest.approx(160.0)


def test_action_set_size_estimate() -> None:
    action_set = [
        make_classifier(experience=9, numerosity=2),
        make_classifier(experience=9, numerosity=3),
    ]
    update_set(action_set, 0.0, list(action_set), NO_SUBSUMPTION, rng())
    assert [cl.action_set_size for cl in action_set] == [pytest.approx(1.8)] * 2


def test_fitness() -> None:
    # κ_a = 1, κ_b = 0.1 * (20/10)^-5 = 0.003125
    a = make_classifier(error=0.0, fitness=0.5, numerosity=1)
    b = make_classifier(error=20.0, fitness=0.5, numerosity=2)
    update_fitness([a, b], Config(N=400))
    assert a.fitness == pytest.approx(0.598757764)
    assert b.fitness == pytest.approx(0.401242236)
