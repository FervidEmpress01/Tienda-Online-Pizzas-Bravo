"""Valores de configuracion que comparten las pantallas.

Estaban repetidos en los dos modulos de rutas. Al tenerlos aqui, cambiar
cada cuanto se recarga una pantalla se hace en un solo sitio.
"""

from __future__ import annotations

# Cada cuantos segundos se recargan solas las pantallas.
# El CA2 de la HU-02 pide que el cambio se vea en menos de 10 segundos.
SEGUNDOS_RECARGA = 5

# Repartidor que se asume al abrir la pantalla de despacho sin indicar uno.
REPARTIDOR_POR_DEFECTO = "REP-01"
