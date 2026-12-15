## Exercise 9.1: Aufbau der Pipeline

### Trigger

Der Workflow startet bei `push` und bei `pull_request`. Damit arbeiten wir am meisten, eigentlich sogar ausschließlich. So ist der `main`-Branch immer abgesichert, und es werden keine Fehler übersehen oder übernommen.

Für manuelle Läufe haben wir zusätzlich `workflow_dispatch` hinzugefügt. Es schadet nicht, und so kann man jederzeit von Hand einen Lauf starten.

### Runner

Beide Jobs laufen auf `ubuntu-latest`, weil die Aufgabe das verlangt.

### Environment

Das Backend läuft mit **Python 3.12** als Mindestversion und zusätzlich mit **3.13** (Matrix, siehe Übung 9.2). Das Frontend nutzt Node.js 22.

### Jobs und Steps

- **`backend`:** prüft die statische Analyse und führt die bisher implementierten Tests aus.
- **`frontend`:** prüft das, was bereits vorhanden ist. Unser Frontend ist zum aktuellen Zeitpunkt noch nicht vollständig implementiert, und es gibt noch keine Frontend-Tests. Deshalb wird nur der Build geprüft.

**Bewusst nicht in der CI:**

- **Produktions-Datenbank:** Die echte Datenbank (PostgreSQL) wird in der CI nicht genutzt. Die Tests laufen mit einer In-Memory-Datenbank.
- **Live External Dependency:** Die externe Abhängigkeit wird aktuell nur gemockt.

### Pylint als Gate

In Lab 6.3 hatten wir Pylint noch nicht als harte Prüfung vorgesehen, weil es damals viele Falsch-Positive wegen behave gab. Diese sind inzwischen gezielt mit Begründung abgeschaltet, und die Note liegt bei über 9. Deshalb läuft Pylint jetzt mit `--fail-under=9`, wie in Lab 6.3 als nächster Schritt geplant. Neue Meldungen sieht man im Log, ohne dass eine einzelne Stilwarnung sofort den Build bricht. Fällt die Note unter 9, wird der Lauf rot.


## Parität mit lokal, Hooks und Nachweise

### Parität zwischen lokal und CI

| Schritt in `verify.py` (lokal) | Schritt in `ci.yml` |
|---|---|
| 1. Backend-Tests: `python run_tests.py` | Job `backend`, Step „Tests (pytest und behave)“ |
| 2. Linter: `python -m pylint app tests run_tests.py --fail-under=9` | Job `backend`, Step „Linter (Pylint …)“ |
| 3. und 4. Frontend: `npm ci`, `npm run build` | Job `frontend`, Steps „Abhängigkeiten installieren“ und „Produktions-Build“ |

Die Befehle sind dieselben. Lokal läuft alles nacheinander in einem Skript, in der CI sind Backend und Frontend zwei parallele Jobs, und das Backend läuft zusätzlich mit zwei Python-Versionen (Matrix).

**Wenn ein Check lokal grün, in der CI aber rot ist:**
1. Das Log des roten Steps in GitHub Actions lesen.
2. Die Python-Version prüfen (die CI testet 3.12 und 3.13) und gegebenenfalls in einer neuen virtuellen Umgebung mit dieser Version nachstellen.
3. Auf einem frischen Klon testen (`git clone`, `pip install -r backend/requirements-dev.txt`, `python verify.py`), um vergessene Dateien oder nur lokal installierte Pakete zu finden.

**Wenn ein Check in der CI grün, lokal aber rot ist:** zuerst `pip install -r backend/requirements-dev.txt` und `npm ci` ausführen, weil lokale Pakete oft veraltet sind.

### Hooks und CI

Die Hooks (siehe [local-verification.md](local-verification.md), Abschnitt „Git-Hooks“) fangen Fehler früh ab: Konfliktmarker, Schlüssel und Syntaxfehler schon beim Commit, kaputte Tests oder ein fehlschlagender Build vor dem Push. Das spart Zeit, weil man nicht auf die CI warten muss.

