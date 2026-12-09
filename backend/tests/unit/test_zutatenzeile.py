import pytest

from app.models import Zutatenzeile
from app.rezept_service import EingabeFehler, RezeptEingabe, RezeptService, ZutatEingabe
from tests.stubs.in_memory_rezept import InMemoryRezeptRepository
from tests.stubs.kalender_dienst_stub import KalenderDienstStub


def anlegen(name="Pasta", portionen=2, saison=None, zutaten=None):
    if zutaten is None:
        zutaten = [ZutatEingabe("Nudeln", 500, "g")]
    s = RezeptService(InMemoryRezeptRepository(), KalenderDienstStub())
    return s.rezept_anlegen(RezeptEingabe(name, portionen, saison, zutaten))


def test_gueltige_zutatenzeile_hat_die_gesetzten_werte():
    z = Zutatenzeile(name="Nudeln", menge=500, einheit="g")
    assert (z.name, z.menge, z.einheit) == ("Nudeln", 500, "g")


@pytest.mark.parametrize("name", [None, "", "  "])
def test_fehlender_name_wird_abgelehnt(name):
    with pytest.raises(ValueError):
        Zutatenzeile(name=name, menge=1, einheit="g")


def test_fehlende_menge_wird_abgelehnt():
    with pytest.raises(ValueError):
        Zutatenzeile(name="Nudeln", menge=None, einheit="g")


@pytest.mark.parametrize("einheit", [None, "", " "])
def test_fehlende_einheit_wird_abgelehnt(einheit):
    with pytest.raises(ValueError):
        Zutatenzeile(name="Nudeln", menge=1, einheit=einheit)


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
        
