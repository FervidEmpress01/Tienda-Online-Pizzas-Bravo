# Tienda Online Pizzas Bravo

Ingenieria de Software II - Team Bravo Pizzas.

Historias de esta rama:

- HU-02 Seguimiento en tiempo real del pedido
- HU-04 Asignacion y ruta de entrega

Las otras parejas hacen HU-01 (armado de pizza) y HU-03 (cocina).

## Stack

Python + Flask con plantillas HTML. Sin JavaScript: el servidor arma el HTML,
los botones son formularios POST y la pagina se recarga sola con meta refresh.

## Correr el proyecto

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe ejecutar.py
```

- Cliente: http://localhost:5000/pedido/PED-001
- Repartidor: http://localhost:5000/repartidor

Los pedidos de ejemplo estan en app/datos_demo.py porque todavia no hay base de
datos.

## Pruebas

```
.venv\Scripts\python.exe -m pytest
```

38 pruebas. El nombre de cada una dice que criterio de aceptacion cubre.

## Estados del pedido

EN_PREPARACION -> EN_HORNO -> LISTO_PARA_ENTREGA -> EN_CAMINO -> ENTREGADO

Son 5 estados internos pero el cliente solo ve 4, como pide el CA1 de la HU-02.
LISTO_PARA_ENTREGA lo marca cocina (HU-03) y lo usa el repartidor (HU-04).

## Pendientes

- Los datos se guardan en memoria, se pierden al reiniciar.
- No hay login, el repartidor escribe su codigo.
- Falta que HU-01 nos pase telefono, direccion, metodo de pago y paga_con.
  Sin paga_con no se puede calcular el cambio del CA3.
- HA-05 (zona de cobertura) queda para el siguiente sprint.
