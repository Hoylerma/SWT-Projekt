"""Schnittstellen der Datenzugriffsschicht (NFR-05).

Die Regeln aus FR-01, FR-02 und FR-05 /Pflichtangaben, Längen, doppelte Zutaten, 
mindestens eine Zutat) prüft die Geschäftslogik. Ds Repository speichert nur.

Lab 8.3, KI-generiert mit Claude Sonnet 5.5 (Anthropic).
"""


from typing import Protocol

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import GespeicherteSaison, Rezept, Zutatenzeile



class RezeptRepository(Protocol):
    def speichern(self, rezept: Rezept) -> Rezept: ...
    def finden(self, rezept_id: int) -> Rezept | None: ...
    def alle(self) -> list[Rezept]: ...
    def nach_saison(self, saison: str) -> list[Rezept]: ...
    def zutat_hinzufuegen(self, rezept_id: int, zeile: Zutatenzeile) -> Zutatenzeile | None: ...
    def zutaten_von(self, rezept_id: int) -> list[Zutatenzeile]: ...
    def aktualisieren(
            self, 
            rezept_id: int, 
            *,
            name: str | None = None,
            portionen: int | None = None,
            saison: str | None = None,
    ) -> Rezept | None: ...
    def loeschen(self, rezept_id: int) -> bool: ...



class SaisonCacheRepository(Protocol):
    """FR-12: speichert die zuletzt vom Kalender-Dienst ermittelte Saison.

    Lab 8, KI-generiert mit Claude Opus 5.5 (Anthropic).
    """

    def lesen(self) -> GespeicherteSaison | None: ...
    def speichern(self, eintrag: GespeicherteSaison) -> GespeicherteSaison: ...


class SqlRezeptRepository:
    """Rezepte und Zutatenzeilen in einer relationen Datenbank.
    
    Jede Methode, die schreibt, schließt ihre Transaktion mit commit ab. Schlägt das fehl, 
    wird zurückgerollt und der Fehler weitergegeben, die Session bleibt benutzbar.
    """

    def __init__(self, session: Session):
        self._session = session 

    def _commit(self) -> None:
        try:
            self._session.commit()
        except Exception:
            self._session.rollback()
            raise 


    # ---- Anlegen und Lesen ----

    def speichern(self, rezept: Rezept) -> Rezept:
        """Legt ein neues Rezept samt Zutatenzeilen an (vergibt die ID)."""
        self._session.add(rezept)
        self._commit()
        return rezept

    def finden(self, rezept_id: Rezept) -> Rezept:
        return self._session.get(Rezept, rezept_id)

    def alle(self) -> list[Rezept]:
        return list(self._session.scalars(select(Rezept).order_by(Rezept.id)))

    def nach_saison(self, saison: str) -> list[Rezept]:
        """Abfrage nach dem natürlichen Schlüssel Saison (Grundlage für FR-09.)"""
        abfrage = select(Rezept).where(Rezept.saison == saison).order_by(Rezept.id)
        return list(self._session.scalars(abfrage))

    # ---- Kind-Entität Zutatenzeile ----

    def zutat_hinzufuegen(self, rezept_id: int, zeile: Zutatenzeile) -> Zutatenzeile | None:
        """Hängt eine Zutatenzeile an ein bestehendes Rezept. None, wenn es das Rezept nicht gibt."""
        rezept = self.finden(rezept_id)
        if rezept is None:
            return None
        rezept.zutaten.append(zeile)
        self._commit()
        return zeile 

    def zutaten_von(self, rezept_id: int) -> list[Zutatenzeile]:
        abfrage = (
            select(Zutatenzeile)
            .where(Zutatenzeile.rezept_id == rezept_id)
            .order_by(Zutatenzeile.id)
        )
        return list(self._session.scalars(abfrage))


    # ---- Ändern und Löschen ----

    def aktualisieren(
            self, 
            rezept_id: int, 
            *,
            name: str | None = None,
            portionen: int | None = None,
            saison: str | None = None,
    ) -> Rezept | None:
        """Ändert nur die übergebenen Felder. None, wenn es das Rezept nicht gibt."""
        rezept = self.finden(rezept_id)
        if rezept is None:
            return None 
        if name is not None:
            rezept.name = name 
        if portionen is not None:
            rezept.portionen = portionen 
        if saison is not None:
            rezept.saison = saison 
        self._commit()
        return rezept 

    def loeschen(self, rezept_id: int) -> bool:
        """Löscht das Rezept und alle seine Zutatenzeile (FR-06). False, wenn nicht vorhanden."""
        rezept = self.finden(rezept_id)
        if rezept is None:
            return False 
        self._session.delete(rezept)
        self._commit()
        return True
    
