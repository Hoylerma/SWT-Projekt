# Setup: WG Cook

## Voraussetzungen

- Python 3.12 oder neuer (für die Tests ohne Docker)
- Node.js 22 oder neuer mit npm (für das Frontend)
- Docker mit Docker Compose (für Backend und Datenbank)

## Umgebungsvariablen

| Variable | Bedeutung | Standard |
|---|---|---|
| `APP_ENV` | Profil: `dev` oder `test` | `dev` |
| `DATABASE_URL` | Adresse der Datenbank, überschreibt das Profil | Profil `dev`: PostgreSQL auf `localhost:5432` (Benutzer, Passwort und Datenbank `wgcook`), Profil `test`: SQLite im Arbeitsspeicher |

Für die Tests muss **nichts** gesetzt werden, `backend/tests/conftest.py` setzt `APP_ENV=test` und nutzt damit nie die Produktions-Datenbank.

## Backend und Datenbank starten

```bash
docker compose up --build
```

Danach läuft das Backend auf `http://localhost:8000`, die Datenbank auf Port 5432. Prüfen:

```bash
curl http://localhost:8000/api/v1/health
# {"status":"ok"}
```

## Backend-Tests ausführen (ohne Docker)

```bash
cd backend
python -m venv .venv
# Windows:   .venv\Scripts\activate
# Linux/Mac: source .venv/bin/activate
pip install -r requirements-dev.txt

python run_tests.py   # komplette Suite: Unit-, Smoke- und BDD-Tests

pytest                # Unit-, Smoke- und Architektur-Tests
pytest tests/unit     # nur die Unit-Tests der Entitäten (ohne Datenbank)
pytest tests/smoke    # nur die Smoke-Tests (health check)
pytest tests/architecture  # nur der Architektur-Konformitätstest (Lab 7.5)
behave tests/features # nur die BDD-Akzeptanztests (Lab 5)
```

Die Tests brauchen weder die PostgreSQL-Datenbank noch den Kalender-Dienst.

## Statische Analyse ausführen (Lab 6)

Pylint und ruff sind in `requirements-dev.txt` enthalten (siehe oben), die Konfiguration liegt in `backend/pyproject.toml`. Im Ordner `backend/` mit aktivierter `.venv`:

```bash
ruff format --check .           # meldet nicht formatierte Dateien (< 1 s)
ruff format --diff .            # zeigt die Änderungen, ohne sie anzuwenden
ruff format .                   # formatiert alle Dateien automatisch

pylint app tests run_tests.py   # Linter mit Note 0–10 (ca. 30 s)
```

Beide Befehle beenden sich mit einem Exit-Code ungleich 0, wenn sie etwas finden (Pylint bei Befunden, `ruff format --check` bei abweichender Formatierung). Darauf baut später die CI in Lab 9 auf.

Erwarteter Stand: `23 files already formatted` und `Your code has been rated at 10.00/10`. Begründung, Ergebnisse und Bewertung: [spec/static-analysis.md](spec/static-analysis.md).

## Frontend starten

```bash
cd frontend
npm install
npm run dev      # Entwicklungsserver auf http://localhost:5173
npm run build    # Produktions-Build prüfen
```

Das Frontend ist in Lab 4 nur ein Skelett mit Routing: Startseite (`/`), Rezepte (`/rezepte`) und eine Seite für unbekannte Adressen. Es ruft noch keine API auf.

## Projektstruktur

```
backend/
  app/            Anwendung (main, Geschäftslogik, Datenzugriff, Modelle)
  app/api/        Präsentationsschicht (HTTP-Endpunkte)
  tests/unit/     Unit-Tests der Entitäten, ohne Datenbank
  tests/smoke/    Smoke-Tests (health check)
  tests/architecture/  Architektur-Konformitätstest (Schichtenregeln)
frontend/         Web-Oberfläche (Vite, React, React Router)
docs/             Dokumentation (spec/ mit Anforderungen, Datenmodell usw.)
docker-compose.yml
```
