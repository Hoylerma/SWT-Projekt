import pytest

from app.rezept_service import EingabeFehler, RezeptEingabe, RezeptService, ZutatEingabe
from tests.stubs.in_memory_rezept import InMemoryRezeptRepository
from tests.stubs.kalender_dienst_stub import KalenderDienstStub


def anlegen(name="Pasta", portionen=2, saison=None, zutaten=None):
    if zutaten is None:
        zutaten = [ZutatEingabe("Nudeln", 500, "g")]
    s = RezeptService(InMemoryRezeptRepository(), KalenderDienstStub())
    return s.rezept_anlegen(RezeptEingabe(name, portionen, saison, zutaten))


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


@pytest.mark.parametrize("laenge", [1, 60])
def test_zutatenname_an_den_grenzen_wird_angenommen(laenge):
    r = anlegen(zutaten=[ZutatEingabe("Z" * laenge, 1, "g")])
    assert len(r.zutaten[0].name) == laenge


def test_zutatenname_mit_61_zeichen_wird_abgelehnt():
    with pytest.raises(EingabeFehler, match="60 Zeichen"):
        anlegen(zutaten=[ZutatEingabe("Z" * 61, 1, "g")])


@pytest.mark.parametrize("menge", [0.01, 1, 99999])
def test_menge_im_gueltigen_bereich_wird_angenommen(menge):
    r = anlegen(zutaten=[ZutatEingabe("Salz", menge, "g")])
    assert r.zutaten[0].menge == menge


@pytest.mark.parametrize("menge", [0, -1, 99999.01, 100000])
def test_menge_ausserhalb_wird_abgelehnt(menge):
    with pytest.raises(EingabeFehler, match="Menge"):
        anlegen(zutaten=[ZutatEingabe("Salz", menge, "g")])


@pytest.mark.parametrize("einheit", ["g", "kg", "ml", "l", "Stück", "EL", "TL"])
def test_jede_einheit_der_liste_wird_angenommen(einheit):
    r = anlegen(zutaten=[ZutatEingabe("Salz", 1, einheit)])
    assert r.zutaten[0].einheit == einheit


@pytest.mark.parametrize("einheit", ["", "Prise", "G"])
def test_einheit_ausserhalb_der_liste_wird_abgelehnt(einheit):
    with pytest.raises(EingabeFehler, match="Einheit"):
        anlegen(zutaten=[ZutatEingabe("Salz", 1, einheit)])


def test_doppelte_zutat_wird_ohne_gross_klein_und_leerzeichen_erkannt():
    zutaten = [ZutatEingabe("Tomate", 1, "Stück"), ZutatEingabe(" tomate ", 2, "Stück")]
    with pytest.raises(EingabeFehler, match="kommt bereits vor"):
        anlegen(zutaten=zutaten)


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
