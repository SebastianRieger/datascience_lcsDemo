from pathlib import Path

import pytest
from train import VARIANTS, export, main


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
        "S1": (0.71, 0.5, 0.33, True, 0.0, 100.0, False),
        "S2": (0.71, 0.1, 0.33, True, 0.0, 100.0, False),
        "S3": (0.71, 0.5, 0.33, True, 0.0, 100.0, False),
        "S4": (0.71, 0.1, 0.33, True, 0.0, 100.0, False),
        "E1": (0.71, 0.05, 0.33, True, 0.0, 100.0, False),
        "E2": (0.71, 0.02, 0.33, True, 0.0, 100.0, False),
        "V0": (0.71, 0.1, 0.0, False, 0.0, 100.0, False),
        "H1": (0.71, 0.1, 0.1, False, 0.0, 100.0, False),
    }
    slow = {name for name, spec in VARIANTS.items() if spec.config.beta == 0.05}
    assert slow == {"M1", "M3", "S1", "S2", "S3", "S4", "E1", "E2", "V0", "H1"}
    tolerant = {n for n, s in VARIANTS.items() if s.config.epsilon_0 != 10.0}
    assert tolerant == {"S1"} and VARIANTS["S1"].config.epsilon_0 == 50.0
    frozen = {n: s.freeze_after for n, s in VARIANTS.items() if s.freeze_after is not None}
    assert frozen == {"S3": 100_000, "S4": 100_000}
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


def test_export_copies_best_population_and_curve(tmp_path: Path) -> None:
    run = tmp_path / "results" / "M1"
    run.mkdir(parents=True)
    header = "seed,decisions,episode,mean_pipes,macro_classifiers,micro_classifiers\n"
    rows = "1,10,1,5.0,3,9\n2,10,1,7.0,8,9\n2,20,2,7.0,4,9\n"
    (run / "evaluations.csv").write_text(header + rows, encoding="utf-8")
    for seed in (1, 2):
        (run / f"seed{seed}_best.json").write_text(f"population {seed}", encoding="utf-8")
    export(run, tmp_path / "assets")
    # Seed 2 hat den höchsten Mittelwert.
    assert (tmp_path / "assets" / "pretrained.json").read_text(encoding="utf-8") == "population 2"
    assert (tmp_path / "assets" / "training_curve.csv").read_text(encoding="utf-8") == (
        header + "2,10,1,7.0,8,9\n2,20,2,7.0,4,9\n"
    )
