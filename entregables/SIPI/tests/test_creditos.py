"""Créditos: el joven parte con 10 gratis y gana al aprender; la pyme paga por función."""

import os

os.environ["ANTHROPIC_API_KEY"] = ""  # Las pruebas nunca llaman a la API real.

import unittest

from sipi import fondos
from sipi.comun import acciones as a
from sipi.comun import creditos
from sipi.comun.estado import nuevo_estado
from tests.test_acciones import carpeta_temporal


class CreditosTest(unittest.TestCase):
    def setUp(self):
        a._sesiones.clear()
        self.carpeta = carpeta_temporal(self)
        self.s = {"sesion": "creditos"}

    def test_saldo_inicial_en_cada_respuesta(self):
        r = a.sipi_creditos(self.s)
        self.assertEqual(r["creditos"], {"joven": 10, "pyme": 20})
        self.assertEqual(a.sipi_mazo_joven(self.s)["creditos"], {"joven": 10, "pyme": 20})
        self.assertEqual(r["costos"]["sipi_publicar"], {"cuenta": "pyme", "costo": 5})

    def test_demo_cobra_a_la_pyme_y_premia_al_joven(self):
        s = self.s
        r = a.sipi_completar_curso({**s, "joven_id": "camila", "habilidad": "Excel intermedio",
                                    "oportunidad_id": "ds-catalogo"})
        self.assertEqual((r["premio"], r["creditos"]["joven"]), (2, 12))
        repetido = a.sipi_completar_curso({**s, "joven_id": "camila", "habilidad": "Excel intermedio"})
        self.assertEqual((repetido["premio"], repetido["creditos"]["joven"]), (0, 12))
        a.sipi_decidir({**s, "joven_id": "camila", "oportunidad_id": "ds-catalogo", "de": "joven", "si": True})
        m = a.sipi_decidir({**s, "joven_id": "camila", "oportunidad_id": "ds-catalogo", "de": "pyme", "si": True})
        agendar = a.sipi_agendar({**s, "match_id": m["match"]["match"]["id"], "fecha_hora": "2026-12-18T10:30"})
        self.assertEqual((agendar["costo"], agendar["creditos"]["pyme"]), (1, 19))
        borrador = fondos.sipi_borrador_postulacion({**s, "id": "sue", "negocio": {}})
        self.assertTrue(borrador["ok"])
        self.assertEqual(borrador["creditos"]["pyme"], 16)

    def test_sin_saldo_no_cobra_ni_ejecuta(self):
        s = self.s
        datos = {**s, "tipo": "microproyecto", "titulo": "Fotos", "pago_clp": "50000", "plazo_semanas": "1",
                 "entregable": "10 fotos", "obligatorias": ["Canva"]}
        for _ in range(4):  # 4 × 5 = 20 créditos del paquete Inicio.
            self.assertTrue(a.sipi_publicar(datos)["ok"])
        r = a.sipi_publicar(datos)
        self.assertFalse(r["ok"])
        self.assertIn("créditos", r["error"])
        publicadas = a.sipi_ofertas_pyme(s)
        self.assertEqual(publicadas["creditos"]["pyme"], 0)
        self.assertEqual(sum(o["titulo"] == "Fotos" for o in publicadas["ofertas"]), 4)

    def test_error_de_la_accion_no_cobra(self):
        r = a.sipi_publicar({**self.s, "tipo": "microproyecto", "titulo": "Gratis", "pago_clp": 0})
        self.assertFalse(r["ok"])
        self.assertEqual(a.sipi_creditos(self.s)["creditos"]["pyme"], 20)

    def test_aprobar_microproyecto_da_5(self):
        s = self.s
        a.sipi_restablecer({**s, "avanzado": True})
        ficha = a.sipi_mis_matches({**s, "joven_id": "camila"})["matches"][0]
        antes = a.sipi_creditos(s)["creditos"]["joven"]
        r = a.sipi_microproyecto({**s, "match_id": ficha["match"]["id"], "paso": "aprobar"})
        self.assertEqual((r["premio"], r["creditos"]["joven"]), (5, antes + 5))

    def test_restablecer_recarga_y_se_guarda(self):
        e = nuevo_estado()
        e.cobrar("pyme", "dulce-sur", 3)
        copia = type(e).desde_dict(e.a_dict())
        self.assertEqual(copia.saldo("pyme", "dulce-sur"), 17)
        a.sipi_publicar({**self.s, "tipo": "microproyecto", "titulo": "Fotos", "pago_clp": "50000",
                         "plazo_semanas": "1", "entregable": "10 fotos", "obligatorias": ["Canva"]})
        self.assertEqual(a.sipi_restablecer(self.s)["creditos"], creditos.INICIALES)


if __name__ == "__main__":
    unittest.main()
