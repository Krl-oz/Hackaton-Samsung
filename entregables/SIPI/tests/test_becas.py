"""Catálogo de becas y programas para jóvenes."""

import re
import unittest

import app
from sipi import becas, fondos, joven, pyme
from sipi.interfaz import construir

DATOS = becas.globales["becas"]


class BecasTest(unittest.TestCase):
    def test_catalogo_completo(self):
        campos = {"id", "nombre", "institucion", "tipo", "icono", "intereses", "edad_min", "edad_max", "resumen",
                  "requisitos", "como_postular", "enlace", "estado", "estado_texto", "conecta_con_sipi"}
        ids = [p["id"] for p in DATOS["programas"]]
        self.assertEqual(len(ids), len(set(ids)))
        for p in DATOS["programas"]:
            with self.subTest(programa=p["id"]):
                self.assertFalse(campos - p.keys())
                self.assertTrue(p["enlace"].startswith("https://"))
                self.assertIn(p["estado"], {"vigente", "cerrado", "por-confirmar"})
                self.assertFalse(set(p["intereses"]) - DATOS["intereses"].keys())
                self.assertLessEqual(p["edad_min"], p["edad_max"])

    def test_programas_pedidos_por_el_equipo(self):
        ids = {p["id"] for p in DATOS["programas"]}
        self.assertTrue({"talento-digital", "forge", "santander", "cisco", "samsung", "sue-joven"} <= ids)

    def test_no_recomienda_el_subsidio_reemplazado(self):
        self.assertNotIn("Subsidio al Empleo Joven", " ".join(p["nombre"] for p in DATOS["programas"]))

    def test_vista_en_el_menu_del_joven(self):
        self.assertIn("becas)", open(app.__file__, encoding="utf-8").read())
        contenido = construir((pyme, fondos, joven, becas))["contenido"]
        self.assertRegex(contenido, r'<template id="becas"[^>]*data-panel="joven"')
        for p in DATOS["programas"]:
            self.assertIn(f'href="{p["enlace"]}"', contenido)
        self.assertIsNone(re.search(r"TODO", contenido[contenido.index('id="becas"'):]))


if __name__ == "__main__":
    unittest.main()
