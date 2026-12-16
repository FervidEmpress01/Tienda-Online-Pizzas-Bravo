"""HU-04: Asignacion y ruta de entrega.

Cada prueba cita el criterio de aceptacion que cubre.
"""

from __future__ import annotations

from urllib.parse import quote

import pytest

from app import crear_app
from app.entrega import PedidoNoDisponible, ServicioEntrega
from app.modelos import EstadoPedido
from app.seguimiento import ServicioSeguimiento

REPARTIDOR = "REP-07"


@pytest.fixture
def servicio(repositorio, reloj):
    return ServicioEntrega(repositorio, reloj=reloj)


@pytest.fixture
def avanzar(repositorio, reloj):
    """Lleva un pedido hasta el estado que pida la prueba."""
    seguimiento = ServicioSeguimiento(repositorio, reloj=reloj)

    def _avanzar(pedido_id, hasta):
        orden = [
            EstadoPedido.EN_HORNO,
            EstadoPedido.LISTO_PARA_ENTREGA,
            EstadoPedido.EN_CAMINO,
            EstadoPedido.ENTREGADO,
        ]
        for estado in orden:
            seguimiento.actualizar_estado(pedido_id, estado)
            if estado is hasta:
                break

    return _avanzar


@pytest.fixture
def cliente_http(repositorio):
    app = crear_app({"TESTING": True, "REPOSITORIO": repositorio})
    return app.test_client()


# --------------------------------------------------------------------------
# CA1: solo se pueden tomar pedidos en estado "Listo para entrega"
# --------------------------------------------------------------------------

def test_ca1_la_bandeja_solo_lista_pedidos_listos_para_entrega(
    servicio, pedido, pedido_contra_entrega, avanzar
):
    avanzar(pedido_contra_entrega.id, EstadoPedido.LISTO_PARA_ENTREGA)

    disponibles = [p["pedido_id"] for p in servicio.pedidos_disponibles()]

    assert disponibles == [pedido_contra_entrega.id]
    assert pedido.id not in disponibles


def test_ca1_no_se_puede_tomar_un_pedido_que_sigue_en_preparacion(servicio, pedido):
    with pytest.raises(PedidoNoDisponible):
        servicio.tomar(pedido.id, REPARTIDOR)


def test_ca1_al_tomarlo_queda_asignado_y_pasa_a_en_camino(servicio, pedido, avanzar):
    avanzar(pedido.id, EstadoPedido.LISTO_PARA_ENTREGA)

    tomado = servicio.tomar(pedido.id, REPARTIDOR)

    assert tomado.repartidor_id == REPARTIDOR
    assert tomado.estado is EstadoPedido.EN_CAMINO


def test_ca1_un_pedido_ya_tomado_sale_de_la_bandeja(servicio, pedido, avanzar):
    avanzar(pedido.id, EstadoPedido.LISTO_PARA_ENTREGA)
    servicio.tomar(pedido.id, REPARTIDOR)

    assert servicio.pedidos_disponibles() == []


def test_ca1_dos_repartidores_no_se_llevan_el_mismo_pedido(servicio, pedido, avanzar):
    avanzar(pedido.id, EstadoPedido.LISTO_PARA_ENTREGA)
    servicio.tomar(pedido.id, REPARTIDOR)

    with pytest.raises(PedidoNoDisponible):
        servicio.tomar(pedido.id, "REP-99")


# --------------------------------------------------------------------------
# CA2: boton al mapa y numero de contacto del cliente
# --------------------------------------------------------------------------

def test_ca2_la_ficha_trae_la_direccion_lista_para_abrir_en_el_mapa(
    servicio, pedido, avanzar
):
    avanzar(pedido.id, EstadoPedido.LISTO_PARA_ENTREGA)

    ficha = servicio.ficha(pedido.id)

    assert ficha["direccion"] == pedido.cliente.direccion
    assert quote(pedido.cliente.direccion) in ficha["enlace_mapa"]
    assert ficha["enlace_mapa"].startswith("https://www.google.com/maps")
    assert ficha["enlace_waze"].startswith("https://waze.com")


