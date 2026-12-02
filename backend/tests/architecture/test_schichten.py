"""Architektur-Konformitätstest (Lab 7.5, NFR-05) mit import-linter.

Die Regeln stehen in backend/pyproject.toml im Abschnitt [tool.importlinter].
"""

from pathlib import Path

from importlinter.cli import lint_imports

CONFIG = Path(__file__).resolve().parents[2] / "pyproject.toml"


def test_schichtenregeln_werden_eingehalten():
    exit_code = lint_imports(config_filename=str(CONFIG), no_cache=True)

    assert exit_code == 0, "Schichtenregel verletzt, siehe Ausgabe von import-linter"
