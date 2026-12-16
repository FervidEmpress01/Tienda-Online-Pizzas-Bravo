"""
HU-01: Personalización y armado de pizza.

FASE TDD GREEN:
Implementación mínima y limpia para satisfacer todos los criterios de aceptación
y hacer pasar la suite completa de pruebas de HU-01.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


TAMANOS_CATALOGO: Dict[str, float] = {
    "Personal": 8.00,
    "Mediana": 12.00,
    "Familiar": 16.00,
}

MASAS_CATALOGO: Dict[str, float] = {
    "Tradicional": 0.00,
    "Delgada": 1.00,
}

INGREDIENTES_CATALOGO: Dict[str, float] = {
    "Pepperoni": 2.00,
    "Champiñones": 1.50,
    "Queso Extra": 1.75,
    "Jamón": 1.80,
    "Aceitunas": 1.25,
    "Piña": 1.50,
    "Tocineta": 2.25,
}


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
        """Retorna el catálogo de tamaños disponibles y su precio base."""
        return dict(TAMANOS_CATALOGO)

    def obtener_masas(self) -> Dict[str, float]:
        """Retorna el catálogo de tipos de masa disponibles y su costo adicional."""
        return dict(MASAS_CATALOGO)

    def obtener_ingredientes(self) -> Dict[str, float]:
        """Retorna el catálogo de ingredientes extra y su precio unitario."""
        return dict(INGREDIENTES_CATALOGO)

    def calcular_precio(
        self,
        tamano: Optional[str],
        masa: Optional[str],
        ingredientes: Optional[List[str]] = None,
    ) -> float:
        """Calcula el precio total según tamaño, masa e ingredientes adicionales."""
        total = 0.0

        if tamano and tamano in TAMANOS_CATALOGO:
            total += TAMANOS_CATALOGO[tamano]

        if masa and masa in MASAS_CATALOGO:
            total += MASAS_CATALOGO[masa]

        for ingrediente in ingredientes or []:
            if ingrediente in INGREDIENTES_CATALOGO:
                total += INGREDIENTES_CATALOGO[ingrediente]

        return round(total, 2)

    def agregar_al_carrito(
        self,
        tamano: Optional[str],
        masa: Optional[str],
        ingredientes: Optional[List[str]] = None,
    ) -> PizzaPersonalizada:
        """Valida tamaño y masa y agrega la pizza personalizada al carrito."""
        if not tamano or tamano not in TAMANOS_CATALOGO:
            raise ValueError("Debes seleccionar un tamaño válido (Personal, Mediana o Familiar).")

        if not masa or masa not in MASAS_CATALOGO:
            raise ValueError("Debes seleccionar un tipo de masa válido (Tradicional o Delgada).")

        ingredientes_seleccionados = list(ingredientes or [])
        for ingrediente in ingredientes_seleccionados:
            if ingrediente not in INGREDIENTES_CATALOGO:
                raise ValueError(f"Ingrediente no válido: {ingrediente}")

        precio_total = self.calcular_precio(tamano, masa, ingredientes_seleccionados)
        pizza = PizzaPersonalizada(
            tamano=tamano,
            masa=masa,
            ingredientes=ingredientes_seleccionados,
            precio_total=precio_total,
        )
        self._carrito.append(pizza)
        return pizza

    def obtener_carrito(self) -> List[PizzaPersonalizada]:
        """Retorna las pizzas actualmente agregadas al carrito."""
        return list(self._carrito)

    def limpiar_carrito(self) -> None:
        """Vacía el carrito actual."""
        self._carrito.clear()
