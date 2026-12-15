"""Entrevista simulada: del «Me interesa» a la práctica adaptada a esa pyme."""

import os

os.environ["ANTHROPIC_API_KEY"] = ""  # Las pruebas nunca llaman a la API real.

import unittest
from pathlib import Path

from sipi import entrevista
from sipi.comun import acciones as a
from tests.test_acciones import carpeta_temporal


class EntrevistaTest(unittest.TestCase):
    def setUp(self):
        a._sesiones.clear()
        carpeta_temporal(self)
        self.s = {"sesion": "entrevista", "joven_id": "camila"}

    def test_lo_que_interesa_va_primero(self):
        a.sipi_decidir({**self.s, "oportunidad_id": "ds-catalogo", "de": "joven", "si": True})
        r = entrevista.sipi_entrevistas_joven(self.s)
        self.assertTrue(r["ok"])
        self.assertEqual((r["oportunidades"][0]["id"], r["oportunidades"][0]["interesa"]), ("ds-catalogo", True))
        self.assertEqual(r["oportunidades"][0]["pyme"], "Dulce Sur")

    def test_practica_completa_de_dulce_sur(self):
        p = a.sipi_preguntas_entrevista({**self.s, "oportunidad_id": "ds-catalogo"})
        self.assertTrue(p["ok"])
        textos = [x["texto"] for x in p["datos"]["preguntas"]]
        self.assertTrue(any("Dulce Sur" in t for t in textos))
        self.assertEqual(p["creditos"]["joven"], 7)  # La entrevista cuesta 3.
        retro = a.sipi_retro_entrevista({**self.s, "oportunidad_id": "ds-catalogo", "pregunta": textos[0],
                                         "respuesta": "Primero ordeno los pedidos en una planilla por fecha."})
        self.assertTrue(retro["ok"])
        self.assertTrue({"bien", "mejorar", "respuesta_modelo", "puntaje"} <= set(retro["datos"]))

    def test_registrada_en_la_app(self):
        app = Path(__file__).resolve().parents[1] / "app.py"
        self.assertIn("entrevista,", app.read_text(encoding="utf-8"))
        self.assertIn("entrevista", entrevista.menu)


if __name__ == "__main__":
    unittest.main()
