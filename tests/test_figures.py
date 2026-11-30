from collections.abc import Callable
from pathlib import Path

import pytest
from figures import (
    figure_comparison,
    figure_generalisation,
    figure_learning_curve,
    figure_multiplexer,
    figure_population,
    new_figure,
    save,
)
from PIL import Image

Rows = list[dict[str, str]]


def rows(columns: tuple[str, ...], values: list[tuple[float, ...]]) -> Rows:
    return [dict(zip(columns, map(str, row), strict=True)) for row in values]


def evaluations(finds_and_forgets: bool) -> Rows:
    middle, end = (200, 0) if finds_and_forgets else (200, 200)
    return rows(
        ("seed", "decisions", "mean_pipes"),
        [(s, d, v) for s in range(5) for d, v in ((10_000, 0), (20_000, middle), (30_000, end))],
    )


def episodes(shrinks: bool = True, generalises: bool = True) -> Rows:
    sizes = (20, 150, 80) if shrinks else (20, 100, 150)
    shares = (0.3, 0.6, 0.65) if generalises else (0.3, 0.32, 0.31)
    return rows(
        ("seed", "decisions", "population_size", "hash_share"),
        [
            (s, d, size, share)
            for s in range(2)
            for d, size, share in zip((100, 2000, 200_000), sizes, shares, strict=True)
        ],
    )


def multiplexer(solved: bool = True) -> Rows:
    final = 1.0 if solved else 0.9
    return rows(
        ("seed", "problems", "accuracy", "macro_classifiers"),
        [(s, p, a, m) for s in range(2) for p, a, m in ((200, 0.8, 86), (2000, 0.99, 130),
                                                          (10_000, final, 34))],
    )


SUPPORTED: dict[str, Callable[[Path], None]] = {
    "1_lernkurve": lambda out: figure_learning_curve(evaluations(True), out),
    "2_population": lambda out: figure_population(episodes(), multiplexer(), out),
    "3_vergleich": lambda out: figure_comparison([200] * 10, [0] * 10, out),
    "4_generalisierung": lambda out: figure_generalisation(episodes(), out),
    "5_multiplexer": lambda out: figure_multiplexer(multiplexer(), out),
}


@pytest.mark.parametrize("name", SUPPORTED)
def test_writes_svg_and_png(name: str, tmp_path: Path) -> None:
    SUPPORTED[name](tmp_path)
    assert (tmp_path / f"{name}.svg").stat().st_size > 1000
    with Image.open(tmp_path / f"{name}.png") as image:
        assert image.size == (2560, 1440)


@pytest.mark.parametrize(
    "draw",
    [
        lambda out: figure_learning_curve(evaluations(False), out),
        lambda out: figure_population(episodes(shrinks=False), multiplexer(), out),
        lambda out: figure_comparison([10] * 10, [0] * 10, out),
        lambda out: figure_generalisation(episodes(generalises=False), out),
        lambda out: figure_multiplexer(multiplexer(solved=False), out),
    ],
)
def test_refuses_unsupported_title(draw: Callable[[Path], None], tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="Titel"):
        draw(tmp_path)
    assert not list(tmp_path.iterdir())


def test_cut_off_text_is_an_error(tmp_path: Path) -> None:
    figure, _ = new_figure(footnote="sehr lange Fußzeile " * 12)
    with pytest.raises(ValueError, match="abgeschnitten"):
        save(figure, tmp_path, "zu_lang")
    assert not list(tmp_path.iterdir())
