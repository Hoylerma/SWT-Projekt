"""Lab 8: Mock-basierte Tests für den RezeptService.

Repository, Saison-Cache und Kalender-Dienst werden mit unittest.mock ersetzt.
Die Tests prüfen das Verhalten des Service bei einer vorgegebenen (gemockten) Antwort,
nicht den Inhalt einer echten Antwort des Kalender-Dienstes.

KI-generiert mit Claude Opus 5.5 (Anthropic).
"""

from datetime import UTC, datetime, timedelta
from unittest.mock import create_autospec

import pytest

from app.kalender import KalenderDienst, KalenderDienstFehler
from app.models import GespeicherteSaison, Rezept
from app.repository import RezeptRepository, SaisonCacheRepository
from app.rezept_service import (
    HINWEIS_OHNE_SAISON,
    MELDUNG_KEINE_TREFFER,
    EingabeFehler,
    RezeptEingabe,
    RezeptService,
    ZutatEingabe,
)

def test_kaputt():
    assert False

JETZT = datetime(2026, 12, 7, 10, 0, tzinfo=UTC)
WINTER_DATUM = "2026-12-07"


# ---------- Hilfsfunktionen und Fixtures ----------


def rezept(name: str, saison: str, *zutaten: str) -> Rezept:
    r = Rezept(name=name, portionen=2, saison=saison)
    for z in zutaten:
        r.add_zutat(z, 1, "Stück")
    return r


@pytest.fixture
def repository():
    repo = create_autospec(RezeptRepository, instance=True)
    repo.speichern.side_effect = lambda r: r  # gibt das übergebene Rezept zurück
    return repo


@pytest.fixture
def kalender():
    return create_autospec(KalenderDienst, instance=True)


@pytest.fixture
def saison_cache():
    cache = create_autospec(SaisonCacheRepository, instance=True)
    cache.lesen.return_value = None  # Standard: noch nichts zwischengespeichert
    return cache


@pytest.fixture
def service(repository, kalender, saison_cache):
    return RezeptService(repository, kalender, saison_cache, uhr=lambda: JETZT)


@pytest.fixture
def zwei_gleich_gute_treffer(repository):
    """Beide Rezepte enthalten nur Tomate → gleiche Abdeckung (1 von 1).
    Alphabetisch käme "Auflauf" zuerst, nur die Saison kann die Reihenfolge umdrehen."""
    sommer = rezept("Auflauf", "Sommer", "Tomate")
    winter = rezept("Bohneneintopf", "Winter", "Tomate")
    repository.alle.return_value = [sommer, winter]
    return sommer, winter


# ---------- 1. Rezept anlegen (Create) ----------


def test_rezept_anlegen_speichert_rezept_mit_zutaten(service, repository, kalender, saison_cache):
    eingabe = RezeptEingabe(
        name="  Tomatensalat ",
        portionen=2,
        saison="Sommer",
        zutaten=[ZutatEingabe("Tomate", 3, "Stück"), ZutatEingabe("Zwiebel", 1, "Stück")],
    )

    ergebnis = service.rezept_anlegen(eingabe)

    repository.speichern.assert_called_once()
    gespeichert = repository.speichern.call_args.args[0]
    assert isinstance(gespeichert, Rezept)
    assert gespeichert is ergebnis
    assert gespeichert.name == "Tomatensalat"  # Leerzeichen entfernt
    assert gespeichert.portionen == 2
    assert gespeichert.saison == "Sommer"
    assert [(z.name, z.menge, z.einheit) for z in gespeichert.zutaten] == [
        ("Tomate", 3, "Stück"),
        ("Zwiebel", 1, "Stück"),
    ]
    # Anlegen braucht den Kalender-Dienst nicht
    kalender.aktuelles_datum.assert_not_called()
    saison_cache.speichern.assert_not_called()


def test_rezept_ohne_saison_wird_als_ganzjaehrig_gespeichert(service, repository):
    service.rezept_anlegen(RezeptEingabe("Pasta", 2, None, [ZutatEingabe("Nudeln", 500, "g")]))

    assert repository.speichern.call_args.args[0].saison == "ganzjährig"


def test_ungueltiges_rezept_wird_nicht_gespeichert(service, repository):
    eingabe = RezeptEingabe("Pasta", 2, None, zutaten=[])  # FR-01: mindestens eine Zutat

    with pytest.raises(EingabeFehler, match="Mindestens eine Zutat"):
        service.rezept_anlegen(eingabe)

    repository.speichern.assert_not_called()


# ---------- 2. Rezepte suchen mit Kalender-Dienst (Erfolgsfall) ----------


def test_suche_fragt_kalender_und_speichert_saison(
    service, repository, kalender, saison_cache, zwei_gleich_gute_treffer
):
    sommer, winter = zwei_gleich_gute_treffer
    kalender.aktuelles_datum.return_value = WINTER_DATUM

    ergebnis = service.rezepte_suchen(["Tomate"])

    # Verhalten: Rezept der aktuellen Saison steht vor dem alphabetisch früheren
    assert [t.rezept for t in ergebnis.treffer] == [winter, sommer]
    assert ergebnis.hinweis is None

    # Interaktionen: Dienst genau einmal gefragt, Ergebnis zwischengespeichert (FR-12)
    kalender.aktuelles_datum.assert_called_once_with()
    saison_cache.lesen.assert_called_once_with()
    saison_cache.speichern.assert_called_once()
    eintrag = saison_cache.speichern.call_args.args[0]
    assert isinstance(eintrag, GespeicherteSaison)
    assert eintrag.saison == "Winter"
    assert eintrag.abgerufen_am == JETZT

    # Die Suche verändert den Rezeptbestand nicht
    repository.speichern.assert_not_called()


