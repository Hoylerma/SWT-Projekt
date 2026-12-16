# Lokale Verifikation

## Verify-Befehl

Im Projekt-Hauptordner (dort, wo `README.md` liegt):

```bash
python verify.py
```

Der Befehl führt alle Prüfungen nacheinander aus. Schlägt ein Schritt fehl, bricht er sofort ab und endet mit einem Rückgabecode ungleich 0. Sind alle Schritte erfolgreich, endet er mit 0.

## Voraussetzungen (einmalig nach dem Klonen)

- Python 3.12 oder neuer
- Node.js 22 oder neuer mit npm

```bash
python -m venv .venv
# Windows:   .venv\Scripts\activate
# Linux/Mac: source .venv/bin/activate
pip install -r backend/requirements-dev.txt
```

`verify.py` nutzt immer die Python-Umgebung, mit der es gestartet wird. Deshalb vorher die virtuelle Umgebung aktivieren.

## Schritte

| # | Schritt | Befehl | Ordner | Was geprüft wird | Dauer (ca.) |
|---|---|---|---|---|---|
| 1 | Backend-Tests | `python run_tests.py` (erst pytest, dann behave) | `backend` | alle pytest-Tests (Unit, Integration, Smoke, Contract und der Architektur-Konformitätstest mit import-linter, NFR-05) sowie alle BDD-Szenarien | 2–3 s |
| 2 | Linter | `python -m pylint app tests run_tests.py --fail-under=9` | `backend` | statische Analyse mit Pylint, Mindestnote 9 (siehe `docs/spec/static-analysis.md`) | 20–25 s |
| 3 | Frontend-Abhängigkeiten | `npm ci` | `frontend` | nur, wenn `node_modules` fehlt (z. B. frischer Klon) | wenige Sekunden, abhängig von der Internetverbindung |
| 4 | Frontend-Build | `npm run build` | `frontend` | Produktions-Build mit Vite | unter 1 s |

## Erwartetes Ergebnis

Am Ende steht eine Zusammenfassung, zum Beispiel:

```text
=== Zusammenfassung ===
OK   Backend-Tests (pytest und behave) (2.7 s)
OK   Linter (Pylint, Mindestnote 9) (22.3 s)
OK   Frontend-Build (npm run build) (0.5 s)

VERIFY ERFOLGREICH in 25.5 s
```

Im Detail:

- pytest: alle Tests `passed`, keine `failed` (Stand Dezember 2026: 97 Tests)
- behave: `3 features passed, 6 scenarios passed, 0 failed, 0 skipped`
- Pylint: Note mindestens 9,00/10
- Vite: `built in ...`

Bei einem Fehler erscheint stattdessen `VERIFY FEHLGESCHLAGEN bei Schritt N: <Name>`, und die Ausgabe des betroffenen Werkzeugs steht direkt darüber.

## Laufzeit

Insgesamt etwa **25–30 Sekunden**. Den größten Teil braucht Pylint. Beim ersten Lauf nach dem Klonen kommt `npm ci` hinzu.

## Umgebungsvariablen und lokale Dienste

**Keine.**

- Datenbank: `backend/tests/conftest.py` setzt `APP_ENV=test`, die Tests nutzen SQLite im Arbeitsspeicher. PostgreSQL und Docker werden nicht gebraucht.
- Externer Kalender-Dienst: In allen Tests durch Mocks und Stubs ersetzt. Kein Netzwerkzugriff, keine API-Schlüssel.
- Netzwerk wird nur beim ersten `npm ci` zum Herunterladen der Frontend-Pakete benötigt.

## Flaky Tests

Keine bekannt. Die Tests sind deterministisch (gemockter Kalender-Dienst, feste Uhrzeit in den Service-Tests), es werden keine Tests übersprungen.

## KI-Nutzung

`verify.py` und dieses Dokument wurden mit Claude Opus 5.5 (Anthropic) erstellt und vom Team geprüft.

## Git-Hooks
 
### Werkzeug
 
