import unittest
from unittest.mock import patch

from sipi.pyme.asistente import DULCE_SUR, pyme_asistente



def _perfiles_visibles(e):
    """Los perfiles de ejemplo parten ocultos (privacidad). Estas pruebas parten
    con los demás jóvenes de ejemplo ya visibles, como si hubieran aceptado."""
    for j in e.jovenes.values():
        if j.id != "camila":
            j.visible = True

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

    def test_presentacion_no_salta_validacion(self):
        with patch("sipi.pyme.asistente.ia.diagnosticar_pyme") as ia:
            r = pyme_asistente({"ejemplo": True, "confirmar": True, "presentacion": True})
            ia.assert_not_called()
        self.assertIn("error", r)
        self.assertNotIn("resultado", r)

    @patch("sipi.pyme.asistente.ia.ia_disponible", return_value=False)
    def test_sin_clave_no_hay_diagnostico_falso(self, _):
        datos = pyme_asistente({"respuestas": DULCE_SUR, "confirmar": True})
        self.assertFalse(datos["ok"])
        self.assertIn("Claude", datos["error"])
        self.assertNotIn("resultado", datos)

    def test_confirmacion_y_edicion(self):
        from sipi.comun import ia
        with patch.object(ia, "diagnosticar_pyme", return_value={"datos":ia.DIAGNOSTICO_DULCE_SUR,"modo_demo":False}) as api:
            for ficha in (DULCE_SUR, dict(DULCE_SUR, problema="Mejorar ventas")):
                datos = pyme_asistente({"respuestas": ficha, "confirmar": True})
                self.assertTrue(datos["ok"])
                self.assertEqual(api.call_args.args[1], ficha)
                self.assertTrue(datos["resultado"]["diagnostico"])
                self.assertFalse(datos["modo_demo"])

    def test_revision_con_ajustes_y_evidencia(self):
        from sipi.comun import acciones as a
        from sipi.pyme import pyme_revisiones
        s = {"sesion": "test-revision-felipe"}
        self.assertTrue(a.sipi_preparar_paso({**s, "paso": 3})["ok"])
        r = a.sipi_decidir({**s, "joven_id": "camila", "de": "pyme",
                            "oportunidad_id": "ds-catalogo", "si": True})
        mid = r["match"]["match"]["id"]
        def mover(paso, texto=""):
            return a.sipi_microproyecto({**s, "match_id": mid, "paso": paso, "texto": texto})
        self.assertTrue(mover("iniciar")["ok"])
        self.assertFalse(mover("aprobar")["ok"])
        self.assertTrue(mover("entregar", "Planilla")["ok"])
        self.assertTrue(mover("ajustes", "Agrega precios")["ok"])
        self.assertTrue(mover("entregar", "Planilla con precios")["ok"])
        ficha = next(f for f in pyme_revisiones(s)["fichas"] if f["match"]["id"] == mid)
        self.assertEqual(ficha["microproyecto"]["entrega"], "Planilla con precios")
        self.assertTrue(mover("aprobar")["ok"])
        self.assertFalse(mover("aprobar")["ok"])
        evidencias = a.sipi_mis_matches(s)["portafolio"]
        self.assertEqual(sum(e["oportunidad_id"] == "ds-catalogo" for e in evidencias), 1)

    def test_montos_cotidianos(self):
        from sipi.pyme.asistente import validar
        self.assertEqual(validar("ventas", "vendo aproximadamente tres millones"), 3000000)
        self.assertEqual(validar("presupuesto", "1,5 millones de pesos"), 1500000)
        self.assertEqual(validar("ventas", "400 mil"), 400000)
        with self.assertRaises(ValueError):
            validar("ventas", "entre dos y tres millones")

    @patch("sipi.pyme.asistente.ia.ia_disponible", return_value=False)
    def test_plan_acotado_y_oferta(self, _):
        from sipi.pyme.crecimiento import pyme_plan, pyme_mejorar
        ficha = dict(DULCE_SUR, presupuesto=30000, problema="Ordenar reservas")
        self.assertFalse(pyme_plan({"respuestas": ficha})["ok"])
        self.assertFalse(pyme_mejorar({"oferta":{"titulo":"Reservas"}})["ok"])
        self.assertFalse(pyme_plan({})["ok"])
        etapas = {k:{"costo":25000,"meta":"10 pedidos"} for k in ("30","60","90")}
        with patch("sipi.comun.ia.generar",return_value={"modo_demo":False,"datos":etapas}):
            self.assertTrue(pyme_plan({"respuestas":ficha})["ok"])
            etapas["30"]["costo"] = 40000
            self.assertFalse(pyme_plan({"respuestas":ficha})["ok"])

    def test_panel_sigue_publicacion(self):
        from sipi.pyme.crecimiento import pyme_panel
        from sipi.comun import acciones as a
        s = {"sesion":"test-panel-pyme"}
        a.sipi_preparar_paso({**s, "paso":1})
        antes = pyme_panel(s)["ofertas"]
        datos = next(o for o in a.sipi_ofertas_pyme(s)["ofertas"] if o["id"] == "ds-catalogo")
        self.assertTrue(a.sipi_publicar({**s, **datos, "activa":True})["ok"])
        self.assertEqual(pyme_panel(s)["ofertas"], antes + 1)
        a.sipi_preparar_paso({**s, "paso":3})
        self.assertGreaterEqual(pyme_panel(s)["candidatos"], 1)

    @patch("sipi.pyme.asistente.ia.ia_disponible", return_value=False)
    def test_duda_no_cambia_ficha(self, _):
        r = pyme_asistente({"respuestas":{"problema":"Reservas"}, "duda":"¿Qué es el rubro?"})
        self.assertFalse(r["ok"])
        self.assertIn("Claude", r["error"])
        self.assertNotIn("mensaje", r)


    def test_saludos_no_avanzan_ni_consultan_claude(self):
        with patch("sipi.pyme.asistente.ia.responder_chat") as chat, patch("sipi.pyme.asistente.ia.diagnosticar_pyme") as diagnostico:
            for saludo in ("hola", "¡¡HOLAAA!! 👋", "Buenos días", "hola, cómo estás?", "no sé", "gracias", "es una panadería vendo pan"):
                r = pyme_asistente({"respuestas": {"problema": saludo}})
                self.assertEqual(r["campo"], "problema")
                self.assertIn("aclaracion", r)
            r = pyme_asistente({"confirmar": True, "respuestas": dict(DULCE_SUR, problema="Hola")})
            self.assertIn("aclaracion", r)
            self.assertNotIn("resultado", r)
            chat.assert_not_called()
            diagnostico.assert_not_called()

    def test_saludo_con_necesidad_y_respuestas_breves(self):
        from sipi.pyme.asistente import validar
        self.assertEqual(validar("problema", "¡Hola! Quiero vender más"), "Quiero vender más")
        self.assertEqual(validar("problema", "No sé a quién contratar"), "No sé a quién contratar")
        self.assertEqual(validar("problema", "Ventas"), "Ventas")
        self.assertEqual(validar("region", "RM"), "RM")
        self.assertEqual(validar("digital", "ninguna"), "No uso herramientas")
        self.assertEqual(validar("ventas", 0), 0)
        self.assertEqual(pyme_asistente({"respuestas":{"problema":"Pedidos","rubro":"hola"}})["campo"], "rubro")

    def test_panaderia_sin_margen_inventado(self):
        from sipi.pyme.asistente import _pyme_para_diagnostico
        f = dict(DULCE_SUR, rubro="Panadería", region="La Cruz", equipo=2, ventas=400000)
        self.assertIsNone(_pyme_para_diagnostico(f).margen)

    def test_recomendaciones_no_son_postulaciones(self):
        from sipi.pyme.talentos import pyme_talentos
        from sipi.comun.acciones import estado_de
        datos = {"sesion": "fotos-sugeridas", "oportunidad_id": "ds-fotos"}
        e = estado_de(datos["sesion"])
        _perfiles_visibles(e)
        antes = e.a_dict()
        r = pyme_talentos(datos)
        self.assertEqual(r["perfiles"][0]["nombre"], "Diego G.")
        self.assertEqual(r["perfiles"][0]["puntaje"], 100)
        self.assertNotIn("González", str(r))
        self.assertEqual(e.mazo_pyme("ds-fotos"), [])
        self.assertEqual(antes, e.a_dict())

    def test_no_recomienda_perfiles_ocultos_sin_permiso_o_con_decision(self):
        from sipi.pyme.talentos import pyme_talentos, preferencias_talento
        from sipi.comun.acciones import estado_de
        d = {"sesion":"fotos-privacidad", "oportunidad_id":"ds-fotos"}
        e = estado_de(d["sesion"])
        _perfiles_visibles(e)
        e.jovenes["diego"].visible = False
        preferencias_talento({**d, "permitir": False})
        e.decidir("valentina", "ds-fotos", "joven", False)
        e.decidir("antonia", "ds-fotos", "joven", True)
        self.assertEqual(pyme_talentos(d)["perfiles"], [])
        self.assertEqual(len(e.mazo_pyme("ds-fotos")), 1)

    def test_sugerencias_desde_diagnostico_sin_publicar(self):
        from sipi.pyme.talentos import pyme_talentos
        from sipi.comun.acciones import estado_de
        d = {"sesion":"sugerir-antes", "borrador":{"titulo":"Fotos", "obligatorias":["Fotografía de productos"]}}
        e = estado_de(d["sesion"])
        _perfiles_visibles(e)
        cantidad = len(e.oportunidades)
        r = pyme_talentos(d)
        self.assertTrue(r["preliminar"])
        self.assertEqual([p["nombre"] for p in r["perfiles"]], ["Diego G."])
        self.assertEqual(len(e.oportunidades), cantidad)
        self.assertFalse(pyme_talentos({**d, "borrador":{"obligatorias":["Carpintería"]}})["perfiles"])

    def test_planilla_en_lenguaje_natural(self):
        from sipi.pyme.talentos import pyme_talentos
        from sipi.comun.match import tiene
        self.assertTrue(tiene(["Excel básico"], "Conocimientos básicos de planilla de cálculo"))
        self.assertTrue(tiene(["Excel avanzado"], "Manejo intermedio de Excel"))
        self.assertFalse(tiene(["Excel básico"], "Excel avanzado"))
        self.assertFalse(tiene(["Excel básico"], "Google Sheets"))
        datos = {"titulo":"Registro de ventas y sobrantes para ajustar la producción de pan",
                 "obligatorias":["Compromiso con el registro diario"],
                 "deseables":["Conocimientos básicos de planilla de cálculo"]}
        r = pyme_talentos({"sesion":"pan-la-cruz", "borrador":datos})
        self.assertTrue(r["perfiles"])
        self.assertTrue(all("Compromiso con el registro diario" in p["verificar"] for p in r["perfiles"]))
        self.assertTrue(all(p["puntaje"] is None for p in r["perfiles"]))
        datos["deseables"] = []
        r = pyme_talentos({"sesion":"pan-la-cruz", "borrador":datos})
        self.assertTrue(r["perfiles"])
        self.assertTrue(all(p["puntaje"] is None for p in r["perfiles"]))
