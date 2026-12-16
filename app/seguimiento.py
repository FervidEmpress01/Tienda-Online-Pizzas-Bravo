"""HU-02: Seguimiento en tiempo real del pedido.

Como cliente que ya realizo un pedido, quiero ver el estado actual de mi orden
para saber cuanto falta y estar atento cuando llegue el repartidor.
"""

from __future__ import annotations

from datetime import datetime, timedelta

from .modelos import EstadoPedido, Pedido
from .repositorio import RepositorioPedidos


class TransicionInvalida(Exception):
    """Se intento un cambio de estado que el flujo del pedido no permite."""


class PedidoNoEncontrado(Exception):
    """No existe un pedido con ese identificador."""


# Flujo lineal del pedido. La cocina (HU-03) produce LISTO_PARA_ENTREGA y el
# repartidor (HU-04) lo consume; el cliente nunca ve ese estado como un hito.
FLUJO: dict[EstadoPedido, tuple[EstadoPedido, ...]] = {
    EstadoPedido.EN_PREPARACION: (EstadoPedido.EN_HORNO,),
    EstadoPedido.EN_HORNO: (EstadoPedido.LISTO_PARA_ENTREGA,),
    EstadoPedido.LISTO_PARA_ENTREGA: (EstadoPedido.EN_CAMINO,),
    EstadoPedido.EN_CAMINO: (EstadoPedido.ENTREGADO,),
    EstadoPedido.ENTREGADO: (),
}

# CA1: los 4 hitos que ve el cliente, en orden.
HITOS: tuple[tuple[EstadoPedido, str], ...] = (
    (EstadoPedido.EN_PREPARACION, "En preparacion"),
    (EstadoPedido.EN_HORNO, "En horno"),
    (EstadoPedido.EN_CAMINO, "En camino"),
    (EstadoPedido.ENTREGADO, "Entregado"),
)

# El estado operativo de cocina se muestra todavia dentro del hito "En horno".
HITO_DE_ESTADO: dict[EstadoPedido, EstadoPedido] = {
    EstadoPedido.EN_PREPARACION: EstadoPedido.EN_PREPARACION,
    EstadoPedido.EN_HORNO: EstadoPedido.EN_HORNO,
    EstadoPedido.LISTO_PARA_ENTREGA: EstadoPedido.EN_HORNO,
    EstadoPedido.EN_CAMINO: EstadoPedido.EN_CAMINO,
    EstadoPedido.ENTREGADO: EstadoPedido.ENTREGADO,
}

# CA3: minutos que faltan, segun el estado. La estimacion es dinamica porque se
# recalcula contra el reloj en cada consulta y se acorta al avanzar el pedido.
MINUTOS_RESTANTES: dict[EstadoPedido, int] = {
    EstadoPedido.EN_PREPARACION: 35,
    EstadoPedido.EN_HORNO: 22,
    EstadoPedido.LISTO_PARA_ENTREGA: 18,
    EstadoPedido.EN_CAMINO: 12,
    EstadoPedido.ENTREGADO: 0,
}

ETIQUETAS: dict[EstadoPedido, str] = {
    EstadoPedido.EN_PREPARACION: "En preparacion",
    EstadoPedido.EN_HORNO: "En horno",
    EstadoPedido.LISTO_PARA_ENTREGA: "Listo, esperando repartidor",
    EstadoPedido.EN_CAMINO: "En camino",
    EstadoPedido.ENTREGADO: "Entregado",
}


class ServicioSeguimiento:
    def __init__(self, repositorio: RepositorioPedidos, reloj=None) -> None:
        self.repositorio = repositorio
        self.reloj = reloj or datetime.now

    # -- consultas ---------------------------------------------------------

    def _buscar(self, pedido_id: str) -> Pedido:
        pedido = self.repositorio.obtener(pedido_id)
        if pedido is None:
            raise PedidoNoEncontrado(pedido_id)
        return pedido

    def linea_tiempo(self, pedido: Pedido) -> list[dict]:
        """CA1: los 4 hitos, con cual esta en curso y cuales ya pasaron."""
        hito_actual = HITO_DE_ESTADO[pedido.estado]
        claves = [clave for clave, _ in HITOS]
        indice_actual = claves.index(hito_actual)

        hitos = []
        for indice, (clave, nombre) in enumerate(HITOS):
            hitos.append(
                {
                    "clave": clave.value,
                    "nombre": nombre,
                    "completado": indice < indice_actual
                    or pedido.estado is EstadoPedido.ENTREGADO,
                    "actual": indice == indice_actual,
                }
            )
        return hitos

    def vista_cliente(self, pedido_id: str) -> dict:
        """Todo lo que la pantalla del cliente necesita, en una sola consulta."""
        pedido = self._buscar(pedido_id)
        minutos = MINUTOS_RESTANTES[pedido.estado]
        eta = self.reloj().replace(microsecond=0) + timedelta(minutes=minutos)

        return {
            "pedido_id": pedido.id,
            "estado": pedido.estado.value,
            "etiqueta_estado": ETIQUETAS[pedido.estado],
            "linea_tiempo": self.linea_tiempo(pedido),
            "minutos_restantes": minutos,
            "eta": eta.isoformat(),
            "eta_legible": eta.strftime("%H:%M"),
            "entregado": pedido.estado is EstadoPedido.ENTREGADO,
            "actualizado_en": self.reloj().replace(microsecond=0).isoformat(),
        }

    # -- comandos ----------------------------------------------------------

    def actualizar_estado(self, pedido_id: str, nuevo: EstadoPedido) -> Pedido:
        """CA2: lo que la cocina o el repartidor cambian aqui queda visible
        para el cliente en su consulta siguiente."""
        pedido = self._buscar(pedido_id)

        if nuevo not in FLUJO[pedido.estado]:
            raise TransicionInvalida(
                f"No se puede pasar de {pedido.estado.value} a {nuevo.value}"
            )

        ahora = self.reloj()
        pedido.estado = nuevo
        pedido.historial.append((nuevo, ahora))

        if nuevo is EstadoPedido.ENTREGADO:
            pedido.entregado_en = ahora
            pedido.cerrado = True

        return self.repositorio.guardar(pedido)
