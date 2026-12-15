"""Puente entre las pantallas y el estado: sesiones separadas y errores sin caídas."""

import os

# Las pruebas nunca llaman a la API real, aunque haya clave en .env o en el entorno.
os.environ["ANTHROPIC_API_KEY"] = ""

import inspect
from concurrent.futures import ThreadPoolExecutor
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import gradio as gr

from sipi.comun import acciones as a


def carpeta_temporal(prueba: unittest.TestCase) -> Path:
    tmp = tempfile.TemporaryDirectory()
    prueba.addCleanup(tmp.cleanup)
    parche = mock.patch.object(a, "CARPETA", Path(tmp.name))
    parche.start()
    prueba.addCleanup(parche.stop)
    return Path(tmp.name)


class AccionesTest(unittest.TestCase):
    def setUp(self):
        a._sesiones.clear()
        self.carpeta = carpeta_temporal(self)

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

    def test_pestanas_separadas(self):
        a.sipi_decidir({"sesion": "A", "joven_id": "camila", "oportunidad_id": "ds-catalogo", "de": "joven", "si": True})
        self.assertEqual(len(a.sipi_mazo_pyme({"sesion": "A"})["tarjetas"]), 1)
        self.assertEqual(a.sipi_mazo_pyme({"sesion": "B"})["tarjetas"], [])

    def test_errores_como_mensajes(self):
        r = a.sipi_decidir({"sesion": "x", "joven_id": "camila", "oportunidad_id": "ds-catalogo", "de": "pyme", "si": True})
        self.assertFalse(r["ok"])
        self.assertIn("mostró interés", r["error"])
        self.assertEqual(r["creditos"], {"joven": 10, "pyme": 20})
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

    def test_desalojar_de_memoria_conserva_saldo_en_disco(self):
        with mock.patch.object(a, "MAX_SESIONES", 1):
            a.sipi_borrador_fondos({"sesion": "A", "id": "crece"})
            a.sipi_creditos({"sesion": "B"})
            self.assertNotIn("A", a._sesiones)
            self.assertEqual(a.sipi_creditos({"sesion": "A"})["creditos"]["pyme"], 17)

    def test_portafolio_muestra_el_alza_del_match(self):
        """Paso 4: la evidencia aprobada aparece y sube el match de un empleo junior."""
        a.sipi_preparar_paso({"sesion": "p2", "paso": 2})
        self.assertEqual(a.sipi_mis_matches({"sesion": "p2"})["impacto"], [])
        a.sipi_preparar_paso({"sesion": "p4", "paso": 4})
        r = a.sipi_mis_matches({"sesion": "p4"})
        self.assertEqual([x["revisado_por"] for x in r["portafolio"]], ["Dulce Sur"])
        alza = r["impacto"][0]
        self.assertEqual(alza["oportunidad_id"], "ep-marketing")
        self.assertGreater(alza["ahora"], alza["antes"])

    def test_agendar_dos_veces_cobra_una_reunion(self):
        a.sipi_preparar_paso({"sesion": "zoom", "paso": 3})
        a.sipi_decidir({"sesion": "zoom", "joven_id": "camila", "oportunidad_id": "ds-catalogo",
                        "de": "pyme", "si": True})
        datos = {"sesion": "zoom", "match_id": "camila:ds-catalogo", "fecha_hora": "2026-12-18T10:30"}
        self.assertFalse(a.sipi_agendar({**datos, "fecha_hora": "2026-12-18"})["ok"])
        with ThreadPoolExecutor(max_workers=2) as pool:
            resultados = list(pool.map(a.sipi_agendar, [datos, datos]))
        self.assertTrue(all(r["ok"] for r in resultados))
        self.assertEqual(sum("gasto" in r for r in resultados), 1)
        a._sesiones.clear()
        self.assertEqual(a.sipi_creditos(datos)["creditos"]["pyme"], 11)

    def test_publicacion_invalida_no_cobra_ni_rompe_el_mazo(self):
        for campo in ({"activa": False}, {"modalidad": "otra"}, {"tipo": "otro"}, {"obligatorias": "Excel"}):
            r = a.sipi_publicar({"sesion": "p", "tipo": "empleo", "titulo": "Apoyo", **campo})
            self.assertFalse(r["ok"])
            self.assertEqual(r["creditos"]["pyme"], 20)
        self.assertTrue(a.sipi_mazo_joven({"sesion": "p"})["ok"])

    def test_curso_del_catalogo_suma_solo_una_vez(self):
        d = {"sesion": "curso", "joven_id": "camila"}
        self.assertFalse(a.sipi_completar_curso({**d, "habilidad": "Inventada"})["ok"])
        for habilidad in ("Excel intermedio", " EXCEL   intermedio "):
            r = a.sipi_completar_curso({**d, "habilidad": habilidad})
            self.assertTrue(r["ok"])
            self.assertEqual(r["creditos"]["joven"], 12)


