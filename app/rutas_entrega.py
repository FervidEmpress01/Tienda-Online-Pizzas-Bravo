"""HU-04: rutas del modulo de despacho (vista del repartidor)."""

from __future__ import annotations

from flask import (
    Blueprint,
    current_app,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)

from .entrega import PedidoNoDisponible, ServicioEntrega
from .seguimiento import PedidoNoEncontrado

# En este modulo conviven dos grupos de rutas, a proposito:
#   /repartidor/...    formularios HTML que usa nuestra pantalla.
#   /api/entregas/...  JSON, para que otras historias se integren sin HTML.
bp = Blueprint("entrega", __name__)


def _servicio() -> ServicioEntrega:
    return ServicioEntrega(current_app.config["REPOSITORIO"])


# Cada cuantos segundos se recarga sola la pantalla del repartidor.
SEGUNDOS_RECARGA = 5

# Repartidor por defecto, para poder abrir la pantalla sin escribir nada.
REPARTIDOR_POR_DEFECTO = "REP-01"


@bp.get("/repartidor")
def pagina_repartidor():
    """Pantalla del repartidor. Todo el HTML lo arma el servidor."""
    servicio = _servicio()
    repartidor_id = request.args.get("repartidor_id") or REPARTIDOR_POR_DEFECTO

    return render_template(
        "repartidor.html",
        repartidor_id=repartidor_id,
        disponibles=servicio.pedidos_disponibles(),
        mias=servicio.mis_entregas(repartidor_id),
        aviso=request.args.get("aviso"),
        segundos_recarga=SEGUNDOS_RECARGA,
    )


def _volver(repartidor_id: str, aviso: str | None = None):
    """Patron POST -> redirect -> GET, para que recargar no repita la accion."""
    return redirect(
        url_for("entrega.pagina_repartidor", repartidor_id=repartidor_id, aviso=aviso)
    )


@bp.post("/repartidor/<pedido_id>/tomar")
def accion_tomar(pedido_id: str):
    """CA1: el boton Tomar pedido es un formulario HTML, sin JavaScript."""
    repartidor_id = request.form.get("repartidor_id") or REPARTIDOR_POR_DEFECTO
    try:
        _servicio().tomar(pedido_id, repartidor_id)
        return _volver(repartidor_id)
    except PedidoNoEncontrado:
        return _volver(repartidor_id, f"No existe el pedido {pedido_id}.")
    except PedidoNoDisponible as error:
        return _volver(repartidor_id, str(error))


@bp.post("/repartidor/<pedido_id>/entregado")
def accion_entregado(pedido_id: str):
    """CA4: cierra la orden desde un formulario HTML."""
    repartidor_id = request.form.get("repartidor_id") or REPARTIDOR_POR_DEFECTO
    try:
        _servicio().marcar_entregado(pedido_id, repartidor_id)
        return _volver(repartidor_id, f"Pedido {pedido_id} entregado y cerrado.")
    except PedidoNoEncontrado:
        return _volver(repartidor_id, f"No existe el pedido {pedido_id}.")
    except PedidoNoDisponible as error:
        return _volver(repartidor_id, str(error))


@bp.get("/api/entregas/disponibles")
def api_disponibles():
    """CA1: bandeja de pedidos listos para despacho."""
    return jsonify(_servicio().pedidos_disponibles())


@bp.post("/api/entregas/<pedido_id>/tomar")
def api_tomar(pedido_id: str):
    datos = request.get_json(silent=True) or {}
    repartidor_id = datos.get("repartidor_id")
    if not repartidor_id:
        return jsonify({"error": "Falta repartidor_id"}), 400

    servicio = _servicio()
    try:
        servicio.tomar(pedido_id, repartidor_id)
        return jsonify(servicio.ficha(pedido_id))
    except PedidoNoEncontrado:
        return jsonify({"error": "Pedido no encontrado", "pedido_id": pedido_id}), 404
    except PedidoNoDisponible as error:
        return jsonify({"error": str(error)}), 409


@bp.post("/api/entregas/<pedido_id>/entregado")
def api_entregado(pedido_id: str):
    """CA4: cierra la orden y devuelve la hora exacta registrada."""
    datos = request.get_json(silent=True) or {}
    repartidor_id = datos.get("repartidor_id")
    if not repartidor_id:
        return jsonify({"error": "Falta repartidor_id"}), 400

    servicio = _servicio()
    try:
        servicio.marcar_entregado(pedido_id, repartidor_id)
        return jsonify(servicio.ficha(pedido_id))
    except PedidoNoEncontrado:
        return jsonify({"error": "Pedido no encontrado", "pedido_id": pedido_id}), 404
    except PedidoNoDisponible as error:
        return jsonify({"error": str(error)}), 409
