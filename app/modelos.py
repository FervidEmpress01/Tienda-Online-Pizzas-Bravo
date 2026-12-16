"""Modelo de dominio compartido para el seguimiento (HU-02) y la entrega (HU-04)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class EstadoPedido(str, Enum):
    """Estados internos del pedido.

    El cliente (HU-02) sólo ve 4 hitos: EN_PREPARACION, EN_HORNO, EN_CAMINO y
    ENTREGADO. LISTO_PARA_ENTREGA es un estado operativo que produce la cocina
    (HU-03) y que consume el repartidor (HU-04); para el cliente se muestra
    todavía dentro del hito "En horno".
    """

    EN_PREPARACION = "EN_PREPARACION"
    EN_HORNO = "EN_HORNO"
    LISTO_PARA_ENTREGA = "LISTO_PARA_ENTREGA"
    EN_CAMINO = "EN_CAMINO"
    ENTREGADO = "ENTREGADO"


class MetodoPago(str, Enum):
    EN_LINEA = "EN_LINEA"
    CONTRA_ENTREGA = "CONTRA_ENTREGA"


@dataclass
class Cliente:
    nombre: str
    telefono: str
    direccion: str


@dataclass
class Pedido:
    id: str
    cliente: Cliente
    descripcion: str
    total: float
    metodo_pago: MetodoPago
    creado_en: datetime
    estado: EstadoPedido = EstadoPedido.EN_PREPARACION
    paga_con: float | None = None
    repartidor_id: str | None = None
    entregado_en: datetime | None = None
    cerrado: bool = False
    historial: list[tuple[EstadoPedido, datetime]] = field(default_factory=list)
