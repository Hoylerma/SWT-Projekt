"KI-generiert mit Claude Sonnet 5.5 (Anthropic)"

from fastapi import FastAPI, Request 
from fastapi.responses import JSONResponse

from app.rezept_service import EingabeFehler, KalenderNichtVerfuegbar, RezeptNichtGefunden




def registriere_fehlerbehandlung(app: FastAPI) -> None:
    @app.exception_handler(EingabeFehler)
    async def _ungueltige_eingabe(_request: Request, fehler: EingabeFehler):
        return JSONResponse(status_code=422, content={"detail": str(fehler)})

    @app.exception_handler(RezeptNichtGefunden)
    async def _nicht_gefunden(_request: Request, fehler: RezeptNichtGefunden):
        return JSONResponse(status_code=404, content={"detail": str(fehler)})

    @app.exception_handler(KalenderNichtVerfuegbar)
    async def _kalender_ausgefallen(_request: Request, fehler: KalenderNichtVerfuegbar):
        return JSONResponse(status_code=503, content={"detail": str(fehler)})