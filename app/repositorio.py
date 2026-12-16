"""Repositorio en memoria. Se cambia por una base de datos más adelante."""

from __future__ import annotations

from .modelos import Pedido


class RepositorioPedidos:
    def __init__(self) -> None:
        self._pedidos: dict[str, Pedido] = {}

    def guardar(self, pedido: Pedido) -> Pedido:
        self._pedidos[pedido.id] = pedido
        return pedido

    def obtener(self, pedido_id: str) -> Pedido | None:
        return self._pedidos.get(pedido_id)

    def listar(self) -> list[Pedido]:
        return list(self._pedidos.values())

    def limpiar(self) -> None:
        self._pedidos.clear()
