"""Información y fondos. Se integra en el menú de la pyme."""

from sipi.comun.acciones import accion

from .catalogo import borrador_postulacion

rol = "pyme"
menu = {
    "fondos": ("Fondos y subsidios", "HandCoins"),
    "library": ("Centro de información", "BookOpen"),
}


@accion
def sipi_borrador_postulacion(e, d, _r):
    """Igual que ``borrador_postulacion``, pero con sesión: cuesta 3 créditos de la pyme."""
    return borrador_postulacion({"id": d.get("id"), "negocio": d.get("negocio")})


# En eventos.js: sipi("sipi_borrador_postulacion", {id, negocio}).
acciones = [borrador_postulacion, sipi_borrador_postulacion]
