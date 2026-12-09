"""KI-generiert mit Claude Sonnet 5.5 (Anthropic)"""


# pylint: disable=redefined-outer-name  # pytest-Fixtures werden als Parameter übergeben

import pytest 
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session 
from sqlalchemy.pool import StaticPool

from app.models import Base, Rezept, Zutatenzeile
from app.repository import SqlRezeptRepository


@pytest.fixture
def engine():
    # StaticPool: alle Sessions teilen sich dieselbe In-Memory-Datenbank dieses Tests.
    eng = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(eng)
    yield eng
    eng.dispose()


@pytest.fixture 
def session(engine):
    with Session(engine) as s:
        yield s 

@pytest.fixture
def repository(session):
    return SqlRezeptRepository(session)

@pytest.fixture 
def pruef_session(engine):
    """Zweite, unabhängige Session, um den tatsächlichen Datenbankzustand zu lesen."""
    with Session(engine) as s:
        yield s


def neues_rezept(name="Tomatensalat", saison="Sommer", *zutaten):
    r = Rezept(name=name, portionen=2, saison=saison)
    for zutat in zutaten or (("Tomaten", 3, "Stück"),):
        r.add_zutat(*zutat)
    return r 


def anzahl(pruef_session, modell) -> int:
    return pruef_session.scalar(select(func.count()).select_from(modell))


# ---- Anlegen ----

def test_speichern_vergibt_id_und_legt_rezept_und_zutaten_an(repository, pruef_session):
    rezept = repository.speichern(neues_rezept())

    assert rezept.id is not None
    gespeichert = pruef_session.get(Rezept, rezept.id)
    assert gespeichert.name == "Tomatensalat"
    assert gespeichert.saison == "Sommer"
    assert [z.name for z in gespeichert.zutaten] == ["Tomaten"]


def test_speichern_ohne_saison_nutzt_standard_ganzjaehrig(repository, pruef_session):
    rezept = repository.speichern(Rezept(name="Brot", portionen=4))

    assert pruef_session.get(Rezept, rezept.id).saison == "ganzjährig"


# ---- Finden ----

def test_finden_liefert_gespeichertes_rezept(repository):
    rezept = repository.speichern(neues_rezept())

    gefunden = repository.finden(rezept.id)

    assert gefunden.id == rezept.id 
    assert gefunden.name == "Tomatensalat"


def test_finden_mit_unbekannter_id_liefert_none(repository):
    assert repository.finden(999) is None 

def test_alle_liefert_alle_rezepte_in_der_reihenfolge_der_ids(repository):
    erstes = repository.speichern(neues_rezept("Suppe", "Winter"))
    zweites = repository.speichern(neues_rezept("Salat", "Sommer"))

    assert [r.id for r in repository.alle()] == [erstes.id, zweites.id]


def test_alle_ohne_rezepte_liefert_leere_liste(repository):
    assert repository.alle() == []


# ---- Abfrage nach natürlichem Schlüssel (Saison) ----

def test_nach_saison_liefert_nur_rezepte_dieser_saison(repository):
    repository.speichern(neues_rezept("Suppe", "Winter"))
    sommer = repository.speichern(neues_rezept("Salat", "Sommer"))
    repository.speichern(neues_rezept("Brot", "ganzjährig"))

    treffer = repository.nach_saison("Sommer")

    assert [r.id for r in  treffer] == [sommer.id]


def test_nach_saison_ohne_treffer_liefert_leere_liste(repository):
    repository.speichern(neues_rezept("Suppe", "Winter"))

    assert repository.nach_saison("Herbst") == []



# ---- Kind anhängen ----

def test_zutat_hinzufuegen_speichert_zeile_beim_rezept(repository, pruef_session):
    rezept = repository.speichern(neues_rezept())

    zeile = repository.zutat_hinzufuegen(
        rezept.id, Zutatenzeile(name="Zwiebel", menge=1, einheit="Stück")
    )

    assert zeile.id is not None 
    gespeichert = pruef_session.get(Zutatenzeile, zeile.id)
    assert gespeichert.rezept_id == rezept.id
    assert gespeichert.name == "Zwiebel"



