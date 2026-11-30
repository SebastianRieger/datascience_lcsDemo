"""CSV-Dateien lesen und zu Reihen über mehrere Seeds zusammenfassen."""

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray


def read_rows(path: Path, command: str) -> list[dict[str, str]]:
    """command ist der Aufruf, der die Datei erzeugt; er steht in der Fehlermeldung."""
    if not path.is_file():
        raise FileNotFoundError(f"{path} fehlt. Erzeugen mit: uv run python {command}")
    with path.open(encoding="utf-8") as file:
        return list(csv.DictReader(file))


@dataclass(frozen=True)
class Series:
    x: NDArray[np.float64]
    values: NDArray[np.float64]  # Form (Seeds, Punkte)

    @property
    def mean(self) -> NDArray[np.float64]:
        result: NDArray[np.float64] = self.values.mean(axis=0)
        return result

    @property
    def low(self) -> NDArray[np.float64]:
        result: NDArray[np.float64] = self.values.min(axis=0)
        return result

    @property
    def high(self) -> NDArray[np.float64]:
        result: NDArray[np.float64] = self.values.max(axis=0)
        return result


def series_at(
    rows: list[dict[str, str]], x_key: str, y_key: str, grid: NDArray[np.float64]
) -> Series:
    """Bringt alle Seeds auf dieselben x-Werte.

    Je Seed zählt der letzte Wert mit x <= Gitterpunkt; davor dessen erster Wert.
    """
    per_seed = []
    for seed in sorted({int(row["seed"]) for row in rows}):
        own = [row for row in rows if int(row["seed"]) == seed]
        x = np.array([float(row[x_key]) for row in own])
        y = np.array([float(row[y_key]) for row in own])
        index = np.clip(np.searchsorted(x, grid, side="right") - 1, 0, None)
        per_seed.append(y[index])
    return Series(np.asarray(grid, dtype=float), np.array(per_seed))
