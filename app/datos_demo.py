"""Pedidos de ejemplo para poder abrir la app sin base de datos todavia."""

from __future__ import annotations

from datetime import datetime, timedelta

from .modelos import Cliente, EstadoPedido, MetodoPago, Pedido
from .repositorio import RepositorioPedidos


def sembrar(repositorio: RepositorioPedidos) -> RepositorioPedidos:
    ahora = datetime.now()

    repositorio.guardar(
        Pedido(
            id="PED-001",
            cliente=Cliente("Nathaly Bravo", "0991234567",
                            "Av. Amazonas N34-120 y Atahualpa, Quito"),
            descripcion="1 pizza familiar, masa delgada, extra queso, sin cebolla",
            total=18.50,
            metodo_pago=MetodoPago.EN_LINEA,
            creado_en=ahora - timedelta(minutes=8),
            estado=EstadoPedido.EN_PREPARACION,
        )
    )
    repositorio.guardar(
        Pedido(
            id="PED-002",
            cliente=Cliente("Mateo Molina", "0987654321",
                            "Calle Rocafuerte 412 y Bolivar, Quito"),
            descripcion="2 pizzas medianas tradicionales",
            total=24.00,
            metodo_pago=MetodoPago.CONTRA_ENTREGA,
            creado_en=ahora - timedelta(minutes=20),
            estado=EstadoPedido.LISTO_PARA_ENTREGA,
            paga_con=50.00,
        )
    )
    repositorio.guardar(
        Pedido(
            id="PED-003",
            cliente=Cliente("Francisco Ulloa", "0961122334",
                            "Av. 6 de Diciembre N28-19, Quito"),
            descripcion="1 pizza personal tradicional",
            total=7.25,
            metodo_pago=MetodoPago.CONTRA_ENTREGA,
            creado_en=ahora - timedelta(minutes=30),
            estado=EstadoPedido.LISTO_PARA_ENTREGA,
        )
    )
    return repositorio
