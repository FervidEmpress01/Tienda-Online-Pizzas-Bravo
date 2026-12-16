from datetime import datetime

from kds.models import Order, OrderItem, OrderStatus
from kds.order_card import build_order_card

ORDER = Order(
    id="P-7",
    status=OrderStatus.PAGADO,
    received_at=datetime(2026, 12, 16, 12, 0),
    items=(
        OrderItem("Pepperoni", 2, extras=("extra queso",), instructions=("sin cebolla",)),
        OrderItem("Margarita", 1),
    ),
)


def test_incluye_id_nombre_y_cantidad():
    card = build_order_card(ORDER)
    assert card.order_id == "P-7"
    assert (card.items[0].name, card.items[0].quantity) == ("Pepperoni", 2)


def test_resalta_ingredientes_extra():
    card = build_order_card(ORDER)
    assert any(h.type == "EXTRA" and h.text == "extra queso" for h in card.items[0].highlights)


def test_resalta_instrucciones_especiales():
    card = build_order_card(ORDER)
    assert any(h.type == "INSTRUCTION" and h.text == "sin cebolla" for h in card.items[0].highlights)


def test_pizza_sin_personalizacion_no_tiene_resaltados():
    assert build_order_card(ORDER).items[1].highlights == []


def test_marca_pedido_con_personalizacion():
    assert build_order_card(ORDER).has_customizations is True
    simple = Order("P-8", OrderStatus.PAGADO, datetime(2026, 12, 16), (OrderItem("Margarita"),))
    assert build_order_card(simple).has_customizations is False