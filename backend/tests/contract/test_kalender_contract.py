"""Contract-Test (Lab 8.6) für die Grenze zum Kalender-Dienst (Schnittstelle KalenderDienst).

Vertrag:
1. aktuelles_datum() liefert einen Text im Format JJJJ-MM-TT, der ein gültiges Datum ist.
2. Ist der Dienst nicht erreichbar, wird KalenderDienstFehler ausgelöst, nichts anderes.

Jede Implementierung der Schnittstelle muss denselben Vertrag erfüllen. Ein späterer echter
Client wird in die beiden Listen unten aufgenommen.
"""

import re
from datetime import date

import pytest

from app.kalender import KalenderDienstFehler, MockKalenderDienst
from tests.stubs.kalender_dienst_stub import KalenderDienstStub


def stub_mit_datum():
    stub = KalenderDienstStub()
    stub.liefere_datum("2026-07-15")
    return stub


def stub_mit_timeout():
    stub = KalenderDienstStub()
    stub.simuliere_timeout()
    return stub


def stub_mit_fehler():
    stub = KalenderDienstStub()
    stub.simuliere_fehler()
    return stub


ERREICHBAR = [
    pytest.param(MockKalenderDienst, id="mock-heute"),
    pytest.param(lambda: MockKalenderDienst(datum="2026-01-31"), id="mock-festes-datum"),
    pytest.param(stub_mit_datum, id="stub"),
]

NICHT_ERREICHBAR = [
    pytest.param(lambda: MockKalenderDienst(ausfall=True), id="mock-ausfall"),
    pytest.param(stub_mit_timeout, id="stub-timeout"),
    pytest.param(stub_mit_fehler, id="stub-fehler"),
]


@pytest.mark.parametrize("erzeuge_dienst", ERREICHBAR)
def test_liefert_datum_im_format_jjjj_mm_tt(erzeuge_dienst):
    antwort = erzeuge_dienst().aktuelles_datum()

    assert isinstance(antwort, str)
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", antwort)
    date.fromisoformat(antwort)  


@pytest.mark.parametrize("erzeuge_dienst", NICHT_ERREICHBAR)
def test_ausfall_wird_als_kalenderdienstfehler_gemeldet(erzeuge_dienst):
    with pytest.raises(KalenderDienstFehler):
        erzeuge_dienst().aktuelles_datum()

## KI Nutzung: Anthropic Claude Sonnet 5.5 
## Umwandlung der Testidee in Code