CI ist trotzdem nötig, weil sich Hooks mit `--no-verify` überspringen lassen, bei neuen Teammitgliedern fehlen können und nur auf dem eigenen Rechner laufen. Die Pipeline läuft auf einer sauberen Maschine und prüft zusätzlich eine zweite Python-Version.

### Nachweis: die CI schlägt an

Auf dem Branch `Lab-9` wurde ein Test absichtlich kaputt gemacht (`assert False`) und gepusht. Der pre-push-Hook war zu diesem Zeitpunkt noch nicht installiert, der Push entspricht also einem Push mit `--no-verify`. Die CI hat den Fehler auf beiden Python-Versionen gefunden (`1 failed, 97 passed`).

- Roter Lauf: https://github.com/Hoylerma/SWT-Projekt/actions/runs/49539170926
- Grüner Lauf nach dem Zurücknehmen (`git revert`): https://github.com/Hoylerma/SWT-Projekt/actions/runs/49551399667

![Roter CI-Lauf](roter-lauf.png)

## Enhancement

### Was wir hinzugefügt haben

Eine **Test-Matrix** über zwei Python-Versionen (`strategy.matrix` in `ci.yml`). Der Job `backend` läuft parallel mit **3.12** und **3.13**, jeweils mit Installation, Pylint und allen Tests. `fail-fast: false` sorgt dafür, dass beide Läufe zu Ende laufen, auch wenn einer fehlschlägt.

### Warum das zu unserem Projekt passt

In [setup.md](../setup.md) steht als Voraussetzung „Python 3.12 oder neuer“. Bisher hat die CI nur 3.12 geprüft. Im Team wird lokal auch mit neueren Versionen gearbeitet. Die Matrix prüft die Mindestversion und eine neuere Version automatisch.

### Nutzen gegen Kosten

- **Nutzen:** Inkompatibilitäten zwischen Python-Version, unserem Code und den Paketen fallen früh auf. Kein externer Dienst, keine Änderung am Anwendungscode.
- **Laufzeit:** Der Backend-Job läuft zweimal. Durch die parallele Ausführung dauert der Workflow kaum länger, verbraucht aber etwa doppelt so viele Minuten für das Backend.
- **Wartung:** Neue Versionen müssen in die Liste eingetragen werden. Geprüft ist nur, was dort steht, „oder neuer“ also nicht allgemein.
- **Falsch-Positive:** Keine zusätzlichen Prüfregeln, daher kaum zu erwarten.
- **Grenze:** Der Docker-Container nutzt weiterhin 3.12.

### Lokal und CI

Lokal laufen dieselben Befehle (siehe [local-verification.md](local-verification.md)), aber nur mit der installierten Python-Version. Ein Lauf kann deshalb in der CI für eine Version rot sein, obwohl er lokal grün ist. Dann die betroffene Version lokal installieren und in einer eigenen virtuellen Umgebung prüfen. In einen Hook gehört die Matrix nicht: Sie bräuchte mehrere Python-Installationen und würde jeden Push verlangsamen. Sie bleibt deshalb nur in der CI.

### Warum nicht eine andere Erweiterung

- **`ruff format --check`:** In Lab 6.3 hatten wir diese Prüfung für die CI vorgesehen. Im Team haben wir uns jetzt dagegen entschieden: Sie wäre möglich, ist aber nicht nötig. Sie prüft nur das Layout, nicht die Funktion, würde vorab ein Umformatieren bestehender Dateien erfordern und jeden Push mit abweichender Formatierung rot machen. Pylint bleibt als Qualitätsprüfung in der CI, ruff kann weiterhin lokal genutzt werden.
- **Sicherheitsprüfung (pip-audit):** Geringer Nutzen, weil WG Cook keine sensiblen Daten hält und wir nur Mindestversionen angeben.
- **Caching:** Bei unserem kleinen Projekt kaum spürbar.

### Nachweis

Erfolgreicher Workflow-Lauf: 

![Erfolgreicher CI-Lauf mit Python 3.12 und 3.13](9.2_erfolgreicher_lauf.png)

