import pytest

from app.models import Rezept
from app.rezept_service import EingabeFehler, RezeptEingabe, RezeptService, ZutatEingabe
from tests.stubs.in_memory_rezept import InMemoryRezeptRepository
from tests.stubs.kalender_dienst_stub import KalenderDienstStub


def anlegen(name="Pasta", portionen=2, saison=None, zutaten=None):
    if zutaten is None:
        zutaten = [ZutatEingabe("Nudeln", 500, "g")]
    s = RezeptService(InMemoryRezeptRepository(), KalenderDienstStub())
    return s.rezept_anlegen(RezeptEingabe(name, portionen, saison, zutaten))


def test_gueltiges_rezept_hat_die_gesetzten_werte():
    r = Rezept(name="Pasta", portionen=2)
    assert r.name == "Pasta"
    assert r.portionen == 2


@pytest.mark.parametrize("name", [None, "", "   ", "P" * 101])
def test_invalider_name_wird_abgelehnt(name):
    with pytest.raises(ValueError):
        Rezept(name=name, portionen=2)


def test_fehlende_portionen_werden_abgelehnt():
    with pytest.raises(ValueError):
        Rezept(name="Pasta", portionen=None)


def test_add_zutat_haengt_zeile_an_und_gibt_sie_zurueck():
    r = Rezept(name="Pasta", portionen=2)
    zeile = r.add_zutat("Nudeln", 500, "g")
    assert zeile in r.zutaten
    assert len(r.zutaten) == 1


@pytest.mark.parametrize("name", ["P", "P" * 100])
def test_name_an_den_grenzen_wird_angenommen(name):
    r = Rezept(name=name, portionen=2)
    assert r.name == name


def test_spaeter_geleerter_name_wird_abgelehnt():
    r = Rezept(name="Pasta", portionen=2)
    with pytest.raises(ValueError):
        r.name = "  "


@pytest.mark.parametrize("portionen", [1, 20])
def test_portionen_an_den_grenzen_werden_angenommen(portionen):
    r = anlegen(portionen=portionen)
    assert r.portionen == portionen


@pytest.mark.parametrize("portionen", [0, 21, -1, None])
def test_portionen_ausserhalb_werden_abgelehnt(portionen):
    with pytest.raises(EingabeFehler, match="Portionszahl"):
        anlegen(portionen=portionen)


def test_name_mit_100_zeichen_wird_angenommen():
    r = anlegen(name="P" * 100)
    assert len(r.name) == 100


def test_name_mit_101_zeichen_wird_abgelehnt():
    with pytest.raises(EingabeFehler, match="100 Zeichen"):
        anlegen(name="P" * 101)
