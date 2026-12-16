# Tienda Online de Pizzas — HU-01 (TDD · Fase RED)

Implementación inicial en **TDD Fase RED** para la historia de usuario:

> **HU-01: Personalización y armado de pizza**
> - Elegir entre al menos 3 tamaños (`Personal`, `Mediana`, `Familiar`) y 2 tipos de masa (`Tradicional`, `Delgada`).
> - Actualizar el precio total en pantalla automáticamente en tiempo real al agregar o quitar ingredientes extra.
> - No permitir añadir la pizza al carrito si no se ha seleccionado al menos un tamaño y un tipo de masa.

## Estructura del proyecto

- `app/pizza_service.py`: Contrato y stubs de negocio (fase RED).
- `app/main.py`: Servidor FastAPI que sirve la interfaz HTML y los endpoints API stub (fase RED).
- `templates/index.html`: Interfaz HTML del configurador de pizzas y carrito.
- `static/styles.css`: Estilos de la interfaz web.
- `static/app.js`: Conexión en tiempo real de la interfaz HTML con la API Python.
- `tests/test_hu01_pizza_service.py`: Pruebas unitarias de dominio (HU-01 CA1, CA2, CA3).
- `tests/test_hu01_web_api.py`: Pruebas de integración de la interfaz HTML y los endpoints REST.

## Ejecutar las pruebas (Fase RED)

```powershell
python -m unittest discover -s tests -v
```

En esta fase **TDD RED**, todas las pruebas se ejecutan sin errores de sintaxis ni de importación y **fallan intencionalmente** (`FAIL`), definiendo el comportamiento esperado antes de pasar a la fase **TDD GREEN**.

## Visualizar la interfaz HTML

```powershell
python -m uvicorn app.main:app --reload
```

Luego abre en tu navegador: `http://127.0.0.1:8000`
