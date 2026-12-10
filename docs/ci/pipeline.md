## Exercise 9.1: Aufbau der Pipeline

### Trigger

Der Workflow startet bei `push` und bei `pull_request`. Damit arbeiten wir am meisten, eigentlich sogar ausschließlich. So ist der `main`-Branch immer abgesichert, und es werden keine Fehler übersehen oder übernommen.

Für manuelle Läufe haben wir zusätzlich `workflow_dispatch` hinzugefügt. Es schadet nicht, und so kann man jederzeit von Hand einen Lauf starten.

### Runner

Beide Jobs laufen auf `ubuntu-latest`, weil die Aufgabe das verlangt.

### Environment

Das Backend läuft mit **Python 3.12**, weil unser Projekt auf diese Version konfiguriert ist. Weitere Versionen gibt es nicht. Das Frontend nutzt Node.js 22.

### Jobs und Steps

- **`backend`:** prüft die statische Analyse und führt die bisher implementierten Tests aus.
- **`frontend`:** prüft das, was bereits vorhanden ist. Unser Frontend ist zum aktuellen Zeitpunkt noch nicht vollständig implementiert, und es gibt noch keine Frontend-Tests. Deshalb wird nur der Build geprüft.

**Bewusst nicht in der CI:**

- **Produktions-Datenbank:** Die echte Datenbank (PostgreSQL) wird in der CI nicht genutzt. Die Tests laufen mit einer In-Memory-Datenbank.
- **Live External Dependency:** Die externe Abhängigkeit wird aktuell nur gemockt.

### Pylint als Gate

In Lab 6.3 hatten wir Pylint noch nicht als harte Prüfung vorgesehen, weil es damals viele Falsch-Positive wegen behave gab. Diese sind inzwischen gezielt mit Begründung abgeschaltet, und die Note liegt wieder bei 10,00. Deshalb läuft Pylint jetzt mit `--fail-under=9`, wie in Lab 6.3 als nächster Schritt geplant. Neue Meldungen sieht man im Log, ohne dass eine einzelne Stilwarnung sofort den Build bricht. Fällt die Note unter 9, wird der Lauf rot.
