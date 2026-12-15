"""Lokaler Verify-Befehl (Lab 8+9, Task 1): prüft, ob WG Cook gesund ist.




Schritte (Abbruch beim ersten Fehler, Rückgabecode ungleich 0):
  1. Backend-Tests: pytest (Unit, Integration, Smoke, Architektur, Contract) und behave
  2. Linter: Pylint mit Mindestnote 9
  3. Frontend: Abhängigkeiten installieren (nur wenn node_modules fehlt)
  4. Frontend: Produktions-Build

Kein externer Dienst und keine echte Datenbank nötig: Der Kalender-Dienst ist gemockt,
die Tests nutzen SQLite im Arbeitsspeicher (APP_ENV=test, gesetzt in tests/conftest.py).

KI-Nutzung: erstellt mit Claude Opus 5.5 (Anthropic).
"""

import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

PROJEKT = Path(__file__).resolve().parent
BACKEND = PROJEKT / "backend"
FRONTEND = PROJEKT / "frontend"


def npm_finden() -> str:
    # Unter Windows heißt npm eigentlich npm.cmd, shutil.which findet beide Varianten
    pfad = shutil.which("npm")
    for name in ("npm", "npm.cmd"):
        pfad = shutil.which(name)
        if pfad is not None:
            return pfad
    programme = os.environ.get("ProgramFiles", r"C:\Program Files")
    kandidat = Path(programme) / "nodejs" / "npm.cmd"
    if kandidat.is_file():
        return str(kandidat)
    print("FEHLER: npm wurde nicht gefunden. Bitte Node.js 22 installieren.")
    print("PATH =", os.environ.get("PATH"))
    sys.exit(1)


def schritte_festlegen() -> list[tuple[str, list[str], Path]]:
    # dieselbe Python-Umgebung, mit der verify.py gestartet wurde
    python = sys.executable
    npm = npm_finden()

    schritte = [
        ("Backend-Tests (pytest und behave)", [python, "run_tests.py"], BACKEND),
        (
            "Linter (Pylint, Mindestnote 9)",
            [python, "-m", "pylint", "app", "tests", "run_tests.py", "--fail-under=9"],
            BACKEND,
        ),
    ]
    if not (FRONTEND / "node_modules").is_dir():
        schritte.append(
            ("Frontend-Abhängigkeiten installieren (npm ci)", [npm, "ci"], FRONTEND)
        )
    schritte.append(("Frontend-Build (npm run build)", [npm, "run", "build"], FRONTEND))
    return schritte


def main() -> int:
    schritte = schritte_festlegen()
    umgebung = os.environ.copy()
    umgebung["PATH"] = str(Path(npm_finden()).parent) + os.pathsep + umgebung.get("PATH", "")
    dauer_gesamt = time.monotonic()
    ergebnisse = []

    for nummer, (name, befehl, ordner) in enumerate(schritte, start=1):
        print(f"\n=== [{nummer}/{len(schritte)}] {name} ===", flush=True)
        start = time.monotonic()
        # check=False: der Rückgabecode wird direkt darunter selbst geprüft
        ergebnis = subprocess.run(befehl, cwd=ordner, check=False, env=umgebung)
        dauer = time.monotonic() - start
        ergebnisse.append((name, dauer))

        if ergebnis.returncode != 0:
            print(
                f"\nVERIFY FEHLGESCHLAGEN bei Schritt {nummer}: {name} ({dauer:.1f} s)"
            )
            print(
                "Tipp: Sind die Abhängigkeiten installiert? "
                "pip install -r backend/requirements-dev.txt"
            )
            return ergebnis.returncode

    print("\n=== Zusammenfassung ===")
    for name, dauer in ergebnisse:
        print(f"OK   {name} ({dauer:.1f} s)")
    print(f"\nVERIFY ERFOLGREICH in {time.monotonic() - dauer_gesamt:.1f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())