def test_zutat_hinzufuegen_bei_unbekanntem_rezept_liefert_none_und_speichert_nichts(
        repository, pruef_session
):
    ergebnis = repository.zutat_hinzufuegen(
        999, Zutatenzeile(name="Zwiebel", menge=1, einheit="Stück")
    )

    assert ergebnis is None
    assert anzahl(pruef_session, Zutatenzeile) == 0


def test_zutaten_von_liefert_nur_zutaten_dieses_rezepts_in_reihenfolge(repository):
    salat = repository.speichern(neues_rezept("Salat", "Sommer", ("Tomaten", 3, "Stück")))
    repository.speichern(neues_rezept("Suppe", "Winter", ("Kartoffeln", 500, "g")))
    repository.zutat_hinzufuegen(salat.id, Zutatenzeile(name="Gurke", menge=1, einheit="Stück"))

    zutaten = repository.zutaten_von(salat.id)

    assert [z.name for z in zutaten] == ["Tomaten", "Gurke"]


def test_zutaten_von_unbekanntem_rezept_liefert_leere_liste(repository):
    assert repository.zutaten_von(999) == []


# ---- Ändern ----

def test_aktualisieren_aendert_nur_die_uebergebenen_felder(repository, pruef_session):
    rezept = repository.speichern(neues_rezept())

    ergebnis = repository.aktualisieren(rezept.id, name="Griechischer Salat", portionen=4)

    assert ergebnis.id == rezept.id
    gespeichert = pruef_session.get(Rezept, rezept.id)
    assert gespeichert.name == "Griechischer Salat"
    assert gespeichert.portionen == 4
    assert gespeichert.saison == "Sommer" # unverändert


def test_aktualisieren_kann_die_saison_aendern(repository, pruef_session):
    rezept = repository.speichern(neues_rezept())

    repository.aktualisieren(rezept.id, saison="Herbst")

    assert pruef_session.get(Rezept, rezept.id).saison == "Herbst"


def test_aktualisieren_mit_unbekannter_id_liefert_none(repository):
    assert repository.aktualisieren(999, name="Egal") is None 


def test_aktualisieren_mit_leerem_namen_wirft_fehler_und_aendert_nichts(repository, pruef_session):
    rezept = repository.speichern(neues_rezept())

    with pytest.raises(ValueError):
        repository.aktualisieren(rezept.id, name="  ")

    assert pruef_session.get(Rezept, rezept.id).name == "Tomatensalat"


# ---- Löschen ----

def test_loeschen_entfernt_rezept_und_alle_zutatenzeilen(repository, pruef_session):

    rezept = repository.speichern(neues_rezept("Salat", "Sommer", ("Tomaten", 3, "Stück"), ("Gurke", 1, "Stück"))
                                  )
    rezept_id = rezept.id
    
    assert repository.loeschen(rezept_id) is True

    assert pruef_session.get(Rezept, rezept_id) is None
    assert anzahl(pruef_session, Zutatenzeile) == 0


def test_loeschen_laesst_andere_rezepte_unberuehrt(repository, pruef_session):
    weg = repository.speichern(neues_rezept("Salat", "Sommer"))
    bleibt = repository.speichern(neues_rezept("Suppe", "Winter", ("Kartoffeln", 500, "g")))

    repository.loeschen(weg.id)

    assert anzahl(pruef_session, Rezept) == 1
    assert [z.name for z in pruef_session.get(Rezept, bleibt.id).zutaten] == ["Kartoffeln"]


def test_loeschen_mit_unbekannter_id_liefert_false(repository):
    assert repository.loeschen(999) is False 


# ---- Isolation ----

def test_jeder_test_startet_mit_leerer_datenbank(repository):
    assert repository.alle() == []
