"""HU-04: Asignacion y ruta de entrega. (pendiente de implementar)"""

from __future__ import annotations


class PedidoNoDisponible(Exception):
    """El repartidor intento tomar o cerrar un pedido que no le corresponde."""


class ServicioEntrega:
    def __init__(self, repositorio, reloj=None) -> None:
        raise NotImplementedError("HU-04 pendiente")
