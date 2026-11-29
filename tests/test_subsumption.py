from helpers import make_classifier, rng

from lcs_demo.xcs.config import Config
from lcs_demo.xcs.subsumption import do_action_set_subsumption, does_subsume


def test_does_subsume() -> None:
    cfg = Config(N=400)
    narrow = make_classifier("10#")
    good = make_classifier("1##", experience=21, error=1.0)
    assert does_subsume(good, narrow, cfg)
    assert not does_subsume(make_classifier("1##", experience=20, error=1.0), narrow, cfg)
    assert not does_subsume(make_classifier("1##", experience=21, error=10.0), narrow, cfg)
    assert not does_subsume(make_classifier("1##", 1, experience=21), narrow, cfg)


def test_action_set_subsumption_moves_numerosity() -> None:
    good = make_classifier("1##", experience=21, error=1.0)
    narrow = make_classifier("10#", numerosity=2)
    action_set = [narrow, good]
    population = [narrow, good]
    do_action_set_subsumption(action_set, population, Config(N=400), rng())
    assert action_set == [good] and population == [good]
    assert good.numerosity == 3


def test_action_set_subsumption_without_subsumer_changes_nothing() -> None:
    action_set = [make_classifier("1##"), make_classifier("10#")]
    population = list(action_set)
    do_action_set_subsumption(action_set, population, Config(N=400), rng())
    assert len(population) == 2
