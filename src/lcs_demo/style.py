"""Gemeinsame Farben, Schriften und Größen für pygame und matplotlib.

Farbpaar mit dem Validator des dataviz-Verfahrens auf weißem Grund geprüft (auch für
Rot-Grün-Schwäche). Die Farben der Demo-Markierungen kommen in Phase 4 dazu.
"""

from pathlib import Path

BACKGROUND = "#ffffff"
TEXT = "#191919"
TEXT_MUTED = "#555555"
GRID = "#e4e4e4"
AGENT = "#1b64be"  # der lernende bzw. gelernte Agent
BASELINE = "#c4500f"  # Vergleich ohne Lernen und Zielmarken; in der Demo: durch Reward geändert
CHOSEN_TINT = "#dce8f7"  # Hintergrund des Action Sets (Blau = vom Agenten gewählt)
PIPE = "#cfcfcf"

FONT_DIR = Path(__file__).resolve().parents[2] / "assets" / "fonts"
FONT_SANS = FONT_DIR / "Inter-Regular.ttf"
FONT_SANS_BOLD = FONT_DIR / "Inter-SemiBold.ttf"
FONT_MONO = FONT_DIR / "JetBrainsMono-Regular.ttf"
MIN_FONT_SIZE = 18


def apply_matplotlib_style() -> None:
    """matplotlib nur hier importieren, damit die pygame-Oberfläche es nicht braucht."""
    import matplotlib
    from matplotlib import font_manager

    for font in (FONT_SANS, FONT_SANS_BOLD, FONT_MONO):
        font_manager.fontManager.addfont(str(font))
    matplotlib.rcParams.update(
        {
            "font.family": ["Inter"],
            "font.size": MIN_FONT_SIZE,
            "axes.titlesize": 28,
            "axes.titleweight": "semibold",
            "axes.titlelocation": "left",
            "axes.titlepad": 18,
            "axes.labelsize": 20,
            "xtick.labelsize": MIN_FONT_SIZE,
            "ytick.labelsize": MIN_FONT_SIZE,
            "legend.fontsize": MIN_FONT_SIZE,
            "text.color": TEXT,
            "axes.labelcolor": TEXT,
            "axes.edgecolor": TEXT_MUTED,
            "xtick.color": TEXT_MUTED,
            "ytick.color": TEXT_MUTED,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "axes.grid.axis": "y",
            "grid.color": GRID,
            "grid.linewidth": 1.0,
            "axes.axisbelow": True,
            "lines.linewidth": 3.0,
            "legend.frameon": False,
            "figure.facecolor": BACKGROUND,
            "axes.facecolor": BACKGROUND,
            "savefig.facecolor": BACKGROUND,
            "svg.fonttype": "path",  # Schrift bleibt auch ohne Installation erhalten
        }
    )
