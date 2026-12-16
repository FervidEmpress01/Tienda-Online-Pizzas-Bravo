"""HU-02: Seguimiento en tiempo real del pedido.

Cada prueba cita el criterio de aceptacion que cubre.
"""

from __future__ import annotations

import json
import re

import pytest

from app import crear_app
from app.modelos import EstadoPedido
from app.seguimiento import ServicioSeguimiento, TransicionInvalida



@pytest.fixture
def servicio(repositorio, reloj):
    return ServicioSeguimiento(repositorio, reloj=reloj)


@pytest.fixture
def cliente_http(repositorio):
    app = crear_app({"TESTING": True, "REPOSITORIO": repositorio})
    return app.test_client()


# --------------------------------------------------------------------------
# CA1: linea de tiempo con los 4 estados principales
# --------------------------------------------------------------------------

def test_ca1_la_linea_de_tiempo_muestra_cuatro_hitos(servicio, pedido):
    hitos = servicio.vista_cliente(pedido.id)["linea_tiempo"]

    assert [h["clave"] for h in hitos] == [
        "EN_PREPARACION",
        "EN_HORNO",
        "EN_CAMINO",
        "ENTREGADO",
    ]


def test_ca1_el_hito_actual_se_marca_y_los_previos_quedan_completados(servicio, pedido):
    servicio.actualizar_estado(pedido.id, EstadoPedido.EN_HORNO)

    hitos = {h["clave"]: h for h in servicio.vista_cliente(pedido.id)["linea_tiempo"]}

    assert hitos["EN_PREPARACION"]["completado"] is True
    assert hitos["EN_HORNO"]["actual"] is True
    assert hitos["EN_CAMINO"]["completado"] is False


def test_ca1_listo_para_entrega_se_muestra_al_cliente_dentro_del_hito_en_horno(
    servicio, pedido
):
    """El estado operativo de cocina no agrega un quinto hito al cliente."""
    servicio.actualizar_estado(pedido.id, EstadoPedido.EN_HORNO)
    servicio.actualizar_estado(pedido.id, EstadoPedido.LISTO_PARA_ENTREGA)

    vista = servicio.vista_cliente(pedido.id)
    hitos = {h["clave"]: h for h in vista["linea_tiempo"]}

    assert len(vista["linea_tiempo"]) == 4
    assert hitos["EN_HORNO"]["actual"] is True
    assert hitos["EN_CAMINO"]["completado"] is False


def test_ca1_no_se_permite_saltar_estados(servicio, pedido):
    with pytest.raises(TransicionInvalida):
        servicio.actualizar_estado(pedido.id, EstadoPedido.ENTREGADO)


def test_ca1_un_pedido_entregado_ya_no_cambia_de_estado(servicio, pedido):
    for estado in (
        EstadoPedido.EN_HORNO,
        EstadoPedido.LISTO_PARA_ENTREGA,
        EstadoPedido.EN_CAMINO,
        EstadoPedido.ENTREGADO,
    ):
        servicio.actualizar_estado(pedido.id, estado)

    with pytest.raises(TransicionInvalida):
        servicio.actualizar_estado(pedido.id, EstadoPedido.EN_CAMINO)


# --------------------------------------------------------------------------
# CA2: el cambio se refleja en la vista del cliente en menos de 10 s
#      y sin recargar la pagina manualmente
# --------------------------------------------------------------------------

def test_ca2_la_api_entrega_el_estado_nuevo_en_la_consulta_siguiente(
    cliente_http, pedido
):
    """La API la usan cocina (HU-03) y el repartidor (HU-04) para integrarse."""
    cliente_http.post(
        f"/api/pedidos/{pedido.id}/estado",
        json={"estado": "EN_HORNO"},
    )

    respuesta = cliente_http.get(f"/api/pedidos/{pedido.id}/seguimiento")

    assert respuesta.status_code == 200
    assert respuesta.get_json()["estado"] == "EN_HORNO"


def test_ca2_la_pagina_se_refresca_sola_cada_menos_de_diez_segundos(
    cliente_http, pedido
):
    """Sin JavaScript: la propia pagina pide la recarga con una etiqueta meta."""
    html = cliente_http.get(f"/pedido/{pedido.id}").get_data(as_text=True)

    etiqueta = re.search(r'http-equiv="refresh"[^>]*content="(\d+)"', html)

    assert etiqueta, "la pagina debe traer <meta http-equiv='refresh'>"
    assert int(etiqueta.group(1)) <= 10


def test_ca2_la_pagina_no_usa_javascript(cliente_http, pedido):
    """Acuerdo del equipo: el proyecto es solo Python y HTML."""
    html = cliente_http.get(f"/pedido/{pedido.id}").get_data(as_text=True)

    assert "<script" not in html
    assert ".js" not in html


def test_ca2_el_servidor_dibuja_el_estado_dentro_del_html(cliente_http, pedido):
    html = cliente_http.get(f"/pedido/{pedido.id}").get_data(as_text=True)

    assert "En preparacion" in html


def test_ca2_al_cambiar_el_estado_la_pagina_lo_muestra_sin_tocar_nada(
    cliente_http, pedido
):
    cliente_http.post(
        f"/api/pedidos/{pedido.id}/estado", json={"estado": "EN_HORNO"}
    )

    html = cliente_http.get(f"/pedido/{pedido.id}").get_data(as_text=True)

    assert "En horno" in html


def test_ca2_un_pedido_inexistente_responde_404(cliente_http):
    assert cliente_http.get("/api/pedidos/NO-EXISTE/seguimiento").status_code == 404


# --------------------------------------------------------------------------
# CA3: hora estimada de entrega dinamica
# --------------------------------------------------------------------------

def test_ca3_la_estimacion_se_acorta_cuando_avanza_el_pedido(servicio, pedido):
    en_preparacion = servicio.vista_cliente(pedido.id)["minutos_restantes"]

    servicio.actualizar_estado(pedido.id, EstadoPedido.EN_HORNO)
    en_horno = servicio.vista_cliente(pedido.id)["minutos_restantes"]

    servicio.actualizar_estado(pedido.id, EstadoPedido.LISTO_PARA_ENTREGA)
    servicio.actualizar_estado(pedido.id, EstadoPedido.EN_CAMINO)
    en_camino = servicio.vista_cliente(pedido.id)["minutos_restantes"]

    assert en_preparacion > en_horno > en_camino > 0


def test_ca3_la_hora_estimada_se_calcula_desde_el_reloj_actual(servicio, pedido, reloj):
    vista = servicio.vista_cliente(pedido.id)

    esperado = reloj().replace(microsecond=0)
    assert vista["eta"].startswith(esperado.strftime("%Y-%m-%d"))
    assert vista["eta_legible"]


def test_ca3_al_entregar_no_queda_tiempo_pendiente(servicio, pedido):
    for estado in (
        EstadoPedido.EN_HORNO,
        EstadoPedido.LISTO_PARA_ENTREGA,
        EstadoPedido.EN_CAMINO,
        EstadoPedido.ENTREGADO,
    ):
        servicio.actualizar_estado(pedido.id, estado)

    vista = servicio.vista_cliente(pedido.id)

    assert vista["minutos_restantes"] == 0
    assert vista["entregado"] is True


def test_ca3_la_api_expone_la_estimacion_en_el_json(cliente_http, pedido):
    datos = json.loads(cliente_http.get(f"/api/pedidos/{pedido.id}/seguimiento").data)

    assert "eta" in datos and "minutos_restantes" in datos
