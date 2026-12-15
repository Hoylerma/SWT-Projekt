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