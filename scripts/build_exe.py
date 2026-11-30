"""Baut die eigenständige dist/lcs-demo.exe für den Präsentationsrechner.

Aufruf: uv run python scripts/build_exe.py
"""

import os
from pathlib import Path

import PyInstaller.__main__

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    PyInstaller.__main__.run(
        [
            str(ROOT / "scripts" / "exe_entry.py"),
            "--name=lcs-demo",
            "--onefile",  # eine einzige Datei
            "--windowed",  # kein Konsolenfenster hinter der Demo
            f"--paths={ROOT / 'src'}",
            f"--add-data={ROOT / 'assets'}{os.pathsep}assets",  # Population, Kurve, Schriften
            "--exclude-module=matplotlib",  # nur für die Folienabbildungen nötig
            "--exclude-module=pytest",
            f"--distpath={ROOT / 'dist'}",
            f"--workpath={ROOT / 'build'}",
            f"--specpath={ROOT / 'build'}",
            "--noconfirm",
            "--clean",
        ]
    )


if __name__ == "__main__":
    main()
