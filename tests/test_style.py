import matplotlib

from lcs_demo import style


def relative_luminance(color: str) -> float:
    channels = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(first: str, second: str) -> float:
    high, low = sorted([relative_luminance(first), relative_luminance(second)], reverse=True)
    return (high + 0.05) / (low + 0.05)


def test_font_files_exist() -> None:
    assert style.FONT_SANS.is_file() and style.FONT_MONO.is_file()


def test_contrast_on_background() -> None:
    assert contrast(style.TEXT, style.BACKGROUND) >= 7
    for color in (style.TEXT_MUTED, style.AGENT, style.BASELINE):
        assert contrast(color, style.BACKGROUND) >= 4.5, color


def test_apply_sets_bundled_font_and_minimum_size() -> None:
    style.apply_matplotlib_style()
    assert matplotlib.rcParams["font.family"] == ["Inter"]
    assert style.MIN_FONT_SIZE == 18
    for key in ("font.size", "xtick.labelsize", "ytick.labelsize", "legend.fontsize"):
        assert matplotlib.rcParams[key] >= style.MIN_FONT_SIZE, key
