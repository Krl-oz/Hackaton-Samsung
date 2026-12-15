import unittest
from unittest.mock import patch

from sipi.pyme.asistente import DULCE_SUR, pyme_asistente


class TestPyme(unittest.TestCase):
    def test_turno_claude(self):
        with patch("sipi.pyme.asistente.ia.responder_chat", return_value={
            "modo_demo": False, "datos": {"mensaje": "¿Qué necesitas?", "opciones": ["Vender"]}
        }):
            turno = pyme_asistente({})
        self.assertEqual(turno["mensaje"], "¿Qué necesitas?")
        self.assertEqual(turno["opciones"], ["Vender"])
        self.assertFalse(turno["modo_demo"])

    def test_ficha_incompleta(self):
        self.assertEqual(pyme_asistente({"confirmar": True})["campo"], "problema")

    def test_presentacion_sin_red(self):
        with patch("sipi.pyme.asistente.ia.diagnosticar_pyme") as ia:
            demo = pyme_asistente({"ejemplo": True, "confirmar": True, "presentacion": True})
            ia.assert_not_called()
        self.assertTrue(demo["modo_demo"])
        self.assertTrue(demo["resultado"]["acciones"][0]["oferta"]["titulo"])

    @patch("sipi.pyme.asistente.ia.ia_disponible", return_value=False)
    def test_confirmacion_y_edicion(self, _):
        for ficha, ejemplo in [(DULCE_SUR, True), (dict(DULCE_SUR, problema="Mejorar ventas"), False)]:
            datos = pyme_asistente({"respuestas": ficha, "confirmar": True})
            self.assertTrue(datos["ok"])
            self.assertEqual(datos["resultado"]["ejemplo"], ejemplo)
            self.assertTrue(datos["resultado"]["diagnostico"])
            self.assertTrue(datos["modo_demo"])
