"""Información y fondos. Se integra en el menú de la pyme."""

from .catalogo import borrador_postulacion

rol = "pyme"
menu = {
    "fondos": ("Fondos y subsidios", "HandCoins"),
    "library": ("Centro de información", "BookOpen"),
}
acciones = [borrador_postulacion]  # Disponible en eventos.js como server.borrador_postulacion({id, negocio}).