if __name__ == "__main__":
    unittest.main()


@mock.patch.dict(os.environ, {"SIPI_IA": "off"})
class AccionesIATest(unittest.TestCase):
    """Sin clave (o con SIPI_IA=off) todas responden en modo demo, nunca con un error."""

    def setUp(self):
        a._sesiones.clear()
        carpeta_temporal(self)
        self.s = {"sesion": "ia"}

    def test_chat_por_rol(self):
        pyme = a.sipi_chat({**self.s, "rol": "pyme", "historial": [
            {"de": "usuario", "texto": "No sé a quién contratar"}]})
        self.assertTrue(pyme["ok"])
        self.assertTrue(pyme["modo_demo"])
        self.assertIn("microproyecto", pyme["datos"]["mensaje"])
        self.assertEqual(pyme["datos"]["accion_sugerida"], "diagnosis")

        joven = a.sipi_chat({**self.s, "rol": "joven", "historial": [
            {"de": "usuario", "texto": "¿Por qué aparece 71 %?"}]})
        self.assertIn("Excel intermedio", joven["datos"]["mensaje"])

        # Cada respuesta rápida lleva a algo concreto, sin pasos genéricos.
        destinos = {("pyme", "Sí, ver el borrador"): "diagnosis",
                    ("pyme", "Ver cuánto me cuesta contratar"): "budget",
                    ("joven", "Ver recurso"): "learn", ("joven", "Ver oportunidades"): "jobs"}
        for (rol, texto), destino in destinos.items():
            r = a.sipi_chat({**self.s, "rol": rol, "historial": [{"de": "usuario", "texto": texto}]})
            self.assertEqual(r["datos"]["accion_sugerida"], destino, texto)

        # Con la lista de pantallas del rol, una sugerencia que no existe se descarta.
        r = a.sipi_chat({**self.s, "rol": "pyme", "pantallas": {"chat": "Asistente"},
                         "historial": [{"de": "usuario", "texto": "Sí, ver el borrador"}]})
        self.assertEqual(r["datos"]["accion_sugerida"], "")

        saludo = a.sipi_chat({**self.s, "rol": "joven"})
        self.assertTrue(saludo["datos"]["opciones"])
        self.assertFalse(a.sipi_chat({**self.s, "rol": "admin"})["ok"])

    def test_cv_pide_consentimiento(self):
        sin = a.sipi_revisar_cv({**self.s, "texto": "Camila Rojas"})
        self.assertFalse(sin["ok"])
        self.assertIn("autorización", sin["error"])
        con = a.sipi_revisar_cv({**self.s, "texto": "Camila Rojas", "consentimiento": True})
        self.assertTrue(con["ok"])
        self.assertEqual(con["datos"]["puntaje"], 58)
        self.assertFalse(a.sipi_revisar_cv({**self.s, "texto": "  ", "consentimiento": True})["ok"])

    def test_datos_privados_y_cv_por_chat_no_salen_ni_cobran(self):
        with mock.patch("anthropic.Anthropic") as cliente, mock.patch.object(a.ia, "ia_disponible", return_value=True):
            for texto in ("Tengo 22 años", "Género: femenino", "Comuna: Santiago", "Nacionalidad: chilena"):
                r = a.sipi_revisar_cv({**self.s, "texto": texto, "consentimiento": True})
                self.assertFalse(r["ok"])
                self.assertEqual(r["creditos"]["joven"], 10)
            for texto in ("Mi CV: experiencia en redes", "Tengo 22 años"):
                r = a.sipi_chat({**self.s, "rol": "joven", "historial": [{"de": "usuario", "texto": texto}]})
                self.assertFalse(r["ok"])
            cliente.assert_not_called()

    def test_respaldo_no_pisa_perfil_anterior(self):
        joven = a.estado_de("ia").jovenes["camila"]
        joven.perfil_cv = {"habilidades": ["Python"], "proyectos": ["Mi proyecto"]}
        r = a.sipi_revisar_cv({**self.s, "texto": "Ejemplo", "consentimiento": True})
        self.assertFalse(r["guardado"])
        cv = a.sipi_cv_para_oferta({**self.s, "oportunidad_id": "ds-catalogo"})["datos"]
        self.assertIn("Python", cv["habilidades"])
        self.assertIn("Mi proyecto", cv["proyectos"])

    def test_cv_guarda_el_perfil_no_el_texto(self):
        texto = "Camila Rojas, Pasaje Secreto 123, teléfono 5551234"
        r = a.sipi_revisar_cv({**self.s, "texto": texto, "consentimiento": True})
        self.assertTrue(r["guardado"])
        estado = a.estado_de(self.s["sesion"])
        self.assertEqual(estado.jovenes["camila"].perfil_cv["habilidades"], ["Canva", "Instagram", "Excel básico"])
        self.assertNotIn("Pasaje Secreto", json.dumps(estado.a_dict(), ensure_ascii=False))
        # En modo demo el CV de ejemplo es de Camila: no se le pone a otro joven.
        otro = a.sipi_revisar_cv({**self.s, "joven_id": "tomas", "texto": "CV de Tomás", "consentimiento": True})
        self.assertFalse(otro["guardado"])
        self.assertIsNone(estado.jovenes["tomas"].perfil_cv)

    def test_cv_para_oferta(self):
        r = a.sipi_cv_para_oferta({**self.s, "oportunidad_id": "ds-catalogo"})
        self.assertTrue(r["ok"])
        self.assertEqual(r["datos"]["pyme"], "Dulce Sur")
        self.assertEqual(r["datos"]["brechas"][0]["habilidad"], "Excel intermedio")
        self.assertFalse(a.sipi_cv_para_oferta({**self.s, "oportunidad_id": "no-existe"})["ok"])

    def test_creditos(self):
        # Una acción fallida no cobra.
        sin = a.sipi_revisar_cv({**self.s, "texto": "CV", "consentimiento": False})
        self.assertNotIn("gasto", sin)
        r = a.sipi_revisar_cv({**self.s, "texto": "CV", "consentimiento": True})
        self.assertEqual(r["gasto"], {"rol": "joven", "creditos": 1, "concepto": "revisar_cv"})
        self.assertEqual(r["creditos"], {"joven": 9, "pyme": 20})
        for _ in range(3):
            self.assertTrue(a.sipi_preguntas_entrevista({**self.s, "oportunidad_id": "ds-catalogo"})["ok"])
        sin_saldo = a.sipi_cv_para_oferta({**self.s, "oportunidad_id": "ds-catalogo"})
        self.assertFalse(sin_saldo["ok"])
        self.assertIn("Te faltan créditos", sin_saldo["error"])
        # Completar un curso suma 2 y lo avisa.
        curso = a.sipi_completar_curso({**self.s, "joven_id": "camila", "habilidad": "Excel intermedio"})
        self.assertEqual(curso["ganancia"], {"joven": 2})
        self.assertEqual(curso["creditos"]["joven"], 2)
        self.assertTrue(a.sipi_cv_para_oferta({**self.s, "oportunidad_id": "ds-catalogo"})["ok"])
        # Pyme: el borrador cobra solo cuando se termina de preparar.
        fondos = a.sipi_borrador_fondos({**self.s, "id": "crece", "negocio": {"nombre": "Dulce Sur"}})
        self.assertTrue(fondos["ok"])
        self.assertIn("Dulce Sur", fondos["texto"])
        self.assertEqual(fondos["gasto"], {"rol": "pyme", "creditos": 3, "concepto": "borrador_fondos"})
        self.assertEqual(fondos["creditos"]["pyme"], 17)
        self.assertIn("costos", a.sipi_creditos(self.s))
        # Restablecer vuelve al saldo inicial sin contarlo como ganancia.
        reinicio = a.sipi_restablecer(self.s)
        self.assertEqual(reinicio["creditos"], {"joven": 10, "pyme": 20})
        self.assertNotIn("ganancia", reinicio)

    def test_borrador_fallido_no_descuenta_creditos(self):
        r = a.sipi_borrador_fondos({**self.s, "id": "desconocido"})
        self.assertFalse(r["ok"])
        self.assertEqual(r["creditos"]["pyme"], 20)
        with mock.patch.object(a, "borrador_postulacion", side_effect=RuntimeError("falló el generador")):
            with self.assertLogs(a.log, level="ERROR"):
                r = a.sipi_borrador_fondos({**self.s, "id": "crece"})
        self.assertFalse(r["ok"])
        self.assertEqual(r["creditos"]["pyme"], 20)
        self.assertNotIn("gasto", r)

    def test_borrador_concurrente_valida_saldo_antes_de_generar(self):
        a.estado_de(self.s["sesion"]).creditos["pyme"] = 3
        solicitudes = [{**self.s, "id": "crece"}, {**self.s, "id": "sue"}]
        with mock.patch.object(a, "borrador_postulacion", wraps=a.borrador_postulacion) as generar:
            with ThreadPoolExecutor(max_workers=2) as pool:
                respuestas = list(pool.map(a.sipi_borrador_fondos, solicitudes))
        generar.assert_called_once()
        self.assertEqual(sum(r["ok"] for r in respuestas), 1)
        fallo = next(r for r in respuestas if not r["ok"])
        self.assertIn("Te faltan créditos", fallo["error"])
        self.assertEqual(fallo["creditos"]["pyme"], 0)
        a._sesiones.clear()
        self.assertEqual(a.sipi_creditos(self.s)["creditos"]["pyme"], 0)

    def test_diagnostico_ofrece_el_borrador(self):
        a.sipi_preparar_paso({**self.s, "paso": 1})
        r = a.sipi_diagnosticar({**self.s, "pyme_id": "dulce-sur"})
        self.assertTrue(r["ok"])
        self.assertEqual(r["borradores"], ["ds-catalogo"])

    def test_entrevista(self):
        r = a.sipi_preguntas_entrevista({**self.s, "oportunidad_id": "ds-catalogo"})
        self.assertTrue(r["ok"])
        textos = [p["texto"] for p in r["datos"]["preguntas"]]
        self.assertTrue(any("30 pedidos" in t for t in textos))
        retro = a.sipi_retro_entrevista({**self.s, "oportunidad_id": "ds-catalogo",
                                         "pregunta": textos[0], "respuesta": "Los ordeno por fecha."})
        self.assertTrue(retro["ok"])
        self.assertFalse(a.sipi_preguntas_entrevista({**self.s, "oportunidad_id": "no-existe"})["ok"])


