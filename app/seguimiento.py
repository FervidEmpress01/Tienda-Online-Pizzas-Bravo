"""HU-02: Seguimiento en tiempo real del pedido. (pendiente de implementar)"""

from __future__ import annotations


class TransicionInvalida(Exception):
    """Se intento un cambio de estado que el flujo del pedido no permite."""


class PedidoNoEncontrado(Exception):
    """No existe un pedido con ese identificador."""


class ServicioSeguimiento:
    def __init__(self, repositorio, reloj=None) -> None:
        raise NotImplementedError("HU-02 pendiente")
