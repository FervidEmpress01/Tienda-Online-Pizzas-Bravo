from datetime import datetime
from unittest.mock import Mock

import pytest

from kds.kitchen_queue import KitchenQueue, OrderNotFoundError
from kds.models import Order, OrderItem, OrderStatus


def make_order(id="P-1", status=OrderStatus.PAGADO, at="2026-12-16T12:00:00"):
    return Order(
        id=id,
        status=status,
        received_at=datetime.fromisoformat(at),
        items=(OrderItem("Margarita", 1),),
    )


@pytest.fixture
def alerts():
    return Mock()


@pytest.fixture
def dispatch():
    return Mock()


@pytest.fixture
def queue(alerts, dispatch):
    return KitchenQueue(alerts, dispatch)


# ---------- CA1 ----------
def test_muestra_pedido_pagado(queue):
    queue.receive(make_order(status=OrderStatus.PAGADO))
    assert len(queue.get_pending()) == 1


def test_muestra_pedido_confirmado(queue):
    queue.receive(make_order(status=OrderStatus.CONFIRMADO))
    assert len(queue.get_pending()) == 1


def test_ignora_pedido_pendiente_de_pago(queue, alerts):
    queue.receive(make_order(status=OrderStatus.PENDIENTE))
    assert queue.get_pending() == []
    alerts.alert_new_order.assert_not_called()


def test_dispara_alerta_al_recibir_pedido_valido(queue, alerts):
    order = make_order()
    queue.receive(order)
    alerts.alert_new_order.assert_called_once_with(order)


def test_ordena_por_hora_de_llegada(queue):
    queue.receive(make_order("P-2", at="2026-12-16T12:10:00"))
    queue.receive(make_order("P-1", at="2026-12-16T12:00:00"))
    queue.receive(make_order("P-3", at="2026-12-16T12:20:00"))
    assert [o.id for o in queue.get_pending()] == ["P-1", "P-2", "P-3"]


def test_no_duplica_pedido_ya_en_cola(queue, alerts):
    queue.receive(make_order("P-1"))
    queue.receive(make_order("P-1"))
    assert len(queue.get_pending()) == 1
    assert alerts.alert_new_order.call_count == 1