class PrivacidadYPersistenciaTest(unittest.TestCase):
    def setUp(self):
        a._sesiones.clear()
        self.carpeta = carpeta_temporal(self)
        self.s = {"sesion": "privacidad"}

    def test_perfil_oculto_por_defecto(self):
        # Diego no dio su consentimiento: su "Me interesa" se guarda, pero la pyme no lo ve.
        r = a.sipi_decidir({**self.s, "joven_id": "diego", "oportunidad_id": "ds-catalogo", "de": "joven", "si": True})
        self.assertFalse(r["visible"])
        self.assertEqual(a.sipi_mazo_pyme({**self.s, "oportunidad_id": "ds-catalogo"})["tarjetas"], [])
        sin = a.sipi_visibilidad({**self.s, "joven_id": "diego", "visible": True})
        self.assertFalse(sin["ok"])
        con = a.sipi_visibilidad({**self.s, "joven_id": "diego", "visible": True, "consentimiento": True})
        self.assertTrue(con["visible"])
        nombres = [t["nombre"] for t in a.sipi_mazo_pyme({**self.s, "oportunidad_id": "ds-catalogo"})["tarjetas"]]
        self.assertEqual(nombres, ["Diego G."])
        # Ocultarlo no pide consentimiento.
        self.assertFalse(a.sipi_visibilidad({**self.s, "joven_id": "diego", "visible": False})["visible"])

    @mock.patch.dict(os.environ, {"SIPI_IA": "off"})
    def test_resumen_para_la_pyme(self):
        a.sipi_decidir({**self.s, "joven_id": "camila", "oportunidad_id": "ds-catalogo",
                        "de": "joven", "si": True})
        r = a.sipi_explicar_match({**self.s, "joven_id": "camila", "oportunidad_id": "ds-catalogo", "para": "pyme"})
        self.assertTrue(r["ok"])
        texto = r["datos"]["explicacion"]
        self.assertIn("71 %", texto)
        self.assertNotIn("Camila", texto)
        self.assertEqual(r["recursos"], [])
        self.assertIn("decisión es tuya", r["datos"]["siguiente_paso"])

    def test_sin_visibilidad_o_interes_no_hay_resumen_ni_match(self):
        d = {**self.s, "joven_id": "diego", "oportunidad_id": "ds-catalogo"}
        self.assertFalse(a.sipi_decidir({**d, "de": "joven", "si": "false"})["ok"])
        self.assertFalse(a.sipi_explicar_match({**d, "para": "pyme"})["ok"])
        a.sipi_decidir({**d, "de": "joven", "si": True})
        self.assertFalse(a.sipi_explicar_match({**d, "para": "pyme"})["ok"])
        self.assertFalse(a.sipi_decidir({**d, "de": "pyme", "si": True})["ok"])
        self.assertEqual(a.sipi_mis_matches(d)["matches"], [])

    def test_guarda_y_recupera_la_sesion(self):
        a.sipi_completar_curso({**self.s, "joven_id": "camila", "habilidad": "Excel intermedio",
                                "oportunidad_id": "ds-catalogo"})
        archivo = self.carpeta / "privacidad.json"
        self.assertTrue(archivo.is_file())
        a._sesiones.clear()  # Como si el servidor se reiniciara.
        r = a.sipi_match({**self.s, "joven_id": "camila", "oportunidad_id": "ds-catalogo"})
        self.assertEqual(r["match"]["puntaje"], 100)
        # Las consultas no escriben; la semilla nunca cambia.
        self.assertFalse((self.carpeta / "otra.json").exists())
        a.sipi_mazo_joven({"sesion": "otra", "joven_id": "camila"})
        self.assertFalse((self.carpeta / "otra.json").exists())

    def test_archivo_danado_vuelve_a_la_semilla(self):
        (self.carpeta / "rota.json").write_text("{no es json", encoding="utf-8")
        with self.assertLogs("sipi.comun.estado", level="WARNING"):
            r = a.sipi_match({"sesion": "rota", "joven_id": "camila", "oportunidad_id": "ds-catalogo"})
        self.assertEqual(r["match"]["puntaje"], 71)

    def test_id_de_sesion_no_sale_de_la_carpeta(self):
        a.sipi_decidir({"sesion": "../fuera", "joven_id": "camila", "oportunidad_id": "ds-catalogo",
                        "de": "joven", "si": True})
        self.assertFalse((self.carpeta.parent / "fuera.json").exists())
        self.assertEqual([x.name for x in self.carpeta.iterdir()], ["local.json"])
