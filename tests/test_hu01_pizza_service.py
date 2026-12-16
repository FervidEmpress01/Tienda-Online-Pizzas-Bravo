"""
Pruebas unitarias TDD (Fase RED) para HU-01: Personalización y armado de pizza.

Criterios de Aceptación cubiertos:
- CA1: Al menos 3 tamaños (Personal, Mediana, Familiar) y 2 tipos de masa (Tradicional, Delgada).
- CA2: Al agregar o quitar ingredientes extra, el precio total debe actualizarse automáticamente.
- CA3: No se debe permitir añadir la pizza al carrito si no se ha seleccionado tamaño y masa.
"""

import unittest

from app.pizza_service import PizzaService


class TestHU01PizzaService(unittest.TestCase):
    def setUp(self) -> None:
        self.service = PizzaService()

    # ------------------------------------------------------------------
    # CA1: Tamaños (al menos 3) y tipos de masa (al menos 2)
    # ------------------------------------------------------------------
    def test_ca1_permite_elegir_al_menos_3_tamanos_requeridos(self) -> None:
        tamanos = self.service.obtener_tamanos()

        self.assertGreaterEqual(len(tamanos), 3)
        for tamano_requerido in ("Personal", "Mediana", "Familiar"):
            self.assertIn(tamano_requerido, tamanos)
            self.assertGreater(tamanos[tamano_requerido], 0)

    def test_ca1_permite_elegir_al_menos_2_tipos_de_masa_requeridos(self) -> None:
        masas = self.service.obtener_masas()

        self.assertGreaterEqual(len(masas), 2)
        for masa_requerida in ("Tradicional", "Delgada"):
            self.assertIn(masa_requerida, masas)
            self.assertGreaterEqual(masas[masa_requerida], 0)

    def test_ca1_dispone_de_ingredientes_adicionales_con_precio(self) -> None:
        ingredientes = self.service.obtener_ingredientes()

        self.assertGreaterEqual(len(ingredientes), 3)
        for nombre, precio in ingredientes.items():
            self.assertIsInstance(nombre, str)
            self.assertGreater(precio, 0)

    # ------------------------------------------------------------------
    # CA2: Cálculo y actualización de precio al agregar o quitar extras
    # ------------------------------------------------------------------
    def test_ca2_calcula_precio_base_por_tamano_y_masa(self) -> None:
        precio_personal = self.service.calcular_precio("Personal", "Tradicional", [])
        precio_mediana = self.service.calcular_precio("Mediana", "Tradicional", [])
        precio_familiar = self.service.calcular_precio("Familiar", "Delgada", [])

        self.assertGreater(precio_personal, 0)
        self.assertGreater(precio_mediana, precio_personal)
        self.assertGreater(precio_familiar, precio_mediana)

    def test_ca2_agregar_y_quitar_ingredientes_actualiza_precio_total(self) -> None:
        ingredientes = self.service.obtener_ingredientes()
        self.assertGreaterEqual(
            len(ingredientes), 2, "Se requieren al menos 2 ingredientes en el catálogo"
        )
        ing_1, ing_2 = list(ingredientes.keys())[:2]

        precio_sin_extras = self.service.calcular_precio("Mediana", "Tradicional", [])
        precio_con_uno = self.service.calcular_precio("Mediana", "Tradicional", [ing_1])
        precio_con_dos = self.service.calcular_precio(
            "Mediana", "Tradicional", [ing_1, ing_2]
        )
        precio_tras_quitar_uno = self.service.calcular_precio(
            "Mediana", "Tradicional", [ing_2]
        )

        self.assertAlmostEqual(precio_con_uno, precio_sin_extras + ingredientes[ing_1])
        self.assertAlmostEqual(
            precio_con_dos, precio_sin_extras + ingredientes[ing_1] + ingredientes[ing_2]
        )
        self.assertAlmostEqual(
            precio_tras_quitar_uno, precio_sin_extras + ingredientes[ing_2]
        )
        self.assertLess(precio_tras_quitar_uno, precio_con_dos)

    # ------------------------------------------------------------------
    # CA3: Validación obligatoria de tamaño y masa antes de ir al carrito
    # ------------------------------------------------------------------
    def test_ca3_no_permite_agregar_al_carrito_sin_tamano(self) -> None:
        with self.assertRaises(ValueError):
            self.service.agregar_al_carrito(tamano=None, masa="Tradicional")

    def test_ca3_no_permite_agregar_al_carrito_sin_masa(self) -> None:
        with self.assertRaises(ValueError):
            self.service.agregar_al_carrito(tamano="Mediana", masa=None)

    def test_ca3_no_permite_agregar_al_carrito_sin_tamano_ni_masa(self) -> None:
        with self.assertRaises(ValueError):
            self.service.agregar_al_carrito(tamano="", masa="")

    def test_ca3_agrega_al_carrito_cuando_tamano_y_masa_son_validos(self) -> None:
        pizza = self.service.agregar_al_carrito(
            tamano="Familiar",
            masa="Delgada",
            ingredientes=[],
        )

        carrito = self.service.obtener_carrito()
        self.assertEqual(len(carrito), 1)
        self.assertEqual(carrito[0].tamano, "Familiar")
        self.assertEqual(carrito[0].masa, "Delgada")
        self.assertGreater(pizza.precio_total, 0)


if __name__ == "__main__":
    unittest.main()
