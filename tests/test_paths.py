import sys
from pathlib import Path

import pytest

from lcs_demo.paths import assets_dir, save_dir

ROOT = Path(__file__).resolve().parents[1]


def test_paths_in_the_project() -> None:
    assert assets_dir() == ROOT / "assets"
    assert save_dir() == ROOT / "saves"


def test_paths_in_the_exe(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    # Die .exe entpackt ihre Daten in einen temporären Ordner; Gespeichertes darf dort nicht landen.
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "_MEIPASS", str(tmp_path / "entpackt"), raising=False)
    monkeypatch.setattr(sys, "executable", str(tmp_path / "ordner" / "lcs-demo.exe"))
    assert assets_dir() == tmp_path / "entpackt" / "assets"
    assert save_dir() == tmp_path / "ordner" / "saves"
