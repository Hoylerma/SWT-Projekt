import pytest

from app.models import Rezept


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
