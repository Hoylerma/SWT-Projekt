"""Schnittstellen der Datenzugriffsschicht (NFR-05)."""

from typing import Protocol

from app.models import GespeicherteSaison, Rezept


class RezeptRepository(Protocol):
    def speichern(self, rezept: Rezept) -> Rezept: ...
    def finden(self, rezept_id: int) -> Rezept | None: ...
    def alle(self) -> list[Rezept]: ...


class SaisonCacheRepository(Protocol):
    """FR-12: speichert die zuletzt vom Kalender-Dienst ermittelte Saison.

    Lab 8, KI-generiert mit Claude Opus 5.5 (Anthropic).
    """

    def lesen(self) -> GespeicherteSaison | None: ...
    def speichern(self, eintrag: GespeicherteSaison) -> GespeicherteSaison: ...