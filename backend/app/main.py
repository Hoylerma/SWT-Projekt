"""Startpunkt: verbindet die Schichten (Tabellen anlegen, Router einbinden)."""


from collections.abc import Iterator

from fastapi import FastAPI
from sqlalchemy.orm import Session 

from .api import fehler, health, rezepte
from .config import kalender_ausfall
from .database import engine
from .kalender import MockKalenderDienst
from .models import Base
from .repository import SqlRezeptRepository
from .rezept_service import RezeptService

Base.metadata.create_all(engine)


def _service_je_anfrage() -> Iterator[RezeptService]:
    with Session(engine) as session:
        yield RezeptService(
            SqlRezeptRepository(session), MockKalenderDienst(ausfall=kalender_ausfall())
        )

app = FastAPI(title="WG Cook")
app.dependency_overrides[rezepte.get_service] = _service_je_anfrage
fehler.registriere_fehlerbehandlung(app)
app.include_router(health.router)
app.include_router(rezepte.router)

