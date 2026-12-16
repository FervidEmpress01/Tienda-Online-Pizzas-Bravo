"""
Pruebas de integración web (API + interfaz HTML) en fase TDD RED para HU-01.

Verifica con FastAPI TestClient que:
- La interfaz HTML renderice los tamaños, masas e ingredientes de HU-01.
- El endpoint de cálculo en tiempo real actualice el precio al agregar/quitar extras.
- El endpoint del carrito bloquee pizzas sin tamaño o sin masa y acepte pizzas válidas.
"""

import unittest

from fastapi.testclient import TestClient

from app.main import app, pizza_service


class TestHU01WebYInterfazHTML(unittest.TestCase):
    def setUp(self) -> None:
        pizza_service.limpiar_carrito()
        self.client = TestClient(app)

    # ------------------------------------------------------------------
    # CA1: Opciones visibles en la interfaz HTML y API de catálogo
    # ------------------------------------------------------------------
    def test_interfaz_html_muestra_los_3_tamanos_requeridos(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        html = response.text

        for tamano in ("Personal", "Mediana", "Familiar"):
            self.assertIn(f'name="tamano" value="{tamano}"', html)

    def test_interfaz_html_muestra_los_2_tipos_de_masa_requeridos(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        html = response.text

        for masa in ("Tradicional", "Delgada"):
            self.assertIn(f'name="masa" value="{masa}"', html)

    def test_interfaz_html_muestra_checkboxes_de_ingredientes_extra(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn('type="checkbox" name="ingredientes"', response.text)

    def test_api_catalogo_devuelve_tamanos_masas_e_ingredientes(self) -> None:
        response = self.client.get("/api/catalogo")
        self.assertEqual(response.status_code, 200)

        data = response.json()
        self.assertGreaterEqual(len(data.get("tamanos", {})), 3)
        self.assertGreaterEqual(len(data.get("masas", {})), 2)
        self.assertGreaterEqual(len(data.get("ingredientes", {})), 3)

    # ------------------------------------------------------------------
    # CA2: Actualización del precio total en tiempo real vía API
    # ------------------------------------------------------------------
    def test_api_calcular_precio_actualiza_al_agregar_y_quitar_ingredientes(self) -> None:
        catalogo_resp = self.client.get("/api/catalogo")
        self.assertEqual(catalogo_resp.status_code, 200)
        ingredientes = list(catalogo_resp.json()["ingredientes"].keys())
        self.assertGreaterEqual(len(ingredientes), 2)

        resp_base = self.client.post(
            "/api/calcular-precio",
            json={"tamano": "Mediana", "masa": "Tradicional", "ingredientes": []},
        )
        self.assertEqual(resp_base.status_code, 200)
        precio_base = resp_base.json()["precio_total"]

        resp_con_extra = self.client.post(
            "/api/calcular-precio",
            json={
                "tamano": "Mediana",
                "masa": "Tradicional",
                "ingredientes": [ingredientes[0]],
            },
        )
        self.assertEqual(resp_con_extra.status_code, 200)
        precio_con_extra = resp_con_extra.json()["precio_total"]
        self.assertGreater(precio_con_extra, precio_base)

        resp_sin_extra = self.client.post(
            "/api/calcular-precio",
            json={"tamano": "Mediana", "masa": "Tradicional", "ingredientes": []},
        )
        self.assertEqual(resp_sin_extra.status_code, 200)
        self.assertEqual(resp_sin_extra.json()["precio_total"], precio_base)

    # ------------------------------------------------------------------
    # CA3: Validación obligatoria de tamaño y masa al añadir al carrito
    # ------------------------------------------------------------------
    def test_api_carrito_rechaza_pizza_sin_tamano(self) -> None:
        response = self.client.post(
            "/api/carrito",
            json={"tamano": None, "masa": "Tradicional", "ingredientes": []},
        )
        self.assertEqual(response.status_code, 400)

    def test_api_carrito_rechaza_pizza_sin_masa(self) -> None:
        response = self.client.post(
            "/api/carrito",
            json={"tamano": "Personal", "masa": None, "ingredientes": []},
        )
        self.assertEqual(response.status_code, 400)

    def test_api_carrito_agrega_pizza_con_tamano_y_masa_validos(self) -> None:
        response = self.client.post(
            "/api/carrito",
            json={"tamano": "Familiar", "masa": "Delgada", "ingredientes": []},
        )
        self.assertEqual(response.status_code, 201)

        data = response.json()
        self.assertEqual(len(data.get("carrito", [])), 1)
        self.assertGreater(data["item"]["precio_total"], 0)


if __name__ == "__main__":
    unittest.main()