Wir nutzen **pre-commit** ([pre-commit.com](https://pre-commit.com/)). Die Konfiguration liegt versioniert im Repository (`.pre-commit-config.yaml`), alle Teammitglieder haben also dieselben Hooks. pre-commit passt zu unserem Python-Backend, weil es per `pip` installiert wird (steht in `backend/requirements-dev.txt`) und keine zusätzliche Software braucht. Die Hooks laufen auch unter Windows.
 
### Installation für neue Teammitglieder
 
Mit aktivierter virtueller Umgebung, einmalig im Projekt-Hauptordner:
 
```bash
pip install -r backend/requirements-dev.txt
pre-commit install
```
 
Der zweite Befehl installiert beide Hooks (pre-commit und pre-push), weil `default_install_hook_types` in der Konfiguration gesetzt ist. Falls nur der Commit-Hook installiert wurde, hilft `pre-commit install --hook-type pre-push`.
 
### Welche Prüfung läuft wo
 
| Hook | Prüfung | Dauer | Warum hier |
|---|---|---|---|
| pre-commit | `check-merge-conflict` (keine Konfliktmarker) | < 1 s | Konfliktmarker sollen nie im Verlauf landen |
| pre-commit | `check-added-large-files` (max. 500 kB) | < 1 s | große Dateien bleiben sonst für immer in der Git-Historie |
| pre-commit | `detect-private-key` | < 1 s | private Schlüssel gehören nie ins Repository |
| pre-commit | `check-yaml` (nur geänderte YAML-Dateien) | < 1 s | kaputte Workflow-Dateien fallen vor dem Push auf |
| pre-commit | `ruff` mit Regeln `E9,F` (Syntaxfehler, undefinierte und ungenutzte Namen), nur geänderte Dateien in `backend/` | < 1 s | schnell genug für jeden Commit, findet echte Fehler |
| pre-push | `python verify.py` (alle Backend-Tests, Pylint, Frontend-Build) | ca. 25–60 s | zu langsam für jeden Commit; vor dem Push soll aber alles grün sein |
 
Pylint läuft bewusst nicht beim Commit. Ein langsamer Commit-Hook würde dazu führen, dass Teammitglieder `--no-verify` nutzen.
 
Wir haben nur die Regeln `E9,F` von ruff gewählt, weil die vollständigen Standardregeln (Import-Sortierung) bei bestehendem Code Meldungen liefern würden. Das Team hat sich in Übung 9.2 gegen `ruff format --check` entschieden, daher wird auch hier nichts umformatiert.
 
### Nachweis 1: Commit mit Linter-Verstoß wird abgelehnt
 
Datei `backend/app/hook_test.py` mit dem Inhalt `import os` (ungenutzter Import):
 
```text
(.venv) PS ...\SWT-Projekt> git commit -m "test lint"
check for merge conflicts....................................................Passed
check for added large files..................................................Passed
detect private key...........................................................Passed
check yaml...............................................(no files to check)Skipped
ruff (Syntaxfehler, undefinierte und ungenutzte Namen).......................Failed
- hook id: ruff-check
- exit code: 1
 
F401 [*] `os` imported but unused
 --> backend\app\hook_test.py:1:8
  |
1 | import os
  |        ^^
help: Remove unused import: `os`
  |
  - import os
  |
 
Found 1 error.
[*] 1 fixable with `--fix`.
```
 
Der Commit wurde abgelehnt, es ist kein Commit entstanden.
 
### Nachweis 2: Push mit kaputtem Test wird abgelehnt
 
Ein Test mit `assert False` war committet. Der anschließende `git push` wurde vom pre-push-Hook abgelehnt (gekürzte Ausgabe):
 
```text
(.venv) PS ...\SWT-Projekt> git push
check for merge conflicts....................................................Passed
check for added large files..................................................Passed
detect private key...........................................................Passed
check yaml...............................................(no files to check)Skipped
ruff (Syntaxfehler, undefinierte und ungenutzte Namen)...(no files to check)Skipped
verify.py (Tests, Pylint, Frontend-Build)....................................Failed
- hook id: verify
- exit code: 1
 
=== [1/4] Backend-Tests (pytest und behave) ===
 
>>> python.EXE -m pytest
 
============================= test session starts =============================
platform win32 -- Python 3.13.3, pytest-9.2.0, pluggy-1.7.0
collected 98 items
 
tests\unit\test_rezept_service_mocks.py F...............                 [ 41%]
...
 
================================== FAILURES ===================================
_________________________________ test_kaputt _________________________________
 
    def test_kaputt():
>       assert False
E       assert False
 
tests\unit\test_rezept_service_mocks.py:28: AssertionError
=========================== short test summary info ===========================
FAILED tests/unit/test_rezept_service_mocks.py::test_kaputt - assert False
=================== 1 failed, 97 passed, 1 warning in 3.16s ===================
 
VERIFY FEHLGESCHLAGEN bei Schritt 1: Backend-Tests (pytest und behave) (9.0 s)
 
error: failed to push some refs to 'https://github.com/Hoylerma/SWT-Projekt.git'
```
 
### Aufräumen
 
Der kaputte Test wurde mit `git revert` zurückgenommen. Danach liefen Commit und Push wieder erfolgreich durch (`verify.py ... Passed`).
 
Beim ersten Versuch scheiterte der Push-Hook noch an der Umgebung (`npm` bzw. `node` wurde im Git-Hook nicht gefunden). Deshalb sucht `verify.py` jetzt `npm` robuster und legt den Node-Ordner in den `PATH` der Unterprozesse.
 
### Hinweis
 
Hooks lassen sich mit `git commit --no-verify` bzw. `git push --no-verify` überspringen. Deshalb gibt es zusätzlich die CI-Pipeline (siehe [pipeline.md](pipeline.md)).
 
### KI-Nutzung
 
Die Konfiguration `.pre-commit-config.yaml` und dieser Abschnitt wurden mit Claude Sonnet 5.5 (Anthropic) erstellt und vom Team geprüft.
 