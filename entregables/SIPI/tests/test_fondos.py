"""Pruebas de la sección de fondos. No abren puertos ni llaman a servicios externos."""

import unittest

from sipi import fondos, joven, pyme
from sipi.comun import acciones as comun
from sipi.fondos.catalogo import LARGO_MAXIMO, borrador_postulacion, cargar, recomendar
from sipi.interfaz import construir

DULCE_SUR = {
    "nombre": "Dulce Sur",
    "rubro": "Pastelería artesanal",
    "region": "Metropolitana",
    "problema": "Los pedidos llegan desordenados por WhatsApp.",
    "proyecto": "Catálogo digital y planilla de pedidos.",
}


class FondosTest(unittest.TestCase):
    def test_catalogo_completo(self):
        datos = cargar()
        campos = {"id", "nombre", "institucion", "tipo", "icono", "etapas", "necesidades", "resumen",
                  "general", "para_quien", "requisitos", "pasos", "documentos", "enlace", "estado", "estado_texto",
                  "conecta_con_sipi"}
        ids = [p["id"] for p in datos["programas"]]
        self.assertEqual(len(ids), len(set(ids)))
        for p in datos["programas"]:
            with self.subTest(programa=p["id"]):
                self.assertFalse(campos - p.keys())
                self.assertTrue(p["enlace"].startswith("https://"))
                self.assertIn(p["estado"], {"vigente", "cerrado", "por-confirmar"})
                self.assertFalse(set(p["etapas"]) - datos["etapas"].keys())
                self.assertFalse(set(p["necesidades"]) - datos["necesidades"].keys())

    def test_no_recomienda_el_subsidio_reemplazado(self):
        nombres = " ".join(p["nombre"] for p in cargar()["programas"])
        self.assertNotIn("Subsidio al Empleo Joven", nombres)

    def test_recomendacion_dulce_sur(self):
        ids = recomendar("crecimiento", ["contratacion", "digitalizacion"])
        self.assertIn("sue", ids)
        self.assertIn("crece", ids)
        self.assertNotIn("capital-semilla", ids)
        self.assertLess(ids.index("sue"), ids.index("cdn"))
        self.assertEqual(ids[-1], "chile-emprende")
        self.assertEqual(recomendar("crecimiento", []), [])

    def test_capital_semilla_solo_sin_inicio(self):
        self.assertIn("capital-semilla", recomendar("idea", ["capital"]))
        self.assertNotIn("capital-semilla", recomendar("inicio", ["capital"]))

    def test_borrador_por_programa(self):
        for p in cargar()["programas"]:
            with self.subTest(programa=p["id"]):
                resultado = borrador_postulacion(p["id"], DULCE_SUR)
                self.assertEqual(resultado["modo"], "plantilla")
                self.assertIn("Dulce Sur", resultado["texto"])
                self.assertIn(p["enlace"], resultado["texto"])

    def test_borrador_limpia_entradas(self):
        largo = borrador_postulacion("crece", {"nombre": "x" * 5000})["texto"]
        self.assertNotIn("x" * (LARGO_MAXIMO + 1), largo)
        self.assertIn("[completar rubro]", largo)
        self.assertIn("[completar nombre]", borrador_postulacion("cdn", None)["texto"])

    def test_borrador_como_lo_llama_el_navegador(self):
        r = borrador_postulacion({"id": "sue", "negocio": {"nombre": "Dulce Sur"}})
        self.assertIn("Dulce Sur", r["texto"])
        self.assertIn("[completar", borrador_postulacion({"id": "crece", "negocio": None})["texto"])

    def test_programa_desconocido(self):
        with self.assertRaises(KeyError):
            borrador_postulacion("no-existe", DULCE_SUR)

    def test_vista_y_accion(self):
        contenido = construir((pyme, fondos, joven))["contenido"]
        for p in cargar()["programas"]:
            self.assertIn(f'data-id="{p["id"]}"', contenido)
        self.assertIn("3 créditos", contenido)
        self.assertIn(comun.sipi_borrador_fondos, comun.acciones)
        self.assertNotIn(borrador_postulacion, fondos.acciones)


if __name__ == "__main__":
    unittest.main()
