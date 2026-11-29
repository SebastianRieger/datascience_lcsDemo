import pytest

from lcs_demo.xcs.config import Config


def test_literature_defaults() -> None:
    cfg = Config(N=400)
    assert (cfg.beta, cfg.alpha, cfg.epsilon_0, cfg.nu, cfg.gamma) == (0.2, 0.1, 10.0, 5.0, 0.71)
    assert (cfg.theta_GA, cfg.chi, cfg.mu, cfg.theta_del, cfg.delta) == (25, 0.8, 0.04, 20, 0.1)
    assert (cfg.theta_sub, cfg.p_hash, cfg.p_explr, cfg.theta_mna) == (20, 0.33, 0.5, 2)
    assert (cfg.p_I, cfg.epsilon_I, cfg.F_I) == (1e-5, 1e-5, 1e-5)
    assert cfg.do_GA_subsumption and cfg.do_action_set_subsumption


def test_rejects_too_small_population() -> None:
    with pytest.raises(ValueError):
        Config(N=1)


def test_rejects_invalid_probability() -> None:
    with pytest.raises(ValueError):
        Config(N=400, mu=1.5)
