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
pytest tests/contract      # nur der Contract-Test (Lab 8.6)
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

Seiten: Startseite (`/`), Rezepte (`/rezepte`) und eine Seite für unbekannte Adressen.

**Angebundener Endpunkt (Lab 8.5):** Die Seite `/rezepte` ruft `GET /api/v1/rezepte` auf und zeigt die Rezepte als Liste, der Code liegt in `frontend/src/pages/Rezepte.jsx`. Ist das Backend nicht erreichbar oder antwortet es mit 4xx/5xx, erscheint eine Fehlermeldung. Der Entwicklungsserver leitet `/api` an `http://localhost:8000` weiter (`frontend/vite.config.js`), das Backend muss also parallel laufen.

## Contract-Test (Lab 8.6)

Werkzeug: **pytest** mit parametrisierten Tests. `backend/tests/contract/test_kalender_contract.py` prüft für `MockKalenderDienst` und den Test-Stub denselben Vertrag der Schnittstelle `KalenderDienst`: Datum im Format `JJJJ-MM-TT`, bei Ausfall `KalenderDienstFehler`. Der Test läuft mit `pytest` automatisch mit.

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

REST-API (Lab 8.4)

Basis-URL bei laufendem Backend: http://localhost:8000. Alle Antworten sind JSON. Interaktive Doku (Swagger) unter /docs.

Methode	Pfad	Zweck	Erfolg	Fehler
POST	/api/v1/rezepte	Rezept mit Zutaten anlegen	201	422 ungültige Eingabe
GET	/api/v1/rezepte	Alle Rezepte, alphabetisch	200	-
GET	/api/v1/rezepte/{id}	Ein Rezept mit allen Zutaten	200	404 unbekannte ID
DELETE	/api/v1/rezepte/{id}	Rezept samt Zutaten löschen	204	404 unbekannte ID
POST	/api/v1/rezepte/{id}/zutaten	Zutatenzeile anhängen	201	404, 422
GET	/api/v1/rezepte/{id}/zutaten	Zutatenzeilen eines Rezepts	200	404
GET	/api/v1/rezepte/suche?zutaten=Tomate&zutaten=Zwiebel	Rezepte zu vorhandenen Zutaten finden	200	422 ohne Zutat
GET	/api/v1/saison	Aktuelle Saison vom Kalender-Dienst (Mock)	200	503 Dienst nicht verfügbar
GET	/api/v1/health	Health-Check	200	-

Beispiel: Rezept anlegen

bash
curl -X POST http://localhost:8000/api/v1/rezepte -H "Content-Type: application/json" \
  -d '{"name":"Tomatensalat","portionen":2,"saison":"Sommer","zutaten":[{"name":"Tomaten","menge":3,"einheit":"Stück"}]}'

Fehlerformat: {"detail": "<Meldung>"}. Fehlende oder falsch typisierte Felder meldet FastAPI mit 422 und einer Liste unter detail.

Kalender-Dienst als Mock: Der Dienst ist durch MockKalenderDienst ersetzt und liefert das heutige Datum. Mit der Umgebungsvariable KALENDER_MODUS=ausfall simuliert er einen Ausfall:

bash
# Windows PowerShell, im Ordner backend
$env:KALENDER_MODUS = "ausfall"
$env:APP_ENV = "test"        # SQLite im Arbeitsspeicher, ohne Docker
uvicorn app.main:app --reload

Bei Ausfall antwortet /api/v1/saison mit 503. Die Suche (/api/v1/rezepte/suche) läuft dagegen weiter ohne Saison-Sortierung und liefert im Feld hinweis die Meldung „Saisonale Sortierung ist gerade nicht verfügbar“ (FR-13).