def test_ca2_la_ficha_trae_el_contacto_del_cliente(servicio, pedido, avanzar):
    avanzar(pedido.id, EstadoPedido.LISTO_PARA_ENTREGA)

    ficha = servicio.ficha(pedido.id)

    assert ficha["telefono"] == pedido.cliente.telefono
    assert ficha["enlace_telefono"] == f"tel:{pedido.cliente.telefono}"
    assert ficha["cliente"] == pedido.cliente.nombre


def test_ca2_la_pantalla_del_repartidor_dibuja_los_botones(
    cliente_http, pedido, avanzar
):
    avanzar(pedido.id, EstadoPedido.LISTO_PARA_ENTREGA)

    html = cliente_http.get("/repartidor").get_data(as_text=True)

    assert "Abrir en mapa" in html
    assert "Llamar" in html
    assert "https://www.google.com/maps" in html
    assert f"tel:{pedido.cliente.telefono}" in html


def test_ca2_la_pantalla_del_repartidor_no_usa_javascript(cliente_http):
    """Acuerdo del equipo: el proyecto es solo Python y HTML."""
    html = cliente_http.get("/repartidor").get_data(as_text=True)

    assert "<script" not in html
    assert ".js" not in html


def test_ca2_la_pantalla_del_repartidor_se_refresca_sola(cliente_http):
    html = cliente_http.get("/repartidor").get_data(as_text=True)

    assert 'http-equiv="refresh"' in html


# --------------------------------------------------------------------------
# CA3: contra entrega, monto a cobrar y cambio requerido
# --------------------------------------------------------------------------

def test_ca3_contra_entrega_indica_cuanto_cobrar_y_cuanto_devolver(
    servicio, pedido_contra_entrega, avanzar
):
    avanzar(pedido_contra_entrega.id, EstadoPedido.LISTO_PARA_ENTREGA)

    ficha = servicio.ficha(pedido_contra_entrega.id)

    assert ficha["cobrar_en_efectivo"] is True
    assert ficha["monto_a_cobrar"] == 24.00
    assert ficha["paga_con"] == 50.00
    assert ficha["cambio"] == 26.00


def test_ca3_sin_dato_de_con_cuanto_paga_no_se_inventa_el_cambio(
    repositorio, servicio, pedido_contra_entrega, avanzar
):
    pedido_contra_entrega.paga_con = None
    repositorio.guardar(pedido_contra_entrega)
    avanzar(pedido_contra_entrega.id, EstadoPedido.LISTO_PARA_ENTREGA)

    ficha = servicio.ficha(pedido_contra_entrega.id)

    assert ficha["cobrar_en_efectivo"] is True
    assert ficha["monto_a_cobrar"] == 24.00
    assert ficha["cambio"] is None


def test_ca3_un_pedido_pagado_en_linea_no_se_cobra(servicio, pedido, avanzar):
    avanzar(pedido.id, EstadoPedido.LISTO_PARA_ENTREGA)

    ficha = servicio.ficha(pedido.id)

    assert ficha["cobrar_en_efectivo"] is False
    assert ficha["monto_a_cobrar"] == 0
    assert ficha["cambio"] is None


def test_ca3_la_pantalla_resalta_en_negrita_el_monto_a_cobrar(
    cliente_http, pedido_contra_entrega, avanzar
):
    avanzar(pedido_contra_entrega.id, EstadoPedido.LISTO_PARA_ENTREGA)

    html = cliente_http.get("/repartidor").get_data(as_text=True)

    assert "<strong>$24.00</strong>" in html
    assert "$26.00" in html


def test_ca3_sin_el_dato_la_pantalla_lo_dice_en_vez_de_inventar_el_cambio(
    repositorio, cliente_http, pedido_contra_entrega, avanzar
):
    pedido_contra_entrega.paga_con = None
    repositorio.guardar(pedido_contra_entrega)
    avanzar(pedido_contra_entrega.id, EstadoPedido.LISTO_PARA_ENTREGA)

    html = cliente_http.get("/repartidor").get_data(as_text=True)

    assert "<strong>$24.00</strong>" in html
    assert "no indico con cuanto paga" in html


# --------------------------------------------------------------------------
# CA4: al entregar, la orden se cierra y se registra la hora exacta
# --------------------------------------------------------------------------

