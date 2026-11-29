from train import VARIANTS


def test_variants_match_protocol() -> None:
    summary = {
        name: (
            spec.config.N,
            spec.config.gamma,
            spec.config.p_explr,
            spec.flappy.reward_pass,
            spec.flappy.reward_survive,
            spec.flappy.reward_crash,
            spec.decisions,
            spec.eval_every,
        )
        for name, spec in VARIANTS.items()
    }
    assert summary == {
        "B0": (400, 0.71, 0.5, 1000.0, 0.0, 0.0, 200_000, 10_000),
        "L1": (400, 0.95, 0.5, 1000.0, 0.0, 0.0, 200_000, 10_000),
        "L2": (400, 0.71, 0.1, 1000.0, 0.0, 0.0, 200_000, 10_000),
        "L3": (400, 0.95, 0.1, 1000.0, 0.0, 0.0, 200_000, 10_000),
        "R1": (400, 0.71, 0.5, 1000.0, 100.0, 0.0, 200_000, 10_000),
    }
