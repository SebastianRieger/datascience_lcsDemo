"""Wo Daten liegen: im Projektordner oder, bei der .exe, im entpackten Paket."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def is_exe() -> bool:
    """True in der mit PyInstaller gebauten .exe."""
    return bool(getattr(sys, "frozen", False))


def assets_dir() -> Path:
    if is_exe():
        return Path(sys._MEIPASS) / "assets"  # type: ignore[attr-defined]
    return PROJECT_ROOT / "assets"


def save_dir() -> Path:
    """Gespeicherte Populationen: neben der .exe bzw. im Projektordner."""
    base = Path(sys.executable).parent if is_exe() else PROJECT_ROOT
    return base / "saves"
