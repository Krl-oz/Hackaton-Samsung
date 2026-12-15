"""Puente entre las pantallas y el estado: sesiones separadas y errores sin caídas."""

import inspect
import unittest

import gradio as gr

from sipi.comun import acciones as a


class AccionesTest(unittest.TestCase):
    def setUp(self):
        a._sesiones.clear()

    def test_firma_que_entiende_gradio(self):
        for fn in a.acciones:
            with self.subTest(fn.__name__):
                parametros = inspect.signature(fn).parameters
                self.assertEqual(list(parametros), ["datos", "request"])
                self.assertIs(parametros["request"].annotation, gr.Request)
                self.assertTrue(fn.__name__.startswith("sipi_"))

    def test_guion_completo(self):
        s = {"sesion": "pestana-1"}
        mazo = a.sipi_mazo_joven({**s, "joven_id": "camila"})
        self.assertTrue(mazo["ok"])
        self.assertEqual(mazo["tarjetas"][0]["oportunidad"]["id"], "ds-catalogo")
        r = a.sipi_completar_curso({**s, "joven_id": "camila", "habilidad": "Excel intermedio",
                                    "oportunidad_id": "ds-catalogo"})
        self.assertEqual((r["antes"], r["match"]["puntaje"]), (71, 100))
        explicacion = a.sipi_explicar_match({**s, "joven_id": "camila", "oportunidad_id": "ds-catalogo"})
        self.assertTrue(explicacion["ok"])
        self.assertIsNone(a.sipi_decidir({**s, "joven_id": "camila", "oportunidad_id": "ds-catalogo",
                                          "de": "joven", "si": True})["match"])
        self.assertEqual([t["nombre"] for t in a.sipi_mazo_pyme(s)["tarjetas"]], ["Camila R."])
        match = a.sipi_decidir({**s, "joven_id": "camila", "oportunidad_id": "ds-catalogo",
                                "de": "pyme", "si": True})["match"]
        self.assertEqual(match["nombre"], "Camila Rojas")
        self.assertTrue(a.sipi_agendar({**s, "match_id": match["match"]["id"], "fecha_hora": "2026-12-18T10:30"})["ok"])
        self.assertEqual(len(a.sipi_mis_matches({**s, "joven_id": "camila"})["matches"]), 1)

    def test_fotos_distingue_perfiles_y_postulantes(self):
        s = {"sesion": "prueba-fotos", "oportunidad_id": "ds-fotos"}
        r = a.sipi_mazo_pyme(s)
        self.assertGreater(r["compatibles"], 0)
        self.assertEqual(r["tarjetas"], [])
        self.assertNotIn("joven_id", str(r))
        self.assertFalse(a.sipi_decidir({**s, "joven_id":"camila", "de":"pyme", "si":True})["ok"])
        a.sipi_decidir({**s, "joven_id":"camila", "de":"joven", "si":True})
        self.assertEqual([t["nombre"] for t in a.sipi_mazo_pyme(s)["tarjetas"]], ["Camila R."])
        self.assertEqual(a.sipi_mazo_pyme({**s,"sesion":"otra-fotos"})["tarjetas"], [])

    def test_pestanas_separadas(self):
        a.sipi_decidir({"sesion": "A", "joven_id": "camila", "oportunidad_id": "ds-catalogo", "de": "joven", "si": True})
        self.assertEqual(len(a.sipi_mazo_pyme({"sesion": "A"})["tarjetas"]), 1)
        self.assertEqual(a.sipi_mazo_pyme({"sesion": "B"})["tarjetas"], [])

    def test_errores_como_mensajes(self):
        r = a.sipi_decidir({"sesion": "x", "joven_id": "camila", "oportunidad_id": "ds-catalogo", "de": "pyme", "si": True})
        self.assertEqual(r, {"ok": False, "error": "La pyme solo puede responder a quien mostró interés."})
        self.assertFalse(a.sipi_match({"sesion": "x"})["ok"])
        self.assertFalse(a.sipi_publicar({"sesion": "x", "tipo": "microproyecto", "titulo": "Gratis", "pago_clp": 0})["ok"])
        self.assertTrue(a.sipi_mazo_joven(["no", "es", "dict"])["ok"])

    def test_publicar_y_restablecer(self):
        s = {"sesion": "p"}
        nueva = a.sipi_publicar({**s, "tipo": "microproyecto", "titulo": "Fotos de temporada", "pago_clp": "50000",
                                 "plazo_semanas": "1", "entregable": "10 fotos", "obligatorias": ["Canva"]})
        self.assertTrue(nueva["ok"])
        ids = [t["oportunidad"]["id"] for t in a.sipi_mazo_joven({**s, "joven_id": "camila"})["tarjetas"]]
        self.assertIn(nueva["oportunidad"]["id"], ids)
        a.sipi_restablecer({**s, "avanzado": True})
        ficha = a.sipi_mis_matches({**s, "joven_id": "camila"})["matches"][0]
        self.assertEqual(ficha["microproyecto"]["estado"], "entregado")
        aprobado = a.sipi_microproyecto({**s, "match_id": ficha["match"]["id"], "paso": "aprobar"})
        self.assertEqual(aprobado["ficha"]["microproyecto"]["estado"], "aprobado")
        self.assertEqual(len(a.sipi_mis_matches({**s, "joven_id": "camila"})["portafolio"]), 1)

    def test_limite_de_sesiones(self):
        for i in range(a.MAX_SESIONES + 5):
            a.sipi_modo_ia({"sesion": f"s{i}"})
        self.assertEqual(len(a._sesiones), a.MAX_SESIONES)


if __name__ == "__main__":
    unittest.main()
