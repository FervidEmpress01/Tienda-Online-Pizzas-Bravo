"""Fabrica de la aplicacion Flask.

Equipo: HU-02 (seguimiento del cliente) y HU-04 (asignacion y ruta de entrega).
"""

from __future__ import annotations

from flask import Flask, redirect, url_for

from .repositorio import RepositorioPedidos


def crear_app(config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.update(config or {})

    if "REPOSITORIO" not in app.config:
        from .datos_demo import sembrar

        app.config["REPOSITORIO"] = sembrar(RepositorioPedidos())

    from .rutas_entrega import bp as bp_entrega
    from .rutas_seguimiento import bp as bp_seguimiento

    app.register_blueprint(bp_seguimiento)
    app.register_blueprint(bp_entrega)

    @app.get("/")
    def inicio():
        return redirect(url_for("seguimiento.pagina_seguimiento", pedido_id="PED-001"))

    return app