def test_gueltige_zwischengespeicherte_saison_ersetzt_den_dienstaufruf(
    service, kalender, saison_cache, zwei_gleich_gute_treffer
):
    sommer, winter = zwei_gleich_gute_treffer
    saison_cache.lesen.return_value = GespeicherteSaison(
        saison="Winter", abgerufen_am=JETZT - timedelta(hours=23, minutes=59)
    )

    ergebnis = service.rezepte_suchen(["Tomate"])

    assert [t.rezept for t in ergebnis.treffer] == [winter, sommer]
    kalender.aktuelles_datum.assert_not_called()
    saison_cache.speichern.assert_not_called()


@pytest.mark.usefixtures("zwei_gleich_gute_treffer")
def test_abgelaufene_saison_fuehrt_zu_neuem_dienstaufruf(service, kalender, saison_cache):
    saison_cache.lesen.return_value = GespeicherteSaison(
        saison="Sommer", abgerufen_am=JETZT - timedelta(hours=24)
    )
    kalender.aktuelles_datum.return_value = WINTER_DATUM

    service.rezepte_suchen(["Tomate"])

    kalender.aktuelles_datum.assert_called_once_with()
    saison_cache.speichern.assert_called_once()
    assert saison_cache.speichern.call_args.args[0].saison == "Winter"


# ---------- 3. Ausfall des Kalender-Dienstes (Fallback, FR-13) ----------

AUSFAELLE = [
    pytest.param("side_effect", KalenderDienstFehler("Timeout"), id="timeout"),
    pytest.param("side_effect", KalenderDienstFehler("Fehler"), id="dienst-meldet-fehler"),
    pytest.param("side_effect", TimeoutError(), id="timeout-error"),
    pytest.param("side_effect", ConnectionError(), id="keine-verbindung"),
    pytest.param("return_value", "kein Datum", id="ungueltige-antwort"),
    pytest.param("return_value", None, id="leere-antwort"),
]


@pytest.mark.parametrize(("art", "wert"), AUSFAELLE)
# Fixtures werden in pytest als Parameter übergeben, daher viele Argumente
# pylint: disable-next=too-many-arguments,too-many-positional-arguments
def test_ausfall_des_dienstes_liefert_treffer_ohne_saison(
    service, repository, kalender, saison_cache, zwei_gleich_gute_treffer, art, wert
):
    sommer, winter = zwei_gleich_gute_treffer
    setattr(kalender.aktuelles_datum, art, wert)

    ergebnis = service.rezepte_suchen(["Tomate"])  # darf keine Exception werfen

    # Verhalten: Suche läuft weiter, nur alphabetisch, mit sichtbarem Hinweis
    assert [t.rezept for t in ergebnis.treffer] == [sommer, winter]
    assert ergebnis.hinweis == HINWEIS_OHNE_SAISON

    # Interaktionen: Dienst wurde gefragt, aber nichts wurde gespeichert
    kalender.aktuelles_datum.assert_called_once_with()
    saison_cache.speichern.assert_not_called()
    repository.speichern.assert_not_called()


def test_bei_ausfall_wird_abgelaufene_saison_nicht_weiterverwendet(
    service, kalender, saison_cache, zwei_gleich_gute_treffer
):
    sommer, winter = zwei_gleich_gute_treffer
    saison_cache.lesen.return_value = GespeicherteSaison(
        saison="Winter", abgerufen_am=JETZT - timedelta(days=3)
    )
    kalender.aktuelles_datum.side_effect = KalenderDienstFehler("Timeout")

    ergebnis = service.rezepte_suchen(["Tomate"])

    assert [t.rezept for t in ergebnis.treffer] == [sommer, winter]
    assert ergebnis.hinweis == HINWEIS_OHNE_SAISON
    saison_cache.speichern.assert_not_called()


# ---------- 4. Fälle, in denen der Dienst gar nicht gebraucht wird ----------


def test_ohne_treffer_wird_der_dienst_nicht_gefragt(service, repository, kalender, saison_cache):
    repository.alle.return_value = [rezept("Pasta", "ganzjährig", "Nudeln")]

    ergebnis = service.rezepte_suchen(["Tomate"])

    assert ergebnis.treffer == ()
    assert ergebnis.meldung == MELDUNG_KEINE_TREFFER
    kalender.aktuelles_datum.assert_not_called()
    saison_cache.lesen.assert_not_called()


def test_leere_auswahl_wird_abgelehnt_ohne_zugriffe(service, repository, kalender):
    with pytest.raises(EingabeFehler):
        service.rezepte_suchen(["", "   "])

    repository.alle.assert_not_called()
    kalender.aktuelles_datum.assert_not_called()