def test_ca4_marcar_entregado_cierra_la_orden_y_guarda_la_hora(
    servicio, pedido, avanzar, reloj
):
    avanzar(pedido.id, EstadoPedido.LISTO_PARA_ENTREGA)
    servicio.tomar(pedido.id, REPARTIDOR)

    entregado = servicio.marcar_entregado(pedido.id, REPARTIDOR)

    assert entregado.estado is EstadoPedido.ENTREGADO
    assert entregado.cerrado is True
    assert entregado.entregado_en == reloj()


def test_ca4_no_se_entrega_un_pedido_que_nadie_tomo(servicio, pedido, avanzar):
    avanzar(pedido.id, EstadoPedido.LISTO_PARA_ENTREGA)

    with pytest.raises(PedidoNoDisponible):
        servicio.marcar_entregado(pedido.id, REPARTIDOR)


def test_ca4_solo_el_repartidor_asignado_puede_cerrar_la_orden(
    servicio, pedido, avanzar
):
    avanzar(pedido.id, EstadoPedido.LISTO_PARA_ENTREGA)
    servicio.tomar(pedido.id, REPARTIDOR)

    with pytest.raises(PedidoNoDisponible):
        servicio.marcar_entregado(pedido.id, "REP-99")


# --------------------------------------------------------------------------
# API del modulo de despacho
# --------------------------------------------------------------------------

def test_api_el_repartidor_recorre_el_flujo_completo(
    cliente_http, pedido_contra_entrega, avanzar
):
    avanzar(pedido_contra_entrega.id, EstadoPedido.LISTO_PARA_ENTREGA)
    pid = pedido_contra_entrega.id

    disponibles = cliente_http.get("/api/entregas/disponibles").get_json()
    assert [p["pedido_id"] for p in disponibles] == [pid]

    tomado = cliente_http.post(
        f"/api/entregas/{pid}/tomar", json={"repartidor_id": REPARTIDOR}
    )
    assert tomado.status_code == 200
    assert tomado.get_json()["cambio"] == 26.00

    cerrado = cliente_http.post(
        f"/api/entregas/{pid}/entregado", json={"repartidor_id": REPARTIDOR}
    )
    assert cerrado.status_code == 200
    assert cerrado.get_json()["cerrado"] is True
    assert cerrado.get_json()["entregado_en"]


def test_api_tomar_un_pedido_no_listo_responde_409(cliente_http, pedido):
    respuesta = cliente_http.post(
        f"/api/entregas/{pedido.id}/tomar", json={"repartidor_id": REPARTIDOR}
    )

    assert respuesta.status_code == 409


# --------------------------------------------------------------------------
# Los botones de la pantalla son formularios HTML (sin JavaScript)
# --------------------------------------------------------------------------

def test_el_boton_tomar_es_un_formulario_html_que_funciona(
    cliente_http, pedido, avanzar
):
    avanzar(pedido.id, EstadoPedido.LISTO_PARA_ENTREGA)

    respuesta = cliente_http.post(
        f"/repartidor/{pedido.id}/tomar",
        data={"repartidor_id": REPARTIDOR},
        follow_redirects=True,
    )

    assert respuesta.status_code == 200
    assert "Marcar entregado" in respuesta.get_data(as_text=True)


def test_el_boton_entregado_cierra_la_orden_desde_el_formulario(
    cliente_http, repositorio, pedido, avanzar
):
    avanzar(pedido.id, EstadoPedido.LISTO_PARA_ENTREGA)
    cliente_http.post(
        f"/repartidor/{pedido.id}/tomar", data={"repartidor_id": REPARTIDOR}
    )

    cliente_http.post(
        f"/repartidor/{pedido.id}/entregado", data={"repartidor_id": REPARTIDOR}
    )

    assert repositorio.obtener(pedido.id).cerrado is True


def test_un_movimiento_invalido_desde_el_formulario_avisa_al_repartidor(
    cliente_http, pedido
):
    """El pedido sigue en preparacion: no se puede tomar."""
    respuesta = cliente_http.post(
        f"/repartidor/{pedido.id}/tomar",
        data={"repartidor_id": REPARTIDOR},
        follow_redirects=True,
    )

    assert "no esta" in respuesta.get_data(as_text=True).lower()
