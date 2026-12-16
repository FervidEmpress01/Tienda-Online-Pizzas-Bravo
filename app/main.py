"""
Aplicación web FastAPI para la Tienda Online de Pizzas (HU-01).

FASE TDD GREEN:
- Sirve la interfaz HTML en `/` con tamaños, masas e ingredientes desde PizzaService.
- Expone los endpoints REST funcionales para catálogo, cálculo en tiempo real y carrito.
"""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from app.pizza_service import PizzaService

BASE_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(title="Tienda Online de Pizzas")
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
    """Retorna tamaños, masas e ingredientes disponibles."""
    return JSONResponse(
        status_code=200,
        content={
            "tamanos": pizza_service.obtener_tamanos(),
            "masas": pizza_service.obtener_masas(),
            "ingredientes": pizza_service.obtener_ingredientes(),
        },
    )


@app.post("/api/calcular-precio")
async def api_calcular_precio(payload: PizzaRequest) -> JSONResponse:
    """Calcula el precio en tiempo real de la pizza armada."""
    precio_total = pizza_service.calcular_precio(
        tamano=payload.tamano,
        masa=payload.masa,
        ingredientes=payload.ingredientes,
    )
    return JSONResponse(
        status_code=200,
        content={"precio_total": precio_total},
    )


@app.post("/api/carrito")
async def api_agregar_al_carrito(payload: PizzaRequest) -> JSONResponse:
    """Valida tamaño/masa y añade la pizza al carrito."""
    try:
        item = pizza_service.agregar_al_carrito(
            tamano=payload.tamano,
            masa=payload.masa,
            ingredientes=payload.ingredientes,
        )
    except ValueError as exc:
        return JSONResponse(
            status_code=400,
            content={"detail": str(exc)},
        )

    carrito = [asdict(pizza) for pizza in pizza_service.obtener_carrito()]
    return JSONResponse(
        status_code=201,
        content={
            "item": asdict(item),
            "carrito": carrito,
        },
    )


@app.get("/api/carrito")
async def api_obtener_carrito() -> JSONResponse:
    """Retorna el contenido actual del carrito."""
    carrito = [asdict(pizza) for pizza in pizza_service.obtener_carrito()]
    return JSONResponse(
        status_code=200,
        content={"carrito": carrito},
    )
