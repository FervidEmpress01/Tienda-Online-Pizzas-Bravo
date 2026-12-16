"""Fixtures compartidas por las pruebas de HU-02 y HU-04."""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.modelos import Cliente, EstadoPedido, MetodoPago, Pedido  # noqa: E402
from app.repositorio import RepositorioPedidos  # noqa: E402

AHORA = datetime(2026, 12, 16, 19, 0, 0)


@pytest.fixture
def reloj():
    """Reloj fijo para que las horas estimadas sean comprobables."""
    return lambda: AHORA


@pytest.fixture
def repositorio():
    return RepositorioPedidos()


@pytest.fixture
def cliente():
    return Cliente(
        nombre="Nathaly Bravo",
        telefono="0991234567",
        direccion="Av. Amazonas N34-120 y Atahualpa, Quito",
    )


@pytest.fixture
def pedido(repositorio, cliente):
    return repositorio.guardar(
        Pedido(
            id="PED-001",
            cliente=cliente,
            descripcion="1 pizza familiar, masa delgada, extra queso",
            total=18.50,
            metodo_pago=MetodoPago.EN_LINEA,
            creado_en=AHORA,
            estado=EstadoPedido.EN_PREPARACION,
        )
    )


@pytest.fixture
def pedido_contra_entrega(repositorio, cliente):
    return repositorio.guardar(
        Pedido(
            id="PED-002",
            cliente=cliente,
            descripcion="2 pizzas medianas tradicionales",
            total=24.00,
            metodo_pago=MetodoPago.CONTRA_ENTREGA,
            creado_en=AHORA,
            estado=EstadoPedido.EN_PREPARACION,
            paga_con=50.00,
        )
    )
