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

In Lab 6.3 hatten wir Pylint noch nicht als harte Prüfung vorgesehen, weil es damals viele Falsch-Positive wegen behave gab. Diese sind inzwischen gezielt mit Begründung abgeschaltet, und die Note liegt wieder bei 10,00. Deshalb läuft Pylint jetzt mit `--fail-under=9`, wie in Lab 6.3 als nächster Schritt geplant. Neue Meldungen sieht man im Log, ohne dass eine einzelne Stilwarnung sofort den Build bricht. Fällt die Note unter 9, wird der Lauf rot.

## Erweiterungen aus Übung 9.2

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

Lokal laufen dieselben Befehle (siehe [local-verification.md](local-verification.md)), aber nur mit der installierten Python-Version. Ein Lauf kann deshalb in der CI für eine Version rot sein, obwohl er lokal grün ist. Dann die betroffene Version lokal installieren und in einer eigenen virtuellen Umgebung prüfen.

### Warum nicht eine andere Erweiterung

- **`ruff format --check`:** In Lab 6.3 hatten wir diese Prüfung für die CI vorgesehen. Im Team haben wir uns jetzt dagegen entschieden: Sie wäre möglich, ist aber nicht nötig. Sie prüft nur das Layout, nicht die Funktion, würde vorab ein Umformatieren bestehender Dateien erfordern und jeden Push mit abweichender Formatierung rot machen. Pylint bleibt als Qualitätsprüfung in der CI, ruff kann weiterhin lokal genutzt werden.
- **Sicherheitsprüfung (pip-audit):** Geringer Nutzen, weil WG Cook keine sensiblen Daten hält und wir nur Mindestversionen angeben.
- **Caching:** Bei unserem kleinen Projekt kaum spürbar.

### Nachweis

Erfolgreicher Workflow-Lauf: 

![Erfolgreicher CI-Lauf mit Python 3.12 und 3.13](9.2_erfolgreicher_lauf.png)

