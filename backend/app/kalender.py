from datetime import UTC, date, datetime
from typing import Protocol


class KalenderDienstFehler(Exception):
    """Der Dienst antwortet nicht innerhalb von 2 Sekunden oder meldet einen Fehler."""


class KalenderDienst(Protocol):
    def aktuelles_datum(self) -> str:
        """Liefert das heutige Datum im Format "2026-07-15"."""


def saison_aus_datum(datum: date) -> str:
    """FR-11: Dezember bis Februar Winter, März bis Mai Frühling, usw."""
    return {
        12: "Winter",
        1: "Winter",
        2: "Winter",
        3: "Frühling",
        4: "Frühling",
        5: "Frühling",
        6: "Sommer",
        7: "Sommer",
        8: "Sommer",
        9: "Herbst",
        10: "Herbst",
        11: "Herbst",
    }[datum.month]

class MockKalenderDienst:
    """Liefert ein festes Datum (Standard: heute) oder simuliert einen Ausfall (FR-13, NFR-02)."""

    def __init__(self, datum: str | None = None, ausfall: bool = False):
        self._datum = datum
        self._ausfall = ausfall 


    def aktuelles_datum(self) -> str:
        if self._ausfall:
            raise KalenderDienstFehler("Kalender-Dienst ist nicht erreichbar (simuliert)")
        return self._datum or datetime.now(UTC).date().isoformat()