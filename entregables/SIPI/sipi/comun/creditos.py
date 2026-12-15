"""Créditos de SIPI (modelo de viabilidad). En el prototipo nunca se cobra dinero.

- El joven parte con 10 créditos gratis y gana más al aprender: +2 por curso completado
  y +5 por microproyecto aprobado. Deslizar, hacer match y postular siempre es gratis.
- La pyme parte con el paquete Inicio (20 créditos) y gasta en las funciones con IA y de
  gestión. Los paquetes pagados se muestran, pero no se pueden comprar en la demo.

``accion`` (acciones.py) cobra antes de responder y agrega ``creditos`` a cada respuesta,
así la barra superior siempre muestra el saldo actual.
"""

from __future__ import annotations

INICIALES = {"joven": 10, "pyme": 20}
DEMO = {"joven": "camila", "pyme": "dulce-sur"}  # Cuentas que muestra la barra superior.

# Acción: (cuenta que paga, créditos). Lo que no está aquí es gratis.
COSTOS = {
    "sipi_revisar_cv": ("joven", 1),
    "sipi_cv_para_oferta": ("joven", 2),
    "sipi_preguntas_entrevista": ("joven", 3),
    "sipi_diagnosticar": ("pyme", 3),
    "sipi_publicar": ("pyme", 5),
    "sipi_borrador_postulacion": ("pyme", 3),
    "sipi_agendar": ("pyme", 1),
}
PREMIOS = {"curso": 2, "microproyecto": 5}

SIN_SALDO = {
    "joven": "No te quedan créditos suficientes. Completa un curso (+2) o un microproyecto (+5) para ganar más.",
    "pyme": "Tu paquete no tiene créditos suficientes. En la demo, usa «Restablecer demo» para recargarlo.",
}


def cuenta_de(estado, cuenta: str, datos: dict) -> str:
    """Id de quien paga, según los datos de la acción."""
    if cuenta == "joven":
        return str(datos.get("joven_id") or DEMO["joven"])
    if datos.get("pyme_id"):
        return str(datos["pyme_id"])
    oportunidad_id = datos.get("oportunidad_id")
    if not oportunidad_id and datos.get("match_id") in estado.matches:
        oportunidad_id = estado.matches[datos["match_id"]].oportunidad_id
    if oportunidad_id in estado.oportunidades:
        return estado.oportunidades[oportunidad_id].pyme_id
    return DEMO["pyme"]


def cobro(estado, nombre: str, datos: dict) -> tuple[str, str, int] | None:
    if nombre not in COSTOS:
        return None
    cuenta, costo = COSTOS[nombre]
    return cuenta, cuenta_de(estado, cuenta, datos), costo


def saldos(estado) -> dict[str, int]:
    """Saldo de las cuentas de la demo, para la barra superior."""
    return {cuenta: estado.saldo(cuenta, id_) for cuenta, id_ in DEMO.items()}
