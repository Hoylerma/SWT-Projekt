"""KI-generiert mit Claude Sonnet 5.5 (Anthropic)"""


from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status 
from pydantic import BaseModel, ConfigDict, Field 


from app.rezept_service import RezeptEingabe, RezeptService, Suchergebnis, ZutatEingabe

router = APIRouter(prefix="/api/v1", tags=["Rezepte"])


def get_service() -> RezeptService:
    """Platzhalter: app.main ersetzt ihn über dependency_overrides durch den echten Service."""
    raise NotImplementedError("Service ist nicht verdrahtet")



ServiceDep = Annotated[RezeptService, Depends(get_service)]


# ---- Request- und Response-Modelle ----

class ZutatIn(BaseModel):
    name: str
    menge: float
    einheit: str


class RezeptIn(BaseModel):
    name: str
    portionen: int
    saison: str | None = None
    zutaten: list[ZutatIn] = Field(default_factory=list)

class ZutatOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    menge: float
    einheit: str

class RezeptOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    portionen: int
    saison: str
    zutaten: list[ZutatOut]


class TrefferOut(BaseModel):
    rezept_id: int
    name: str
    saison: str
    abgedeckt: int 
    gesamt: int 
    abdeckung: str # FR-10, z.B. "3 von 5"
    vollstaendig: bool
    fehlende_zutaten: list[str]


class SuchergebnisOut(BaseModel):
    treffer: list[TrefferOut]
    meldung: str | None = None
    hinweis: str | None = None # FR-13: Saison nicht verfügbar


class SaisonOut(BaseModel):
    saison: str


def _suchergebnis_out(ergebnis: Suchergebnis) -> SuchergebnisOut:
    return SuchergebnisOut(
        treffer=[
            TrefferOut(
                rezept_id=t.rezept.id,
                name=t.rezept.name,
                saison=t.rezept.saison,
                abgedeckt=t.abgedeckt,
                gesamt=t.gesamt,
                abdeckung=t.abdeckung_text,
                vollstaendig=t.kennzeichnung is not None,
                fehlende_zutaten=list(t.fehlende_zutaten),
            )
            for t in ergebnis.treffer
        ],
        meldung=ergebnis.meldung,
        hinweis=ergebnis.hinweis,
    )


# ---- Rezepte ----

@router.post("/rezepte", status_code=status.HTTP_201_CREATED, response_model=RezeptOut)
def rezept_anlegen(daten: RezeptIn, service: ServiceDep):
    """Rezept mit Zutaten anlegen (FR-01, FR-02). 422 bei ungültiger Eingabe (FR-14)."""
    eingabe = RezeptEingabe(
        name=daten.name,
        portionen=daten.portionen, 
        saison=daten.saison,
        zutaten=[ZutatEingabe(z.name, z.menge, z.einheit) for z in daten.zutaten],
    )
    return RezeptOut.model_validate(service.rezept_anlegen(eingabe))



@router.get("/rezepte", response_model=list[RezeptOut])
def rezepte_auflisten(service: ServiceDep):
    """Alle Rezepte, alphabetisch nach Name (FR-03)."""
    return [RezeptOut.model_validate(r) for r in service.rezepte_auflisten()]


@router.get("/rezepte/suche", response_model=SuchergebnisOut)
def rezepte_suchen(service: ServiceDep, zutaten: Annotated[list[str] | None, Query()] = None):
    """Rezepte zu den vorhandenen Zutaten finden (FR-08 bis FR-10).
    
    Fällt der Kalender-Dienst aus, kommt trotzdem 200 mit einem Hinweis und ohne 
    Saison-Sortierung (FR-13). Ohne Zutat kommt 422 (FR-14).
    """
    return _suchergebnis_out(service.rezepte_suchen(zutaten or []))


@router.get("/rezepte/{rezept_id}", response_model=RezeptOut)
def rezept_oeffnen(rezept_id: int, service: ServiceDep):
    """Ein Rezept mit allen Zutaten (FR-04). 404, wenn es nicht existiert."""
    return RezeptOut.model_validate(service.rezept_oeffnen(rezept_id))


@router.delete("/rezepte/{rezept_id}", status_code=status.HTTP_204_NO_CONTENT)
def rezept_loeschen(rezept_id: int, service: ServiceDep):
    """Rezept samt Zutaten löschen (FR-06). 404, wenn es nicht existiert."""
    service.rezept_loeschen(rezept_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---- Zutaten (Kind-Entität) ----

@router.post(
    "/rezepte/{rezept_id}/zutaten", status_code=status.HTTP_201_CREATED, response_model=ZutatOut
)
def zutat_hinzufuegen(rezept_id: int, daten: ZutatIn, service: ServiceDep):
    """Zutatenzeile an ein Rezept anhängen (FR-02, FR-05). 404 oder 422 bei Fehlern."""
    eingabe = ZutatEingabe(daten.name, daten.menge, daten.einheit)
    return ZutatOut.model_validate(service.zutat_hinzufuegen(rezept_id, eingabe))


@router.get("/rezepte/{rezept_id}/zutaten", response_model=list[ZutatOut])
def zutaten_auflisten(rezept_id: int, service: ServiceDep):
    """Alle Zutatenzeilen eines Rezepts (FR-04). 404, wenn das Rezept nicht existiert."""
    return [ZutatOut.model_validate(z) for z in service.zutaten_auflisten(rezept_id)]


# ---- Mockbare externe Abhängigkeit: Kalender-Dienst ----

@router.get("/saison", response_model=SaisonOut)
def aktuelle_saison(service: ServiceDep):
    """Fragt den Kalender-Dienst nach der aktuellen Saison (FR-11, FR-12).
    
    503, wenn der Dienst nicht erreichbar ist oder ungültig antwortet.
    """

    return SaisonOut(saison=service.saison_ermitteln())