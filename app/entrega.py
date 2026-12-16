"""HU-04: Asignacion y ruta de entrega.

Como repartidor, quiero ver los pedidos listos para despacho con la direccion
y el metodo de pago, para planificar mi ruta y saber si debo cobrar efectivo.
"""

from __future__ import annotations

from datetime import datetime
from urllib.parse import quote

from .modelos import EstadoPedido, MetodoPago, Pedido
from .repositorio import RepositorioPedidos
from .seguimiento import PedidoNoEncontrado, ServicioSeguimiento


class PedidoNoDisponible(Exception):
    """El repartidor intento tomar o cerrar un pedido que no le corresponde."""


MAPA_GOOGLE = "https://www.google.com/maps/search/?api=1&query={direccion}"
MAPA_WAZE = "https://waze.com/ul?q={direccion}&navigate=yes"


class ServicioEntrega:
    def __init__(self, repositorio: RepositorioPedidos, reloj=None) -> None:
        self.repositorio = repositorio
        self.reloj = reloj or datetime.now
        # Reutiliza las reglas de transicion de la HU-02: un solo sitio decide
        # como avanza un pedido.
        self.seguimiento = ServicioSeguimiento(repositorio, reloj=self.reloj)

    # -- consultas ---------------------------------------------------------

    def _buscar(self, pedido_id: str) -> Pedido:
        pedido = self.repositorio.obtener(pedido_id)
        if pedido is None:
            raise PedidoNoEncontrado(pedido_id)
        return pedido

    def pedidos_disponibles(self) -> list[dict]:
        """CA1: la bandeja solo muestra lo que la cocina marco como listo."""
        return [
            self.ficha(pedido.id)
            for pedido in self.repositorio.listar()
            if pedido.estado is EstadoPedido.LISTO_PARA_ENTREGA
        ]

    def mis_entregas(self, repartidor_id: str) -> list[dict]:
        """Lo que este repartidor ya tomo y aun no cierra."""
        return [
            self.ficha(pedido.id)
            for pedido in self.repositorio.listar()
            if pedido.repartidor_id == repartidor_id
            and pedido.estado is EstadoPedido.EN_CAMINO
        ]

    def ficha(self, pedido_id: str) -> dict:
        """CA2 + CA3: direccion, contacto y cuanto hay que cobrar."""
        pedido = self._buscar(pedido_id)
        direccion = quote(pedido.cliente.direccion)

        contra_entrega = pedido.metodo_pago is MetodoPago.CONTRA_ENTREGA
        monto_a_cobrar = round(pedido.total, 2) if contra_entrega else 0

        cambio = None
        if contra_entrega and pedido.paga_con is not None:
            cambio = round(pedido.paga_con - pedido.total, 2)

        return {
            "pedido_id": pedido.id,
            "cliente": pedido.cliente.nombre,
            "descripcion": pedido.descripcion,
            "estado": pedido.estado.value,
            # CA2
            "direccion": pedido.cliente.direccion,
            "enlace_mapa": MAPA_GOOGLE.format(direccion=direccion),
            "enlace_waze": MAPA_WAZE.format(direccion=direccion),
            "telefono": pedido.cliente.telefono,
            "enlace_telefono": f"tel:{pedido.cliente.telefono}",
            # CA3
            "metodo_pago": pedido.metodo_pago.value,
            "cobrar_en_efectivo": contra_entrega,
            "monto_a_cobrar": monto_a_cobrar,
            "paga_con": pedido.paga_con if contra_entrega else None,
            "cambio": cambio,
            "total": round(pedido.total, 2),
            # CA4
            "repartidor_id": pedido.repartidor_id,
            "cerrado": pedido.cerrado,
            "entregado_en": pedido.entregado_en.isoformat()
            if pedido.entregado_en
            else None,
        }

    # -- comandos ----------------------------------------------------------

    def tomar(self, pedido_id: str, repartidor_id: str) -> Pedido:
        """CA1: solo se toma lo que esta en LISTO_PARA_ENTREGA."""
        pedido = self._buscar(pedido_id)

        if pedido.estado is not EstadoPedido.LISTO_PARA_ENTREGA:
            raise PedidoNoDisponible(
                f"El pedido {pedido_id} no esta listo para entrega "
                f"(esta en {pedido.estado.value})."
            )

        pedido.repartidor_id = repartidor_id
        self.repositorio.guardar(pedido)
        return self.seguimiento.actualizar_estado(pedido_id, EstadoPedido.EN_CAMINO)

    def marcar_entregado(self, pedido_id: str, repartidor_id: str) -> Pedido:
        """CA4: cierra la orden y registra la hora exacta de finalizacion."""
        pedido = self._buscar(pedido_id)

        if pedido.estado is not EstadoPedido.EN_CAMINO:
            raise PedidoNoDisponible(
                f"El pedido {pedido_id} no esta en camino "
                f"(esta en {pedido.estado.value})."
            )
        if pedido.repartidor_id != repartidor_id:
            raise PedidoNoDisponible(
                f"El pedido {pedido_id} no esta a tu nombre, lo lleva otro repartidor."
            )

        # actualizar_estado ya fija entregado_en y cerrado.
        return self.seguimiento.actualizar_estado(pedido_id, EstadoPedido.ENTREGADO)
