from pathlib import Path

import numpy as np
import pytest
from figure_data import read_rows, series_at


def test_missing_file_names_command(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="scripts/train.py --variant M1"):
        read_rows(tmp_path / "fehlt.csv", "scripts/train.py --variant M1")


def test_read_rows(tmp_path: Path) -> None:
    path = tmp_path / "a.csv"
    path.write_text("seed,x\n0,5\n", encoding="utf-8")
    assert read_rows(path, "befehl") == [{"seed": "0", "x": "5"}]


def test_series_uses_last_value_before_each_grid_point() -> None:
    rows = [
        {"seed": "0", "x": "10", "y": "1"},
        {"seed": "0", "x": "20", "y": "2"},
        {"seed": "1", "x": "15", "y": "5"},
        {"seed": "1", "x": "30", "y": "9"},
    ]
    series = series_at(rows, "x", "y", np.array([10, 20, 30]))
    # Vor dem ersten Wert eines Seeds gilt dessen erster Wert.
    np.testing.assert_array_equal(series.values, [[1, 2, 2], [5, 5, 9]])
    np.testing.assert_array_equal(series.x, [10, 20, 30])


def test_mean_low_high() -> None:
    rows = [{"seed": "0", "x": "1", "y": "2"}, {"seed": "1", "x": "1", "y": "6"}]
    series = series_at(rows, "x", "y", np.array([1]))
    assert (series.mean[0], series.low[0], series.high[0]) == (4.0, 2.0, 6.0)
