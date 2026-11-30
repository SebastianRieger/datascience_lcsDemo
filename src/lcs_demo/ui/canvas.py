"""Leinwand mit logischem Maß 1280×720: Schriften werden je Größe neu gerendert."""

import pygame

from lcs_demo import style

WIDTH, HEIGHT = 1280, 720
FONT_FILES = {"sans": style.FONT_SANS, "bold": style.FONT_SANS_BOLD, "mono": style.FONT_MONO}


class Canvas:
    """Alle Maße der Aufrufe sind logisch; skaliert und zentriert wird hier.

    Für die Tests merkt sich die Leinwand je Bild alle Texte mit ihrer Fläche, die kleinste
    benutzte Schriftgröße und Texte, die über ihre Spalte hinausragen.
    """

    _fonts: dict[tuple[str, int], pygame.font.Font] = {}
    _rendered: dict[tuple[str, str, int, str], pygame.Surface] = {}

    def __init__(self, surface: pygame.Surface) -> None:
        self.surface = surface
        self.size = surface.get_size()
        width, height = self.size
        self.scale = min(width / WIDTH, height / HEIGHT)
        # Anderes Seitenverhältnis: Ränder statt Verzerrung.
        self.offset = (
            round((width - WIDTH * self.scale) / 2),
            round((height - HEIGHT * self.scale) / 2),
        )
        self.begin()

    def matches(self, surface: pygame.Surface) -> bool:
        """False nach Größenänderung oder Vollbild; dann braucht es eine neue Leinwand."""
        return surface is self.surface and surface.get_size() == self.size

    def begin(self) -> None:
        self.surface.fill(style.BACKGROUND)
        self.texts: list[tuple[str, pygame.Rect]] = []
        self.overflow: list[str] = []
        self.smallest_size = 10_000

    def point(self, x: float, y: float) -> tuple[int, int]:
        return round(self.offset[0] + x * self.scale), round(self.offset[1] + y * self.scale)

    def _box(self, x: float, y: float, width: float, height: float) -> pygame.Rect:
        left, top = self.point(x, y)
        right, bottom = self.point(x + width, y + height)
        return pygame.Rect(left, top, right - left, bottom - top)

    def rect(
        self, x: float, y: float, width: float, height: float, color: str, line: float = 0
    ) -> None:
        border = max(1, round(line * self.scale)) if line else 0
        pygame.draw.rect(self.surface, color, self._box(x, y, width, height), border)

    def line(
        self, start: tuple[float, float], end: tuple[float, float], color: str, width: float = 1
    ) -> None:
        pygame.draw.line(
            self.surface,
            color,
            self.point(*start),
            self.point(*end),
            max(1, round(width * self.scale)),
        )

    def lines(self, points: list[tuple[float, float]], color: str, width: float) -> None:
        for start, end in zip(points, points[1:], strict=False):
            self.line(start, end, color, width)

    def circle(
        self, x: float, y: float, radius: float, color: str, line: float = 0
    ) -> None:
        border = max(1, round(line * self.scale)) if line else 0
        pygame.draw.circle(
            self.surface, color, self.point(x, y), round(radius * self.scale), border
        )

    def _font(self, kind: str, pixels: int) -> pygame.font.Font:
        key = (kind, pixels)
        if key not in self._fonts:
            self._fonts[key] = pygame.font.Font(FONT_FILES[kind], pixels)
        return self._fonts[key]

    def width_of(self, text: str, font: str = "sans", size: int = 18) -> float:
        return self._font(font, round(size * self.scale)).size(text)[0] / self.scale

    def text(
        self,
        x: float,
        y: float,
        text: str,
        font: str = "sans",
        size: int = 18,
        color: str = style.TEXT,
        anchor: str = "topleft",
        max_width: float | None = None,
    ) -> float:
        """Zeichnet Text und gibt seine logische Breite zurück."""
        if not text:
            return 0.0
        pixels = round(size * self.scale)
        key = (text, font, pixels, color)
        if key not in self._rendered:
            if len(self._rendered) > 4000:  # Zahlen ändern sich laufend
                self._rendered.clear()
            self._rendered[key] = self._font(font, pixels).render(text, True, color)
        image = self._rendered[key]
        rect = image.get_rect(**{anchor: self.point(x, y)})
        self.surface.blit(image, rect)
        self.texts.append((text, rect))
        self.smallest_size = min(self.smallest_size, size)
        width = rect.width / self.scale
        if max_width is not None and width > max_width + 1:
            self.overflow.append(f"{text!r}: {width:.0f} > {max_width:.0f}")
        return width
