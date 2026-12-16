from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Protocol


class OrderStatus(str, Enum):
    PENDIENTE = "PENDIENTE"
    PAGADO = "PAGADO"
    CONFIRMADO = "CONFIRMADO"
    LISTO = "LISTO"


@dataclass(frozen=True)
class OrderItem:
    name: str
    quantity: int = 1
    extras: tuple[str, ...] = ()
    instructions: tuple[str, ...] = ()


@dataclass(frozen=True)
class Order:
    id: str
    status: OrderStatus
    received_at: datetime
    items: tuple[OrderItem, ...] = field(default_factory=tuple)


class AlertNotifier(Protocol):
    def alert_new_order(self, order: Order) -> None: ...


class DispatchNotifier(Protocol):
    def notify_order_ready(self, order_id: str) -> None: ...