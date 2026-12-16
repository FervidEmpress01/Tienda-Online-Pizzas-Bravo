"""
HU-01: Personalización y armado de pizza.

FASE TDD RED:
Este módulo define el contrato (clases y métodos) para la personalización de pizzas
y el carrito, con implementaciones stub que deliberadamente NO cumplen todavía los
criterios de aceptación para que la suite de pruebas falle en rojo (RED).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class PizzaPersonalizada:
    """Representa una pizza armada por el cliente."""

    tamano: str
    masa: str
    ingredientes: List[str] = field(default_factory=list)
    precio_total: float = 0.0


class PizzaService:
    """Servicio de dominio para HU-01: Personalización y armado de pizza."""

    def __init__(self) -> None:
        self._carrito: List[PizzaPersonalizada] = []

    def obtener_tamanos(self) -> Dict[str, float]:
        """Retorna el catálogo de tamaños disponibles y su precio base.

        TDD RED: Retorna vacío hasta la fase GREEN.
        """
        return {}

    def obtener_masas(self) -> Dict[str, float]:
        """Retorna el catálogo de tipos de masa disponibles y su costo adicional.

        TDD RED: Retorna vacío hasta la fase GREEN.
        """
        return {}

    def obtener_ingredientes(self) -> Dict[str, float]:
        """Retorna el catálogo de ingredientes extra y su precio unitario.

        TDD RED: Retorna vacío hasta la fase GREEN.
        """
        return {}

    def calcular_precio(
        self,
        tamano: Optional[str],
        masa: Optional[str],
        ingredientes: Optional[List[str]] = None,
    ) -> float:
        """Calcula el precio total según tamaño, masa e ingredientes adicionales.

        TDD RED: Retorna 0.0 hasta la fase GREEN.
        """
        return 0.0

    def agregar_al_carrito(
        self,
        tamano: Optional[str],
        masa: Optional[str],
        ingredientes: Optional[List[str]] = None,
    ) -> PizzaPersonalizada:
        """Valida tamaño y masa y agrega la pizza personalizada al carrito.

        Debe lanzar ValueError si falta el tamaño, falta la masa o no son válidos.

        TDD RED: Stub sin validación ni persistencia en carrito.
        """
        return PizzaPersonalizada(
            tamano=tamano or "",
            masa=masa or "",
            ingredientes=list(ingredientes or []),
            precio_total=0.0,
        )

    def obtener_carrito(self) -> List[PizzaPersonalizada]:
        """Retorna las pizzas actualmente agregadas al carrito."""
        return list(self._carrito)

    def limpiar_carrito(self) -> None:
        """Vacía el carrito actual."""
        self._carrito.clear()
