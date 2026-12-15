"""Acciones del portal joven para Gradio."""

from __future__ import annotations

from sipi.comun import ia
from sipi.comun.acciones import accion
from sipi.comun.estado import ErrorDemo, Estado


@accion
def sipi_revisar_cv(_e: Estado, d: dict, _r):
    """Envía el texto del CV a la IA previa autorización y descarta el original."""
    texto = str(d.get("texto") or "").strip()
    consentimiento = bool(d.get("consentimiento"))
    if not consentimiento:
        raise ErrorDemo("Marca la casilla de consentimiento antes de revisar tu CV.")
    if not texto:
        raise ErrorDemo("Escribe o pega contenido en tu CV antes de revisarlo.")
    resultado = ia.revisar_cv(texto[:6000], consentimiento=True)
    return {
        "revision": resultado["datos"],
        "modo_demo": resultado["modo_demo"],
    }


acciones = [sipi_revisar_cv]
