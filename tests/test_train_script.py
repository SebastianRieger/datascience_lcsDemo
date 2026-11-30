from pathlib import Path

import pytest
from train import VARIANTS, main


def test_variants_match_protocol() -> None:
    summary = {
        name: (
            spec.config.gamma,
            spec.config.p_explr,
            spec.config.p_hash,
            spec.config.do_GA_subsumption and spec.config.do_action_set_subsumption,
            spec.flappy.reward_survive,
            spec.flappy.reward_in_gap,
            spec.alternate_explore,
        )
        for name, spec in VARIANTS.items()
    }
    assert summary == {
        "B0": (0.71, 0.5, 0.33, True, 0.0, 0.0, False),
        "L1": (0.95, 0.5, 0.33, True, 0.0, 0.0, False),
        "L2": (0.71, 0.1, 0.33, True, 0.0, 0.0, False),
        "L3": (0.95, 0.1, 0.33, True, 0.0, 0.0, False),
        "R1": (0.71, 0.5, 0.33, True, 100.0, 0.0, False),
        "N1": (0.71, 0.5, 0.33, True, 0.0, 100.0, False),
        "N2": (0.71, 0.5, 0.33, True, 0.0, 0.0, True),
        "N3": (0.71, 0.5, 0.1, False, 0.0, 0.0, False),
        "M1": (0.71, 0.5, 0.33, True, 0.0, 100.0, False),
        "M2": (0.71, 0.5, 0.1, False, 0.0, 100.0, False),
        "M3": (0.71, 0.5, 0.1, False, 0.0, 100.0, False),
    }
    slow = {name for name, spec in VARIANTS.items() if spec.config.beta == 0.05}
    assert slow == {"M1", "M3"}
    assert all(s.config.beta in (0.2, 0.05) for s in VARIANTS.values())
    for spec in VARIANTS.values():
        assert (spec.config.N, spec.decisions, spec.eval_every) == (400, 200_000, 10_000)
        assert (spec.flappy.reward_pass, spec.flappy.reward_crash) == (1000.0, 0.0)
        assert not (spec.config.do_GA_subsumption ^ spec.config.do_action_set_subsumption)


def test_command_line_accepts_a_seed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    seeds: list[int] = []

    def fake_train(seed: int, spec: object) -> None:
        seeds.append(seed)
        raise SystemExit(0)

    monkeypatch.setattr("train.train", fake_train)
    with pytest.raises(SystemExit):
        main(["--variant", "N1", "--seeds", "42", "--output", str(tmp_path)])
    assert seeds == [42]
    assert (tmp_path / "N1").is_dir()
