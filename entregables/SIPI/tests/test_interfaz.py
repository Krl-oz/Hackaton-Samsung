"""Pruebas de la maqueta. No abren puertos ni llaman a servicios externos."""

import os

# Las pruebas nunca llaman a la API real, aunque haya clave en .env o en el entorno.
os.environ["ANTHROPIC_API_KEY"] = ""

import unittest
import re
from html.parser import HTMLParser

import gradio as gr

import app
from sipi import fondos, joven, pyme
from sipi.interfaz import construir


class Rutas(HTMLParser):
    def __init__(self):
        super().__init__()
        self.vistas = {}
        self.enlaces = set()
        self.recorrido = []
        self.titulos = []
        self.actual = None
        self.en_recorrido = False

    def handle_starttag(self, tag, attrs):
        datos = dict(attrs)
        if tag == "template":
            self.actual = datos["id"]
            if self.actual in self.vistas:
                raise ValueError(f"Pantalla repetida: {self.actual}")
            self.vistas[self.actual] = datos["data-panel"]
        if tag == "h1":
            self.titulos.append(self.actual)
        if "data-go" in datos:
            self.enlaces.add(datos["data-go"])
        # Solo el selector del recorrido cuenta: los módulos pueden usar otros <select>.
        if tag == "select":
            self.en_recorrido = datos.get("aria-label") == "Ir a pantalla"
        if tag == "option" and self.en_recorrido:
            self.recorrido.append(datos["value"])

    def handle_endtag(self, tag):
        if tag == "template":
            self.actual = None
        if tag == "select":
            self.en_recorrido = False


class InterfazTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modulos = (pyme, fondos, joven)
        cls.vista = construir(cls.modulos)
        cls.rutas = Rutas()
        cls.rutas.feed(cls.vista["contenido"])

    def test_gradio(self):
        self.assertIsInstance(app.demo, gr.Blocks)
        self.assertTrue(any(isinstance(b, gr.HTML) for b in app.demo.blocks.values()))

    def test_enlaces_y_recorrido(self):
        rutas = self.rutas
        self.assertFalse(rutas.enlaces - {"home"} - rutas.vistas.keys())
        self.assertTrue(rutas.recorrido)
        self.assertFalse(set(rutas.recorrido) - rutas.vistas.keys())
        self.assertEqual(set(rutas.vistas), (rutas.enlaces - {"home"}) | set(rutas.recorrido))
        self.assertCountEqual(rutas.titulos, [None, *rutas.vistas])

    def test_menus_por_rol(self):
        for modulo in self.modulos:
            for clave in modulo.menu:
                with self.subTest(pagina=clave):
                    self.assertEqual(self.rutas.vistas[clave], modulo.rol)

    def test_nombre_completo_solo_en_el_portal_joven(self):
        html = self.vista["contenido"]
        self.assertNotIn("Camila Rojas", html.split('<div class="shell"')[0])
        for clave, rol, contenido in re.findall(r'<template id="([^"]+)" data-panel="([^"]+)">(.*?)</template>', html, re.S):
            if rol == "pyme":
                self.assertNotIn("Camila Rojas", contenido, clave)
                self.assertNotIn('class="avatar"', contenido, clave)
            if clave == "yprofile":
                self.assertIn("Camila Rojas", contenido)

    def test_recursos_locales(self):
        self.assertNotIn("BAKERY_BASE64", self.vista["estilos"])
        self.assertNotIn("PEOPLE_BASE64", self.vista["estilos"])
        self.assertIn("data:image/webp;base64,", self.vista["estilos"])
        self.assertTrue(self.vista["fuente"].startswith("d09GMg"))

    def test_presentacion(self):
        import json
        from sipi.interfaz import leer
        pasos = json.loads(leer("datos/presentacion.json"))
        self.assertEqual(len(pasos), 4)
        for paso in pasos:
            self.assertIn(paso["destino"], self.rutas.vistas)
        self.assertEqual(self.vista["contenido"].count("data-presentar="), 4)

    def test_asistente_y_restablecer(self):
        """Prompt, funcionalidad 1: Asistente en ambos roles y Restablecer demo con confirmación."""
        contenido = self.vista["contenido"]
        self.assertIn("data-asistente", contenido)
        self.assertIn('class="asistente"', contenido)
        self.assertIn("data-reiniciar", contenido)
        self.assertIn('class="confirmar"', contenido)

    def test_rutas_duplicadas(self):
        with self.assertRaisesRegex(ValueError, "Ruta repetida"):
            construir((pyme, pyme))


if __name__ == "__main__":
    unittest.main()


class EnvTest(unittest.TestCase):
    def test_cargar_env_no_pisa_variables(self):
        import os
        import tempfile
        from pathlib import Path
        from unittest import mock

        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / ".env"
            ruta.write_text("# comentario\nSIPI_PRUEBA_A=desde-archivo\nSIPI_PRUEBA_B='otra'\nSIPI_PRUEBA_C=\n",
                            encoding="utf-8")
            with mock.patch.dict(os.environ, {"SIPI_PRUEBA_A": "ya-estaba"}):
                app.cargar_env(ruta)
                self.assertEqual(os.environ["SIPI_PRUEBA_A"], "ya-estaba")
                self.assertEqual(os.environ["SIPI_PRUEBA_B"], "otra")
                self.assertNotIn("SIPI_PRUEBA_C", os.environ)
            os.environ.pop("SIPI_PRUEBA_B", None)
