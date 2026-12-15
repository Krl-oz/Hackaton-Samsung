"""Pruebas del estado de la demo siguiendo el guion de Camila y Dulce Sur."""

import os

# Las pruebas nunca llaman a la API real, aunque haya clave en .env o en el entorno.
os.environ["ANTHROPIC_API_KEY"] = ""

import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from sipi.comun.estado import ErrorDemo, Estado, estado_avanzado, estado_paso, nuevo_estado


class EstadoTest(unittest.TestCase):
    def setUp(self):
        self.e = nuevo_estado()

    def test_semilla(self):
        self.assertEqual(len(self.e.pymes), 5)
        self.assertGreaterEqual(len(self.e.oportunidades), 20)
        self.assertGreaterEqual(len(self.e.jovenes), 10)
        self.assertTrue(any(o.modalidad == "remoto" for o in self.e.oportunidades.values()))
        for o in self.e.oportunidades.values():
            self.assertIn(o.pyme_id, self.e.pymes)
            if o.tipo == "microproyecto":
                self.assertGreater(o.pago_clp, 0)

    def test_mazo_de_camila(self):
        mazo = self.e.mazo_joven("camila")
        catalogo = next(t for t in mazo if t["oportunidad"]["id"] == "ds-catalogo")
        self.assertEqual(catalogo["brecha"], "Excel intermedio")
        self.assertIs(mazo[0], catalogo)  # El guion parte con Dulce Sur arriba.
        self.assertEqual(mazo, sorted(mazo, key=lambda t: -(t["match"]["puntaje"] or -1)))
        self.assertLessEqual(len(catalogo["razones"]), 3)

    def test_curso_completado_sube_match(self):
        antes = self.e.match_de("camila", "ds-catalogo").puntaje
        self.e.completar_curso("camila", "Excel intermedio")
        self.assertGreater(self.e.match_de("camila", "ds-catalogo").puntaje, antes)
        self.assertEqual(self.e.jovenes["camila"].habilidades["Excel intermedio"], "declarada")

    def test_match_mutuo_y_anonimato(self):
        self.assertIsNone(self.e.decidir("camila", "ds-catalogo", "joven", True))
        mazo = self.e.mazo_pyme("ds-catalogo")
        self.assertEqual([t["nombre"] for t in mazo], ["Camila R."])
        self.assertNotIn("Camila Rojas", json.dumps(mazo, ensure_ascii=False))
        for protegido in ("edad", "genero", "comuna", "nacionalidad"):
            self.assertNotIn(protegido, mazo[0])
        m = self.e.decidir("camila", "ds-catalogo", "pyme", True)
        self.assertIsNotNone(m)
        self.assertEqual(self.e.ficha_match(m.id)["nombre"], "Camila Rojas")
        self.assertEqual(self.e.mazo_pyme("ds-catalogo"), [])
        self.assertEqual(len(self.e.matches_de_joven("camila")), 1)
        self.e.agendar_entrevista(m.id, "2026-12-18T10:30")
        self.assertEqual(self.e.matches[m.id].entrevista, "2026-12-18T10:30")

    def test_paso_y_reglas(self):
        self.e.decidir("camila", "ds-catalogo", "joven", False)
        self.assertEqual(self.e.mazo_pyme("ds-catalogo"), [])
        self.assertNotIn("ds-catalogo", [t["oportunidad"]["id"] for t in self.e.mazo_joven("camila")])
        with self.assertRaises(ErrorDemo):
            self.e.decidir("camila", "ds-catalogo", "pyme", True)
        with self.assertRaises(ErrorDemo):
            self.e.agendar_entrevista("no-existe", "2026-12-18T10:30")

    def test_perfil_invisible_no_aparece(self):
        self.e.jovenes["camila"].visible = False
        self.e.decidir("camila", "ds-catalogo", "joven", True)
        self.assertEqual(self.e.mazo_pyme("ds-catalogo"), [])

    def test_ciclo_microproyecto_y_evidencia(self):
        e = estado_avanzado()
        mid = "camila:ds-catalogo"
        self.assertEqual(e.microproyectos[mid].estado, "entregado")
        antes = e.match_de("camila", "ep-marketing").puntaje
        e.pedir_ajustes(mid, "Agrega la fecha de retiro")
        e.entregar(mid, "Planilla corregida")
        ev = e.aprobar(mid)
        self.assertEqual(ev.revisado_por, "Dulce Sur")
        self.assertIn(ev.id, e.jovenes["camila"].evidencias)
        self.assertEqual(e.jovenes["camila"].habilidades["Instagram"], "revisada")
        self.assertGreater(e.match_de("camila", "ep-marketing").puntaje, antes)
        self.assertEqual(e.microproyectos[mid].pago, "acordado")
        with self.assertRaises(ErrorDemo):
            e.entregar(mid, "otra vez")

    def test_publicar_valida(self):
        base = self.e.oportunidades["ds-catalogo"]
        with self.assertRaises(ErrorDemo):
            self.e.publicar(replace(base, id="gratis", pago_clp=0))
        with self.assertRaises(ErrorDemo):
            self.e.publicar(replace(base, id="largo", plazo_semanas=8))
        with self.assertRaises(ErrorDemo):
            self.e.publicar(replace(base, id="preguntas", preguntas_pyme=["a", "b", "c", "d"]))
        nueva = self.e.publicar(replace(base, id="nueva", preguntas_pyme=["¿Por qué Dulce Sur?"], que_valora="Orden"))
        self.assertIn(nueva.id, [t["oportunidad"]["id"] for t in self.e.mazo_joven("camila")])

    def test_eliminar_datos(self):
        self.e.decidir("camila", "ds-catalogo", "joven", True)
        self.e.decidir("camila", "ds-catalogo", "pyme", True)
        self.e.eliminar_datos("camila")
        self.assertNotIn("camila", self.e.jovenes)
        self.assertFalse(self.e.matches or self.e.microproyectos)
        self.assertFalse([x for x in self.e.likes if x.joven_id == "camila"])

    def test_sesiones_no_se_mezclan(self):
        otra = nuevo_estado()
        self.e.completar_curso("camila", "Excel intermedio")
        self.assertNotIn("Excel intermedio", otra.jovenes["camila"].habilidades)

    def test_agendar_crea_reunion_simulada(self):
        e = estado_paso(3)
        m = e.decidir("camila", "ds-catalogo", "pyme", True)
        r = e.agendar_entrevista(m.id, "2026-12-18T10:30").reunion
        self.assertTrue(r["simulada"])
        self.assertEqual(r["plataforma"], "Zoom")
        self.assertEqual(r["titulo"], "Entrevista SIPI · Dulce Sur")  # Sin el nombre del joven.
        self.assertRegex(r["id"], r"^\d{3} \d{4} \d{4}$")
        self.assertEqual(e.agendar_entrevista(m.id, "2026-12-19T09:00").reunion["id"], r["id"])
        with self.assertRaises(ErrorDemo):
            e.agendar_entrevista(m.id, "mañana")

    def test_creditos(self):
        e = nuevo_estado()
        self.assertEqual(e.creditos, {"joven": 10, "pyme": 20})
        e.completar_curso("camila", "Excel intermedio")
        e.completar_curso("camila", "Excel intermedio")  # El mismo curso no suma dos veces.
        self.assertEqual(e.creditos["joven"], 12)
        e.gastar("publicar")
        self.assertEqual(e.creditos["pyme"], 15)
        e.creditos["joven"] = 1
        with self.assertRaisesRegex(ErrorDemo, "te quedan 1"):
            e.gastar("entrevista")
        self.assertEqual(e.creditos["joven"], 1)
        copia = Estado.desde_dict(json.loads(json.dumps(e.a_dict())))
        self.assertEqual(copia.creditos, {"joven": 1, "pyme": 15})

    def test_creditos_en_los_pasos_de_la_demo(self):
        # Dulce Sur completa el ciclo con 12 créditos: diagnóstico 3 + publicar 5 + Zoom 1 (+ fondos 3).
        self.assertEqual(estado_paso(1).creditos, {"joven": 10, "pyme": 20})
        self.assertEqual(estado_paso(2).creditos, {"joven": 10, "pyme": 12})
        self.assertEqual(estado_paso(3).creditos, {"joven": 12, "pyme": 12})
        self.assertEqual(estado_paso(4).creditos, {"joven": 17, "pyme": 11})

    def test_recursos_con_enlace_verificado(self):
        for r in self.e.recursos:
            with self.subTest(r.id):
                self.assertTrue(r.enlace.startswith("https://"), r.enlace)
                self.assertTrue(r.revisado)
                self.assertIn("Gratis", r.costo)

    def test_pasos_de_la_demo(self):
        def ids(e):
            return [t["oportunidad"]["id"] for t in e.mazo_joven("camila")]

        uno = estado_paso(1)
        self.assertNotIn("ds-catalogo", ids(uno))
        borrador = uno.oportunidades["ds-catalogo"]
        uno.publicar(replace(borrador, activa=True))
        self.assertEqual(ids(uno)[0], "ds-catalogo")
        with self.assertRaises(ErrorDemo):
            uno.publicar(replace(borrador, activa=True))  # Ya publicada.

        dos = estado_paso(2)
        self.assertEqual(dos.match_de("camila", "ds-catalogo").puntaje, 71)

        tres = estado_paso(3)
        self.assertEqual([t["nombre"] for t in tres.mazo_pyme("ds-catalogo")], ["Camila R."])

        cuatro = estado_paso(4)
        self.assertEqual(cuatro.microproyectos["camila:ds-catalogo"].estado, "aprobado")
        self.assertEqual(len(cuatro.evidencias_de("camila")), 1)
        self.assertGreater(cuatro.match_de("camila", "ep-marketing").puntaje,
                           dos.match_de("camila", "ep-marketing").puntaje)
        with self.assertRaises(ErrorDemo):
            estado_paso(5)

    def test_guardar_y_recuperar(self):
        e = estado_avanzado()
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "estado.json"
            e.guardar(ruta)
            self.assertEqual(nuevo_estado(ruta).a_dict(), e.a_dict())
            ruta.write_text("{roto", encoding="utf-8")
            with self.assertLogs("sipi.comun.estado", "WARNING"):
                recuperado = nuevo_estado(ruta)
            self.assertEqual(recuperado.a_dict(), nuevo_estado().a_dict())


if __name__ == "__main__":
    unittest.main()
