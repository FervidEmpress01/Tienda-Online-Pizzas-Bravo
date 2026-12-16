"""HU-02: rutas del seguimiento del pedido (vista del cliente)."""

from __future__ import annotations

from flask import Blueprint, current_app, jsonify, render_template, request

from .modelos import EstadoPedido
from .seguimiento import PedidoNoEncontrado, ServicioSeguimiento, TransicionInvalida

bp = Blueprint("seguimiento", __name__)


def _servicio() -> ServicioSeguimiento:
    return ServicioSeguimiento(current_app.config["REPOSITORIO"])


# CA2: cada cuantos segundos se recarga sola la pagina del cliente.
# El criterio pide que el cambio se vea en menos de 10 segundos.
SEGUNDOS_RECARGA = 5


@bp.get("/pedido/<pedido_id>")
def pagina_seguimiento(pedido_id: str):
    """Pantalla del cliente. El servidor arma todo el HTML; no hay JavaScript."""
    pedido = current_app.config["REPOSITORIO"].obtener(pedido_id)
    if pedido is None:
        return render_template("no_encontrado.html", pedido_id=pedido_id), 404

    return render_template(
        "seguimiento.html",
        pedido=pedido,
        vista=_servicio().vista_cliente(pedido_id),
        segundos_recarga=SEGUNDOS_RECARGA,
    )


@bp.get("/api/pedidos/<pedido_id>/seguimiento")
def api_seguimiento(pedido_id: str):
    """CA2 + CA3: estado, linea de tiempo y hora estimada en una consulta."""
    try:
        return jsonify(_servicio().vista_cliente(pedido_id))
    except PedidoNoEncontrado:
        return jsonify({"error": "Pedido no encontrado", "pedido_id": pedido_id}), 404


@bp.post("/api/pedidos/<pedido_id>/estado")
def api_cambiar_estado(pedido_id: str):
    """Lo usan cocina (HU-03) y el repartidor (HU-04) para avanzar el pedido."""
    datos = request.get_json(silent=True) or {}
    try:
        nuevo = EstadoPedido(datos.get("estado", ""))
    except ValueError:
        return jsonify({"error": "Estado desconocido", "recibido": datos.get("estado")}), 400

    try:
        servicio = _servicio()
        servicio.actualizar_estado(pedido_id, nuevo)
        return jsonify(servicio.vista_cliente(pedido_id))
    except PedidoNoEncontrado:
        return jsonify({"error": "Pedido no encontrado", "pedido_id": pedido_id}), 404
    except TransicionInvalida as error:
        return jsonify({"error": str(error)}), 409
