from dataclasses import dataclass

from kds.models import Order


@dataclass(frozen=True)
class Highlight:
    type: str   # "EXTRA" | "INSTRUCTION"
    text: str


@dataclass(frozen=True)
class CardItem:
    name: str
    quantity: int
    highlights: list[Highlight]


@dataclass(frozen=True)
class OrderCard:
    order_id: str
    has_customizations: bool
    items: list[CardItem]


def build_order_card(order: Order) -> OrderCard:
    items = [
        CardItem(
            name=item.name,
            quantity=item.quantity,
            highlights=[Highlight("EXTRA", e) for e in item.extras]
            + [Highlight("INSTRUCTION", i) for i in item.instructions],
        )
        for item in order.items
    ]
    return OrderCard(
        order_id=order.id,
        has_customizations=any(i.highlights for i in items),
        items=items,
    )