"""Contratos de IA en las pantallas, sin llamadas externas."""
import unittest
from unittest.mock import patch

from sipi.comun import ia
from sipi.fondos import fondos_claude
from sipi.joven import joven_orientacion
from sipi.pyme import pyme_asistente, pyme_mejorar, pyme_plan
from sipi.pyme.asistente import DULCE_SUR


class PantallasClaude(unittest.TestCase):
    def test_cv_requiere_consentimiento_explicito(self):
        with patch.object(ia, "revisar_cv") as revisar:
            for valor in (False, None, "true", 1):
                r = joven_orientacion({"tipo": "cv", "texto": "CV", "consentimiento": valor})
                self.assertFalse(r["ok"])
            revisar.assert_not_called()

    @patch.object(ia, "ia_disponible", return_value=False)
    def test_sin_clave_no_hay_contenido_simulado(self, _):
        casos = [
            (pyme_asistente, {"confirmar": True, "respuestas": DULCE_SUR}),
            (pyme_plan, {"respuestas": DULCE_SUR}),
            (pyme_mejorar, {"oferta": {"titulo": "Ayudante"}}),
            (fondos_claude, {"id": "crece", "negocio": DULCE_SUR}),
            (joven_orientacion, {"tipo": "cv", "texto": "CV", "consentimiento": True}),
            (joven_orientacion, {"tipo": "chat", "texto": "Hola"}),
            (joven_orientacion, {"tipo": "preguntas", "id": "ds-catalogo"}),
            (joven_orientacion, {"tipo": "evaluar", "pregunta": "¿Por qué?", "texto": "Me gusta", "id": "ds-catalogo"}),
        ]
        for fn, datos in casos:
            with self.subTest(fn=fn.__name__, tipo=datos.get("tipo")):
                r = fn(datos)
                self.assertFalse(r["ok"])
                self.assertIn("Claude", r["error"])
                self.assertNotIn("datos", r)

    def test_error_no_se_filtra(self):
        with patch.object(ia, "ia_disponible", return_value=True), patch("anthropic.Anthropic") as cliente:
            cliente.return_value.beta.messages.create.side_effect = TimeoutError("texto privado")
            with self.assertLogs("sipi.comun.ia", "WARNING") as mensajes:
                r = pyme_mejorar({"oferta": {"titulo": "Asistente"}})
            self.assertFalse(r["ok"])
            self.assertIn("tiempo", r["error"])
            self.assertNotIn("texto privado", str(mensajes.output) + str(r))
            self.assertEqual(cliente.call_args.kwargs["timeout"], 40)
