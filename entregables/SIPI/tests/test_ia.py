"""La IA siempre responde, con o sin clave. Estas pruebas no llaman a la API real."""

import json
import os
import unittest
from types import SimpleNamespace
from unittest import mock

from sipi.comun import ia
from sipi.comun.estado import nuevo_estado


def respuesta_falsa(texto, stop="end_turn"):
    bloque = SimpleNamespace(type="text", text=texto)
    return SimpleNamespace(stop_reason=stop, content=[bloque])


class IATest(unittest.TestCase):
    def setUp(self):
        self.e = nuevo_estado()
        self.camila = self.e.jovenes["camila"]
        self.oferta = self.e.oportunidades["ds-catalogo"]
        self.pyme = self.e.pymes["dulce-sur"]
        self.r = self.e.match_de("camila", "ds-catalogo")
        entorno = mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": ""})
        entorno.start()
        self.addCleanup(entorno.stop)

    def todas(self):
        return {
            "explicacion": (ia.explicar_match(self.camila, self.oferta, self.r), ia.ESQUEMA_EXPLICACION),
            "cv": (ia.revisar_cv("CV de Camila", consentimiento=True), ia.ESQUEMA_CV),
            "diagnostico": (ia.diagnosticar_pyme(self.pyme, {"problema": "Ordenar pedidos"}), ia.ESQUEMA_DIAGNOSTICO),
            "postulacion": (ia.borrador_postulacion(self.pyme, "Programa de ejemplo"), ia.ESQUEMA_POSTULACION),
            "preguntas": (ia.preguntas_entrevista(self.pyme, self.oferta, self.camila, self.r), ia.ESQUEMA_PREGUNTAS),
            "cv_oferta": (ia.cv_para_oferta(self.camila, self.oferta, self.pyme, self.r, [], self.e.recursos), ia.ESQUEMA_CV_OFERTA),
            "retro": (ia.retroalimentar_respuesta("¿Cómo ordenas 30 pedidos?", "Haría una planilla con prioridad por fecha de retiro", self.camila, self.oferta), ia.ESQUEMA_RETRO),
        }

    def test_sin_clave_todo_responde_en_modo_demo(self):
        for nombre, (resultado, esquema) in self.todas().items():
            with self.subTest(nombre):
                self.assertTrue(resultado["modo_demo"])
                datos = resultado["datos"]
                if nombre == "cv_oferta":
                    # SIPI añade estos campos locales después de validar la salida de la IA.
                    datos = datos.copy()
                    for campo in ("nombre", "oportunidad", "pyme", "brechas", "quitadas"):
                        datos.pop(campo)
                self.assertTrue(ia._valida(datos, esquema))

    def test_guion_de_la_demo(self):
        cv = ia.revisar_cv("...", True)["datos"]
        self.assertEqual(cv["puntaje"], 58)
        self.assertEqual(len(cv["mejoras"]), 4)
        self.assertIn("Gestioné la cuenta de Instagram del emprendimiento familiar.",
                      [m["despues"] for m in cv["mejoras"]])
        diag = ia.diagnosticar_pyme(self.pyme, {})["datos"]
        self.assertEqual(diag["acciones"][0]["oferta"]["pago_clp"], 120000)
        explicacion = ia.explicar_match(self.camila, self.oferta, self.r)["datos"]
        self.assertEqual(explicacion["brecha"], "Excel intermedio")
        preguntas = [p["texto"] for p in ia.preguntas_entrevista(self.pyme, self.oferta, self.camila, self.r)["datos"]["preguntas"]]
        self.assertIn("Un sábado llegan 30 pedidos por WhatsApp, ¿cómo los ordenas?", preguntas)

    def test_entrevista_cambia_segun_la_pyme(self):
        otra = self.e.oportunidades["ep-inventario"]
        r = self.e.match_de("camila", otra.id)
        a = ia.preguntas_entrevista(self.pyme, self.oferta, self.camila, self.r)["datos"]
        b = ia.preguntas_entrevista(self.e.pymes["el-perno"], otra, self.camila, r)["datos"]
        self.assertNotEqual(a, b)
        self.assertLessEqual(len(a["preguntas"]), 5)

    def test_cv_requiere_consentimiento(self):
        with self.assertRaises(PermissionError):
            ia.revisar_cv("texto", consentimiento=False)

    def test_con_clave_usa_la_ia(self):
        valido = {"explicacion": "x", "cumplido": "Instagram", "brecha": "Excel intermedio",
                  "desconocido": "", "siguiente_paso": "Ver recurso"}
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "prueba"}), \
             mock.patch("anthropic.Anthropic") as cliente:
            cliente.return_value.beta.messages.create.return_value = respuesta_falsa(json.dumps(valido))
            resultado = ia.explicar_match(self.camila, self.oferta, self.r)
            kwargs = cliente.return_value.beta.messages.create.call_args.kwargs
        self.assertFalse(resultado["modo_demo"])
        self.assertEqual(resultado["datos"], valido)
        self.assertEqual(kwargs["model"], ia.MODELO)
        self.assertIn("<datos>", kwargs["messages"][0]["content"])
        self.assertNotIn("Camila Rojas", kwargs["messages"][0]["content"])

    def test_fallas_de_la_api_usan_respaldo(self):
        casos = {
            "excepcion": dict(side_effect=TimeoutError("lento")),
            "json_roto": dict(return_value=respuesta_falsa("{no es json")),
            "esquema": dict(return_value=respuesta_falsa(json.dumps({"explicacion": 1}))),
            "corte": dict(return_value=respuesta_falsa("{}", stop="max_tokens")),
        }
        for nombre, config in casos.items():
            with self.subTest(nombre), mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "prueba"}), \
                 mock.patch("anthropic.Anthropic") as cliente, self.assertLogs("sipi.comun.ia", "WARNING"):
                cliente.return_value.beta.messages.create.configure_mock(**config)
                resultado = ia.explicar_match(self.camila, self.oferta, self.r)
                self.assertTrue(resultado["modo_demo"])

    def test_cv_para_oferta_guion(self):
        cv = ia.cv_para_oferta(self.camila, self.oferta, self.pyme, self.r, [], self.e.recursos)["datos"]
        self.assertEqual(cv["habilidades"][0], "Instagram")
        self.assertIn("Dulce Sur", cv["resumen"])
        self.assertEqual([b["habilidad"] for b in cv["brechas"]], ["Excel intermedio"])
        self.assertTrue(cv["brechas"][0]["recursos"][0]["enlace"].startswith("https://"))
        self.assertNotIn("Excel intermedio", cv["habilidades"])

    def test_cv_para_oferta_respaldo_por_plantilla(self):
        tomas, oferta = self.e.jovenes["tomas"], self.e.oportunidades["dl-inventario"]
        pyme = self.e.pymes[oferta.pyme_id]
        cv = ia.cv_para_oferta(tomas, oferta, pyme, self.e.match_de("tomas", oferta.id), [], self.e.recursos)["datos"]
        self.assertEqual(cv["habilidades"][0], "Excel intermedio")  # Lo que pide la oferta, primero.
        self.assertIn(pyme.nombre, cv["resumen"])
        self.assertEqual(cv["brechas"], [{"habilidad": "Análisis de datos", "recursos": cv["brechas"][0]["recursos"]}])
        # Después del curso ya no es brecha y sube al CV.
        self.e.completar_curso("camila", "Excel intermedio")
        camila = ia.cv_para_oferta(self.camila, self.oferta, self.pyme, self.e.match_de("camila", "ds-catalogo"),
                                   [], self.e.recursos)["datos"]
        self.assertEqual(camila["brechas"], [])
        self.assertIn("Excel intermedio", camila["habilidades"][:2])

    def test_cv_para_oferta_no_inventa(self):
        inventado = {"resumen": "x", "habilidades": ["Instagram", "Excel intermedio", "Photoshop"],
                     "proyectos": [], "palabras_clave": ["Excel intermedio", "Instagram", "Photoshop"],
                     "cambios": []}
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "prueba"}), \
             mock.patch("anthropic.Anthropic") as cliente:
            cliente.return_value.beta.messages.create.return_value = respuesta_falsa(json.dumps(inventado))
            salida = ia.cv_para_oferta(self.camila, self.oferta, self.pyme, self.r, [], self.e.recursos)
            enviado = cliente.return_value.beta.messages.create.call_args.kwargs["messages"][0]["content"]
        cv = salida["datos"]
        self.assertFalse(salida["modo_demo"])
        self.assertEqual(cv["habilidades"], ["Instagram"])
        self.assertEqual(cv["palabras_clave"], ["Instagram"])
        self.assertEqual(cv["quitadas"], ["Excel intermedio", "Photoshop"])
        self.assertEqual(cv["brechas"][0]["habilidad"], "Excel intermedio")
        for dato in ("Camila Rojas", "femenino", "chilena"):
            self.assertNotIn(dato, enviado)

    def test_interruptor_off(self):
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "prueba", "SIPI_IA": "off"}):
            self.assertFalse(ia.ia_disponible())

    def test_perfil_estricto_y_respuestas_sin_campos_protegidos(self):
        invalido = {**ia.CV_CAMILA, "perfil": {**ia.CV_CAMILA["perfil"], "edad": 22}}
        self.assertFalse(ia._valida(invalido, ia.ESQUEMA_CV))
        respuestas = {"negocio": {"género": "ejemplo", "edad": 22, "nacionalidad": "ejemplo",
                                  "comuna": "ejemplo", "problema": "2 años de experiencia"}}
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "prueba"}), mock.patch("anthropic.Anthropic") as cliente:
            cliente.return_value.beta.messages.create.return_value = respuesta_falsa(json.dumps(ia.DIAGNOSTICO_DULCE_SUR))
            ia.diagnosticar_pyme(self.pyme, respuestas)
            enviado = cliente.return_value.beta.messages.create.call_args.kwargs["messages"][0]["content"]
        self.assertIn('"negocio": {"problema": "2 años de experiencia"}', enviado)

    def test_respaldo_no_mezcla_resultados_entre_sesiones(self):
        primero = ia.cv_para_oferta(self.camila, self.oferta, self.pyme, self.r)["datos"]
        self.camila.nombre = "Otra Persona"
        ia.cv_para_oferta(self.camila, self.oferta, self.pyme, self.r)
        self.assertEqual(primero["nombre"], "Camila Rojas")


if __name__ == "__main__":
    unittest.main()
