"""Pruebas mínimas de compute_match pedidas en el prompt definitivo."""

import os

# Las pruebas nunca llaman a la API real, aunque haya clave en .env o en el entorno.
os.environ["ANTHROPIC_API_KEY"] = ""

import unittest
from dataclasses import replace

from sipi.comun.match import compute_match, separar, tiene
from sipi.comun.modelos import Evidencia, Joven, Oportunidad

OFERTA = Oportunidad(
    id="o1", pyme_id="p1", tipo="microproyecto", titulo="Catálogo",
    obligatorias=["Instagram", "Excel intermedio"], deseables=["Canva"],
    modalidad="hibrido", region="RM", horas_semana=15,
)
CAMILA = Joven(
    id="j1", nombre="Camila Rojas",
    habilidades={"Instagram": "declarada", "Canva": "declarada", "Excel básico": "declarada"},
    modalidades=["hibrido"], region="RM", horas_semana=20, experiencia_meses=0,
    edad=22, genero="femenino", comuna="Santiago", nacionalidad="chilena",
)


class MatchTest(unittest.TestCase):
    def test_perfil_identico_es_maximo(self):
        ideal = replace(CAMILA, habilidades={h: "declarada" for h in OFERTA.obligatorias + OFERTA.deseables})
        r = compute_match(ideal, OFERTA)
        self.assertEqual(r.puntaje, 100)
        self.assertFalse(r.faltantes)

    def test_obligatoria_faltante_baja_y_es_brecha(self):
        r = compute_match(CAMILA, OFERTA)
        self.assertLess(r.puntaje, 100)
        self.assertEqual(r.brecha_principal, "Excel intermedio")
        self.assertIn("te falta Excel intermedio", r.resumen)

    def test_sin_requisito_de_idioma_no_penaliza(self):
        sin_idioma = replace(CAMILA, idiomas={})
        con_idioma = replace(CAMILA, idiomas={"inglés": "avanzado"})
        self.assertEqual(compute_match(sin_idioma, OFERTA).puntaje, compute_match(con_idioma, OFERTA).puntaje)
        self.assertNotIn("idioma", compute_match(CAMILA, OFERTA).dimensiones)

    def test_habilidad_pertinente_sube_el_puntaje(self):
        antes = compute_match(CAMILA, OFERTA).puntaje
        mejor = replace(CAMILA, habilidades={**CAMILA.habilidades, "Excel intermedio": "declarada"})
        self.assertGreater(compute_match(mejor, OFERTA).puntaje, antes)

    def test_atributos_protegidos_no_cambian_nada(self):
        base = compute_match(CAMILA, OFERTA).a_dict()
        otro = replace(CAMILA, nombre="Pedro Pérez", edad=45, genero="masculino",
                       comuna="Las Condes", nacionalidad="venezolana", discapacidad="visual")
        self.assertEqual(compute_match(otro, OFERTA).a_dict(), base)

    def test_sin_datos_no_muestra_100(self):
        vacia = Oportunidad(id="o2", pyme_id="p1", tipo="empleo", titulo="Sin requisitos")
        r = compute_match(CAMILA, vacia)
        self.assertIsNone(r.puntaje)
        self.assertIn("insuficiente", r.resumen)

    def test_perfil_desconocido_no_inventa(self):
        nadie = Joven(id="j2", nombre="X")
        r = compute_match(nadie, replace(OFERTA, obligatorias=[], deseables=[]))
        self.assertIsNone(r.puntaje)
        self.assertEqual(len(r.desconocidos), 2)

    def test_niveles_de_habilidad(self):
        self.assertEqual(separar("Excel Intermedio"), ("excel", 2))
        self.assertTrue(tiene(["Excel avanzado"], "Excel intermedio"))
        self.assertFalse(tiene(["Excel básico"], "Excel intermedio"))
        self.assertTrue(tiene(["excel basico"], "Excel"))

    def test_evidencia_revisada_suma_como_experiencia(self):
        vacante = replace(OFERTA, experiencia_meses=6, acepta_equivalente=True)
        antes = compute_match(CAMILA, vacante).puntaje
        ev = Evidencia(id="e1", joven_id="j1", titulo="Catálogo", habilidades=["Instagram"], revisado_por="Dulce Sur")
        self.assertGreater(compute_match(CAMILA, vacante, [ev]).puntaje, antes)
        # La evidencia de otra persona no cuenta.
        ajena = replace(ev, joven_id="otro")
        self.assertEqual(compute_match(CAMILA, vacante, [ajena]).puntaje, antes)

    def test_aportes_suman_el_puntaje(self):
        r = compute_match(CAMILA, OFERTA)
        self.assertAlmostEqual(sum(d["aporte"] for d in r.dimensiones.values()), r.puntaje, delta=1)

    def test_remoto_ignora_region(self):
        remota = replace(OFERTA, modalidad="remoto", region="Biobío")
        r = compute_match(replace(CAMILA, modalidades=["remoto"]), remota)
        self.assertEqual(r.dimensiones["modalidad"]["valor"], 1.0)


if __name__ == "__main__":
    unittest.main()
