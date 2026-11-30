import json
from dataclasses import asdict
from pathlib import Path

import pytest
from helpers import make_classifier

from lcs_demo.xcs.agent import Learner
from lcs_demo.xcs.config import Config
from lcs_demo.xcs.persistence import load_environment, load_population, save_population


def test_roundtrip(tmp_path: Path) -> None:
    classifier = make_classifier(
        "1#0", 1, prediction=12.5, error=0.5, fitness=0.7, experience=3,
        time_stamp=4, action_set_size=2.5, numerosity=6,
    )
    path = tmp_path / "population.json"
    save_population(path, Learner([classifier], time=99), Config(N=50, mu=0.1))
    learner, config = load_population(path)
    assert config == Config(N=50, mu=0.1)
    assert learner.time == 99 and learner.previous is None
    assert [asdict(cl) for cl in learner.population] == [asdict(classifier)]


def _saved(tmp_path: Path) -> tuple[Path, dict]:  # type: ignore[type-arg]
    path = tmp_path / "population.json"
    save_population(path, Learner([make_classifier("1#0")]), Config(N=50))
    return path, json.loads(path.read_text(encoding="utf-8"))


def test_unknown_version_raises(tmp_path: Path) -> None:
    path, data = _saved(tmp_path)
    data["format_version"] = 2
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError):
        load_population(path)


def test_invalid_condition_raises(tmp_path: Path) -> None:
    path, data = _saved(tmp_path)
    data["classifiers"][0]["condition"] = "1x0"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError):
        load_population(path)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("numerosity", 0),
        ("action", 7),
        ("action", -1),
        ("action_set_size", 0.0),
        ("fitness", 0.0),
        ("experience", -1),
        ("prediction", float("nan")),
        ("error", "viel"),
    ],
)
def test_invalid_values_raise(tmp_path: Path, field: str, value: object) -> None:
    path, data = _saved(tmp_path)
    data["classifiers"][0][field] = value
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError):
        load_population(path)


def test_missing_or_unknown_keys_raise_value_error(tmp_path: Path) -> None:
    path, data = _saved(tmp_path)
    del data["classifiers"][0]["fitness"]
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError):
        load_population(path)
    del data["classifiers"]
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError):
        load_population(path)


def test_conditions_of_different_length_raise(tmp_path: Path) -> None:
    path = tmp_path / "population.json"
    rules = [make_classifier("1#0"), make_classifier("1#")]
    save_population(path, Learner(rules), Config(N=50))
    with pytest.raises(ValueError):
        load_population(path)


def test_environment_is_stored(tmp_path: Path) -> None:
    path = tmp_path / "population.json"
    save_population(path, Learner([make_classifier()]), Config(N=50), {"reward_in_gap": 100.0})
    assert load_environment(path) == {"reward_in_gap": 100.0}
    save_population(path, Learner([make_classifier()]), Config(N=50))
    assert load_environment(path) == {}
