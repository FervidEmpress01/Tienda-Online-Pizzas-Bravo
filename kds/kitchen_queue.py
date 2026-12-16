from dataclasses import replace

from kds.models import AlertNotifier, DispatchNotifier, Order, OrderStatus

ACCEPTED_STATUSES = {OrderStatus.PAGADO, OrderStatus.CONFIRMADO}


class OrderNotFoundError(Exception):
    pass


class KitchenQueue:
    def __init__(self, alerts: AlertNotifier, dispatch: DispatchNotifier):
        self._alerts = alerts
        self._dispatch = dispatch
        self._orders: dict[str, Order] = {}

    def receive(self, order: Order) -> None:
        if order.status not in ACCEPTED_STATUSES:
            return
        if order.id in self._orders:
            return
        self._orders[order.id] = order
        self._alerts.alert_new_order(order)

    def get_pending(self) -> list[Order]:
        return sorted(self._orders.values(), key=lambda o: o.received_at)

    def mark_as_ready(self, order_id: str) -> Order:
        order = self._orders.pop(order_id, None)
        if order is None:
            raise OrderNotFoundError(f"Pedido {order_id} no encontrado")
        ready = replace(order, status=OrderStatus.LISTO)
        self._dispatch.notify_order_ready(order_id)
        return ready