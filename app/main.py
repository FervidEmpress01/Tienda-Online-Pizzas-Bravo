"""
Aplicación web FastAPI para la Tienda Online de Pizzas (HU-01).

FASE TDD RED:
- Sirve la interfaz HTML en `/` para visualizar el armador de pizzas.
- Los endpoints de negocio (`/api/catalogo`, `/api/calcular-precio`, `/api/carrito`)
  devuelven respuestas stub (501 Not Implemented) para mantener las pruebas en RED.
"""

from __future__ import annotations

from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from app.pizza_service import PizzaService

BASE_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(title="Tienda Online de Pizzas - HU-01")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

pizza_service = PizzaService()


class PizzaRequest(BaseModel):
    tamano: Optional[str] = None
    masa: Optional[str] = None
    ingredientes: List[str] = Field(default_factory=list)


@app.get("/", response_class=HTMLResponse)
async def mostrar_armador(request: Request) -> HTMLResponse:
    """Renderiza la interfaz HTML de personalización de pizza (HU-01)."""
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "tamanos": pizza_service.obtener_tamanos(),
            "masas": pizza_service.obtener_masas(),
            "ingredientes": pizza_service.obtener_ingredientes(),
            "carrito": pizza_service.obtener_carrito(),
        },
    )


@app.get("/api/catalogo")
async def api_catalogo() -> JSONResponse:
    """Retorna tamaños, masas e ingredientes disponibles. (TDD RED stub)"""
    return JSONResponse(
        status_code=501,
        content={"detail": "TDD RED: endpoint /api/catalogo pendiente de implementar."},
    )


@app.post("/api/calcular-precio")
async def api_calcular_precio(payload: PizzaRequest) -> JSONResponse:
    """Calcula el precio en tiempo real de la pizza armada. (TDD RED stub)"""
    return JSONResponse(
        status_code=501,
        content={
            "detail": "TDD RED: endpoint /api/calcular-precio pendiente de implementar."
        },
    )


@app.post("/api/carrito")
async def api_agregar_al_carrito(payload: PizzaRequest) -> JSONResponse:
    """Valida tamaño/masa y añade la pizza al carrito. (TDD RED stub)"""
    return JSONResponse(
        status_code=501,
        content={"detail": "TDD RED: endpoint /api/carrito pendiente de implementar."},
    )


@app.get("/api/carrito")
async def api_obtener_carrito() -> JSONResponse:
    """Retorna el contenido actual del carrito. (TDD RED stub)"""
    return JSONResponse(
        status_code=501,
        content={"detail": "TDD RED: endpoint /api/carrito pendiente de implementar."},
    )
