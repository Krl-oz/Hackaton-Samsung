"""Información y fondos. Se integra en el menú de la pyme."""

from .catalogo import borrador_postulacion

rol = "pyme"
menu = {
    "fondos": ("Fondos y subsidios", "HandCoins"),
    "library": ("Centro de información", "BookOpen"),
}
acciones = [borrador_postulacion]  # Disponible en eventos.js como server.borrador_postulacion(id, negocio).


from sipi.comun import ia
from sipi.comun.acciones import accion
from sipi.comun.modelos import Pyme
from .catalogo import programa, _limpiar


@accion
def fondos_claude(e, datos, clave):
    item = programa(datos["id"])
    d = _limpiar(datos.get("negocio"))
    pyme = Pyme(id="solicitud", nombre=d["nombre"], rubro=d["rubro"], region=d["region"],
                problemas=[d["problema"]])
    r = ia.exigir_claude(ia.borrador_postulacion(pyme, item["nombre"], d["proyecto"]))
    x = r["datos"]
    return {"titulo": x["titulo"], "texto": "\n\n".join([
        x["descripcion"], "\n".join(x["objetivos"]), x["uso_recursos"], x["aviso"], item["enlace"]])}


acciones.append(fondos_claude)
