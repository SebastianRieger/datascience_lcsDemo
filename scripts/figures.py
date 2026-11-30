"""Die fünf Folienabbildungen als SVG und PNG (16:9, 200 dpi).

Aufruf: uv run python scripts/figures.py
Jede Abbildung prüft zuerst, ob ihre Daten die Aussage im Titel stützen.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from figure_data import Series, read_rows, series_at
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.text import Text
from matplotlib.ticker import FuncFormatter
from numpy.typing import NDArray

from lcs_demo import style
from lcs_demo.training import evaluate, load_flappy_config, random_agent_pipes
from lcs_demo.xcs.persistence import load_population

Rows = list[dict[str, str]]
SIZE = (12.8, 7.2)  # 16:9; mit 200 dpi 2560 x 1440 Pixel
COMPARISON_SEEDS = range(3000, 3100)  # neue Rohrfolgen, weder Validierung noch Test
THOUSANDS = FuncFormatter(lambda value, _: f"{value:,.0f}".replace(",", "."))
PERCENT = FuncFormatter(lambda value, _: f"{value * 100:.0f} %")


def require(supported: bool, title: str) -> None:
    if not supported:
        raise ValueError(f"Die Daten stützen den Titel nicht mehr: {title!r}")


def new_figure(columns: int = 1, footnote: str = "") -> tuple[Figure, list[Axes]]:
    style.apply_matplotlib_style()
    fig, axes = plt.subplots(
        1, columns, figsize=SIZE, layout="constrained", sharey=True, squeeze=False
    )
    if footnote:
        engine = fig.get_layout_engine()
        assert engine is not None  # "constrained" wurde oben angefordert
        bottom = 0.045 * len(footnote.splitlines()) + 0.035
        engine.set(rect=(0, bottom, 1, 1 - bottom))  # type: ignore[call-arg]
        fig.text(0.012, 0.025, footnote, color=style.TEXT_MUTED, fontsize=style.MIN_FONT_SIZE)
    return fig, list(axes[0])


def heading(fig: Figure, title: str) -> None:
    fig.suptitle(title, x=0.012, ha="left", fontsize=28, fontweight="semibold")


def check_not_cut_off(fig: Figure) -> None:
    """Titel, Beschriftungen und Anmerkungen müssen vollständig im Bild liegen."""
    fig.canvas.draw()
    title = fig._suptitle  # type: ignore[attr-defined]
    texts: list[Text] = list(fig.texts) + ([title] if title else [])
    for axis in fig.axes:
        legend = axis.get_legend()
        texts += [axis.title, axis.xaxis.label, axis.yaxis.label, *axis.texts]
        texts += legend.get_texts() if legend else []
    for item in texts:
        if not item.get_text():
            continue
        box = item.get_window_extent()
        if box.x0 < 0 or box.y0 < 0 or box.x1 > fig.bbox.width or box.y1 > fig.bbox.height:
            plt.close(fig)
            raise ValueError(f"Text abgeschnitten: {item.get_text()!r}")


def save(fig: Figure, output: Path, name: str) -> None:
    check_not_cut_off(fig)
    output.mkdir(parents=True, exist_ok=True)
    for suffix in ("svg", "png"):
        fig.savefig(output / f"{name}.{suffix}", dpi=200)
    plt.close(fig)


def mean_with_range(axis: Axes, series: Series, color: str, label: str) -> None:
    """Linie: Mittelwert über Seeds. Band: kleinster bis größter Wert."""
    axis.fill_between(series.x, series.low, series.high, color=color, alpha=0.18, linewidth=0,
                      label="Minimum bis Maximum")
    axis.plot(series.x, series.mean, color=color, label=label)


def checkpoints(rows: Rows, x_key: str) -> NDArray[np.float64]:
    """Die Messpunkte selbst."""
    return np.unique([float(row[x_key]) for row in rows])


def log_grid(rows: Rows, x_key: str) -> NDArray[np.float64]:
    """Bei sehr vielen Messpunkten: 200 logarithmisch verteilte Stellen."""
    values = checkpoints(rows, x_key)
    return np.unique(np.geomspace(max(values[0], 1.0), values[-1], 200).round())


def figure_learning_curve(evaluations: Rows, output: Path, cap: int = 200) -> None:
    title = "XCS findet gute Strategien, hält sie aber nicht"
    series = series_at(evaluations, "decisions", "mean_pipes",
                       checkpoints(evaluations, "decisions"))
    found_and_lost = np.sum((series.values.max(axis=1) >= 150) & (series.values[:, -1] < 50))
    require(bool(found_and_lost >= min(4, len(series.values))), title)

    seeds = len(series.values)
    fig, (axis,) = new_figure(
        footnote="Variante M1. Reward: Rohr 1000, dazu 100 je Entscheidung auf Lückenhöhe.\n"
        "Jeder Punkt: Mittel aus 10 Episoden ohne Lernen und ohne Exploration."
    )
    heading(fig, title)
    mean_with_range(axis, series, style.AGENT, f"Mittel über {seeds} Seeds")
    axis.plot(np.tile(series.x, seeds), series.values.ravel(), "o", color=style.AGENT,
              markersize=7, alpha=0.55, markeredgewidth=0, label="einzelner Seed")
    axis.axhline(cap, color=style.BASELINE, linestyle="--", linewidth=2)
    axis.text(series.x[-1], cap + 6, f"Grenze: {cap} Rohre", ha="right", va="bottom",
              color=style.BASELINE)
    axis.set(xlabel="Trainingsentscheidungen", ylabel="Rohre pro Episode", ylim=(-5, cap * 1.34))
    axis.set_yticks(range(0, cap + 1, 50))
    axis.xaxis.set_major_formatter(THOUSANDS)
    axis.legend(loc="upper left", ncols=3)
    save(fig, output, "1_lernkurve")


def figure_population(episodes: Rows, multiplexer: Rows, output: Path) -> None:
    title = "Die Population wächst und wird dann kleiner"
    flappy = series_at(episodes, "decisions", "population_size", log_grid(episodes, "decisions"))
    mux = series_at(multiplexer, "problems", "macro_classifiers",
                    checkpoints(multiplexer, "problems"))
    panels = [
        (flappy, "Flappy", "Trainingsentscheidungen"),
        (mux, "6-Multiplexer", "Explore-Probleme"),
    ]
    for series, _, _ in panels:
        require(bool(series.mean[-1] < 0.8 * series.mean.max()), title)

    fig, axes = new_figure(
        columns=2,
        footnote="Linie: Mittel über Seeds, Band: Minimum bis Maximum. "
        "Links logarithmische x-Achse.",
    )
    heading(fig, title)
    axes[0].set_xscale("log")  # vor dem Zahlenformat, sonst setzt log das Format zurück
    for axis, (series, name, x_label) in zip(axes, panels, strict=True):
        mean_with_range(axis, series, style.AGENT, "Mittel")
        axis.xaxis.set_major_formatter(THOUSANDS)
        axis.set_title(f"{name}, {len(series.values)} Seeds", fontsize=20)
        axis.set_xlabel(x_label)
    # Gemeinsame y-Achse: erst nach beiden Feldern festlegen, sonst wird ein Band gekappt.
    axes[0].set_ylim(0, 1.05 * max(flappy.high.max(), mux.high.max()))
    axes[0].set_ylabel("Makro-Classifier")
    save(fig, output, "2_population")


def figure_comparison(
    trained: list[int], untrained: list[int], output: Path, cap: int = 200
) -> None:
    title = (
        "Der gewählte Stand fliegt fast immer bis zur Grenze,\n"
        "der Zufallsagent scheitert sofort"
    )
    mostly_at_cap = np.mean([pipes >= cap for pipes in trained]) >= 0.95
    require(bool(mostly_at_cap) and float(np.median(untrained)) == 0, title)

    fig, (axis,) = new_figure(
        footnote=f"Je {len(trained)} neue Rohrfolgen, ein Punkt je Episode. Trainierter Agent:\n"
        "gewählter Zwischenstand (bester von 20 Bewertungen), nicht das Trainingsende."
    )
    heading(fig, title)
    jitter = np.random.default_rng(0)  # nur die senkrechte Streuung der Punkte
    groups = (
        (1.0, trained, style.AGENT, "o",
         f"{sum(p >= cap for p in trained)} von {len(trained)} erreichen {cap} Rohre"),
        (0.0, untrained, style.BASELINE, "s",
         f"{sum(p == 0 for p in untrained)} von {len(untrained)} schaffen kein Rohr"),
    )
    for y, pipes, color, marker, note in groups:
        offsets = y + jitter.uniform(-0.18, 0.18, len(pipes))
        axis.plot(pipes, offsets, marker, color=color, markersize=9, alpha=0.5,
                  markeredgewidth=0, clip_on=False)
        axis.text(cap / 2, y, note, ha="center", va="center", color=style.TEXT, fontsize=22)
    axis.set(xlabel="Rohre pro Episode", xlim=(-6, cap + 6), ylim=(-0.5, 1.5))
    axis.set_yticks([0.0, 1.0], ["Zufallsagent", "Trainierter\nAgent"])
    axis.tick_params(axis="y", labelsize=20, labelcolor=style.TEXT, length=0)
    axis.grid(axis="x")
    axis.grid(False, axis="y")
    save(fig, output, "3_vergleich")


def figure_generalisation(episodes: Rows, output: Path) -> None:
    title = "Die Regeln werden allgemeiner"
    series = series_at(episodes, "decisions", "hash_share", log_grid(episodes, "decisions"))
    require(bool(series.mean[-1] - series.mean[0] >= 0.2), title)

    fig, (axis,) = new_figure(
        footnote=f"Flappy, Variante M1, {len(series.values)} Seeds. Logarithmische x-Achse. "
        "# bedeutet: Diese Stelle ist der Regel egal."
    )
    heading(fig, title)
    mean_with_range(axis, series, style.AGENT, "Mittel")
    axis.set_xscale("log")
    axis.xaxis.set_major_formatter(THOUSANDS)
    axis.yaxis.set_major_formatter(PERCENT)
    axis.set(xlabel="Trainingsentscheidungen", ylabel="Anteil # in den Bedingungen", ylim=(0, 1))
    axis.legend(loc="upper left", ncols=2)
    save(fig, output, "4_generalisierung")


def figure_multiplexer(rows: Rows, output: Path) -> None:
    title = "XCS löst den 6-Multiplexer vollständig"
    series = series_at(rows, "problems", "accuracy", checkpoints(rows, "problems"))
    require(bool(np.all(series.values[:, -1] == 1.0)), title)

    fig, (axis,) = new_figure(
        footnote=f"{len(series.values)} Seeds, N = 400. Genauigkeit über alle 64 Eingaben, "
        "ohne Lernen gemessen."
    )
    heading(fig, title)
    mean_with_range(axis, series, style.AGENT, f"Mittel über {len(series.values)} Seeds")
    axis.axhline(0.95, color=style.BASELINE, linestyle="--", linewidth=2)
    axis.text(series.x[-1], 0.94, "Abnahme: 95 %", ha="right", va="top", color=style.BASELINE)
    axis.xaxis.set_major_formatter(THOUSANDS)
    axis.yaxis.set_major_formatter(PERCENT)
    axis.set(xlabel="Explore-Probleme", ylabel="Richtige Antworten", ylim=(0.5, 1.03))
    axis.legend(loc="lower right", ncols=2)
    save(fig, output, "5_multiplexer")


def main() -> None:
    output = Path("docs/abbildungen")
    train = "scripts/train.py --variant M1 --output results/multi"
    episodes = read_rows(Path("results/multi/M1/episodes.csv"), train)
    evaluations = read_rows(Path("results/multi/M1/evaluations.csv"), train)
    multiplexer = read_rows(Path("results/multiplexer.csv"), "scripts/multiplexer.py")

    pretrained = Path("assets/pretrained.json")
    learner, _ = load_population(pretrained)
    flappy = load_flappy_config(pretrained)

    figure_learning_curve(evaluations, output)
    figure_population(episodes, multiplexer, output)
    figure_comparison(
        evaluate(learner.population, flappy, COMPARISON_SEEDS),
        random_agent_pipes(flappy, COMPARISON_SEEDS),
        output,
    )
    figure_generalisation(episodes, output)
    figure_multiplexer(multiplexer, output)
    print(f"Fünf Abbildungen als SVG und PNG in {output}")


if __name__ == "__main__":
    main()
