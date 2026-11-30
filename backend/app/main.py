"""Startpunkt: verbindet die Schichten (Tabellen anlegen, Router einbinden)."""

from fastapi import FastAPI

from .api import health
from .database import engine
from .models import Base

Base.metadata.create_all(engine)

app = FastAPI(title="WG Cook")
app.include_router(health.router)
