import pytest

from app.rezept_service import EingabeFehler, RezeptEingabe, RezeptService, ZutatEingabe
from tests.stubs.in_memory_rezept import InMemoryRezeptRepository
from tests.stubs.kalender_dienst_stub import KalenderDienstStub



def test_ohne_saison_gilt_ganzjaehrig():
    r = anlegen(saison=None)
    assert r.saison == "ganzjährig"


@pytest.mark.parametrize("saison", ["winter", "Sommerzeit", ""])
def test_unbekannte_saison_wird_abgelehnt(saison):
    with pytest.raises(EingabeFehler, match="Saison"):
        anlegen(saison=saison)


def test_bei_ungueltiger_eingabe_wird_nichts_gespeichert():
    s = RezeptService(InMemoryRezeptRepository(), KalenderDienstStub())
    zutaten = [ZutatEingabe("Nudeln", 1, "g"), ZutatEingabe("Salz", 0, "g")]
    with pytest.raises(EingabeFehler):
        s.rezept_anlegen(RezeptEingabe("Pasta", 2, None, zutaten))
    assert not s.rezepte_auflisten()

def anlegen(name="Pasta", portionen=2, saison=None, zutaten=None):
    if zutaten is None:
        zutaten = [ZutatEingabe("Nudeln", 500, "g")]
    s = RezeptService(InMemoryRezeptRepository(), KalenderDienstStub())
    return s.rezept_anlegen(RezeptEingabe(name, portionen, saison, zutaten))
