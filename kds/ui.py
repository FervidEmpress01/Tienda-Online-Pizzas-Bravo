import random
import tkinter as tk
from datetime import datetime
from itertools import count

from kds.kitchen_queue import KitchenQueue
from kds.models import Order, OrderItem, OrderStatus
from kds.order_card import build_order_card

SAMPLES = [
    (OrderItem("Pepperoni", 2, extras=("extra queso",), instructions=("sin cebolla",)),),
    (OrderItem("Margarita", 1), OrderItem("Hawaiana", 1, instructions=("sin piña",))),
    (OrderItem("Cuatro Quesos", 1, extras=("borde de queso", "aceitunas")),),
    (OrderItem("Vegetariana", 3, instructions=("sin champiñones", "masa delgada")),),
]


class KdsApp:
    """Actúa también como AlertNotifier y DispatchNotifier."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self._ids = count(1)
        root.title("KDS - Cocina Pizzería")
        root.geometry("560x680")

        self.banner = tk.Label(root, text="Sin pedidos nuevos", bg="#eeeeee",
                               font=("Arial", 14, "bold"), pady=10)
        self.banner.pack(fill="x")

        self.container = tk.Frame(root)
        self.container.pack(fill="both", expand=True, padx=8, pady=8)

        tk.Button(root, text="➕ Simular pedido nuevo",
                  command=self.simulate_order).pack(pady=4)
        self.dispatch_log = tk.Label(root, text="Despacho: —", anchor="w",
                                     fg="#2e7d32", font=("Arial", 10))
        self.dispatch_log.pack(fill="x", padx=8, pady=(0, 8))

        self.queue = KitchenQueue(alerts=self, dispatch=self)

    # --- puertos ---
    def alert_new_order(self, order: Order) -> None:
        self.root.bell()  # alerta sonora
        self.banner.config(text=f"🔔 NUEVO PEDIDO {order.id}", bg="#e53935", fg="white")
        self.root.after(2000, lambda: self.banner.config(
            text=f"{len(self.queue.get_pending())} pedido(s) en cola",
            bg="#eeeeee", fg="black"))

    def notify_order_ready(self, order_id: str) -> None:
        self.dispatch_log.config(text=f"Despacho notificado: {order_id} listo para entrega")

    # --- acciones ---
    def simulate_order(self) -> None:
        order = Order(
            id=f"P-{next(self._ids)}",
            status=random.choice([OrderStatus.PAGADO, OrderStatus.CONFIRMADO]),
            received_at=datetime.now(),
            items=random.choice(SAMPLES),
        )
        self.queue.receive(order)
        self.render()

    def mark_ready(self, order_id: str) -> None:
        self.queue.mark_as_ready(order_id)
        self.render()

    # --- render ---
    def render(self) -> None:
        for w in self.container.winfo_children():
            w.destroy()

        for order in self.queue.get_pending():
            card = build_order_card(order)
            frame = tk.Frame(self.container, bd=2, relief="groove", padx=8, pady=6)
            frame.pack(fill="x", pady=4)

            tk.Label(frame, text=f"{card.order_id}  ·  {order.received_at:%H:%M:%S}",
                     font=("Arial", 12, "bold")).pack(anchor="w")

            for item in card.items:
                tk.Label(frame, text=f"{item.quantity} x {item.name}",
                         font=("Arial", 11)).pack(anchor="w")
                for h in item.highlights:
                    if h.type == "EXTRA":
                        text, bg, fg = f"   ＋ {h.text}", "#ffe0b2", "#e65100"
                    else:
                        text, bg, fg = f"   ⚠ {h.text.upper()}", "#ffcdd2", "#b71c1c"
                    tk.Label(frame, text=text, bg=bg, fg=fg,
                             font=("Arial", 10, "bold")).pack(anchor="w", padx=12)

            tk.Button(frame, text="✅ Listo para entrega", bg="#43a047", fg="white",
                      command=lambda oid=card.order_id: self.mark_ready(oid)
                      ).pack(anchor="e", pady=(6, 0))