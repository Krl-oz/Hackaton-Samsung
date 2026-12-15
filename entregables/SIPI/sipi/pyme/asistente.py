"""Asistente de pymes conectado al estado por sesión y a Claude (con respaldo)."""

from __future__ import annotations

import re
import unicodedata

from sipi.comun import ia
from sipi.comun.acciones import accion
from sipi.comun.estado import ErrorDemo, Estado
from sipi.comun.modelos import Pyme

PREGUNTAS = (
    ("problema", "Prioridad", "¿Qué problema te gustaría resolver en tu negocio?",
     ["Ordenar pedidos", "Vender más", "No sé a quién contratar"]),
    ("rubro", "Rubro", "¿A qué se dedica tu negocio?",
     ["Pastelería artesanal", "Comercio", "Servicios"]),
    ("region", "Región", "¿En qué región de Chile trabajas?",
     ["RM", "Valparaíso", "Biobío"]),
    ("equipo", "Equipo", "¿Cuántas personas trabajan en tu negocio, incluyéndote?",
     ["1", "3", "5", "10"]),
    ("ventas", "Ventas al mes", "¿Cuánto vendes al mes aproximadamente, en pesos chilenos?",
     ["$0", "$1.000.000", "$3.000.000", "$5.000.000"]),
    ("digital", "Herramientas", "¿Qué herramientas usas para organizar el trabajo?",
     ["Papel y lápiz", "WhatsApp e Instagram", "Planillas", "Sistema de gestión"]),
    ("presupuesto", "Presupuesto mensual", "¿Cuántos pesos puedes destinar al mes a contratar apoyo?",
     ["$0", "$120.000", "$250.000", "$400.000"]),
)
CAMPOS = {clave for clave, *_ in PREGUNTAS}
DULCE_SUR = {
    "problema": "Ordenar pedidos",
    "rubro": "Pastelería artesanal",
    "region": "RM",
    "equipo": 3,
    "ventas": 3_000_000,
    "digital": "WhatsApp e Instagram",
    "presupuesto": 400_000,
}

def validar(clave: str, valor) -> str | int:
    if not isinstance(valor, (str, int)) or isinstance(valor, bool):
        raise ValueError("Escribe una respuesta o elige una opción.")
    texto = " ".join(str(valor).split())
    limite = 240 if clave == "problema" else 80
    if not texto or len(texto) > limite:
        raise ValueError(f"Escribe una respuesta de hasta {limite} caracteres.")
    if clave == "equipo":
        if not re.fullmatch(r"[1-9][0-9]{0,5}", texto):
            raise ValueError("Indica el número de personas con un entero mayor que cero.")
        return int(texto)
    if clave in ("ventas", "presupuesto"):
        if not re.fullmatch(r"\$? ?(?:[0-9]+|[0-9]{1,3}(?:\.[0-9]{3})+)(?: CLP)?", texto, re.I):
            raise ValueError("Usa pesos enteros, por ejemplo $400.000. También puedes ingresar 0.")
        monto = int(re.sub(r"[^0-9]", "", texto))
        if monto > 999_999_999_999:
            raise ValueError("Revisa el monto en pesos. Se aceptan hasta 12 dígitos.")
        return monto
    if sum(c.isalpha() for c in texto) < 2:
        raise ValueError("Cuéntame un poco más o elige una de las opciones.")
    return texto


def _normalizar(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower())
                   if not unicodedata.combining(c))


def _digitalizacion(texto: str) -> str:
    norm = _normalizar(texto)
    if "sistema" in norm or "planilla" in norm:
        return "media"
    return "baja"


def _pyme_para_diagnostico(e: Estado, ficha: dict, pyme_id: str | None) -> Pyme:
    if pyme_id and pyme_id in e.pymes and ficha == DULCE_SUR and pyme_id == "dulce-sur":
        return e.pymes[pyme_id]
    base = e.pymes.get(pyme_id or "")
    return Pyme(
        id=base.id if (base and pyme_id != "dulce-sur") else "pyme-sesion",
        nombre=base.nombre if (base and pyme_id != "dulce-sur") else "Tu pyme",
        rubro=ficha["rubro"],
        region=ficha["region"],
        trabajadores=ficha["equipo"],
        ventas_mensuales=ficha["ventas"],
        margen=base.margen if base else 0.35,
        presupuesto_mensual=ficha["presupuesto"],
        problemas=[ficha["problema"]],
        digitalizacion=_digitalizacion(ficha["digital"]),
    )


def _mensaje_turno(ficha: dict, actual: tuple | None, historial: list[dict]) -> dict:
    """Pide a Claude un mensaje conversacional para la pregunta actual, con respaldo local."""
    if actual:
        _, _, pregunta, opciones = actual
        respaldo = lambda: {"mensaje": pregunta, "opciones": list(opciones), "accion_sugerida": ""}
        contexto = {
            "respuestas": ficha,
            "siguiente_campo": actual[0],
            "pregunta_base": pregunta,
            "opciones_sugeridas": list(opciones),
        }
    else:
        respaldo = lambda: {
            "mensaje": "Revisa la ficha del negocio. Puedes editar cualquier respuesta antes de confirmar.",
            "opciones": [],
            "accion_sugerida": "confirmar",
        }
        contexto = {"respuestas": ficha, "ficha_completa": True}
    return ia.responder_chat("pyme", historial, contexto, respaldo)


def _diagnosticar_con_ia(e: Estado, ficha: dict, pyme_id: str | None) -> dict:
    pyme = _pyme_para_diagnostico(e, ficha, pyme_id)
    respuesta = ia.diagnosticar_pyme(pyme, ficha)
    datos = respuesta["datos"]
    resultado = {
        "diagnostico": datos["diagnostico"],
        "acciones": datos["acciones"],
        "advertencias": datos.get("advertencias", []),
        "modo_demo": respuesta["modo_demo"],
        "ejemplo": ficha == DULCE_SUR,
    }
    return resultado


def _campos_respuesta() -> list[dict]:
    return [
        {"id": k, "nombre": nombre, "pregunta": pregunta, "opciones": opciones}
        for k, nombre, pregunta, opciones in PREGUNTAS
    ]


@accion
def pyme_asistente(e: Estado, solicitud: dict, _clave: str) -> dict:
    """Valida la ficha, consulta a Claude para conversar y genera diagnóstico al confirmar."""
    recibidas = solicitud.get("respuestas", {})
    if not isinstance(recibidas, dict) or not recibidas.keys() <= CAMPOS:
        raise ErrorDemo("La ficha contiene datos desconocidos.")

    ejemplo = solicitud.get("ejemplo") is True
    ficha = DULCE_SUR.copy() if ejemplo else {}
    for clave, valor in recibidas.items():
        try:
            ficha[clave] = validar(clave, valor)
        except ValueError as error:
            return {"error": str(error), "campo": clave}

    faltante = next((k for k, *_ in PREGUNTAS if k not in ficha), None)
    confirmar = solicitud.get("confirmar") is True
    if confirmar and faltante:
        return {"error": "Completa la ficha antes de confirmar.", "campo": faltante}

    if solicitud.get("reiniciar") is True:
        ficha = {}
        faltante = PREGUNTAS[0][0]

    pyme_id = "dulce-sur" if ficha == DULCE_SUR else None
    if confirmar:
        if ejemplo and solicitud.get("presentacion") is True and ficha == DULCE_SUR:
            resultado = {**ia.DIAGNOSTICO_DULCE_SUR, "modo_demo": True, "ejemplo": True}
        else:
            resultado = _diagnosticar_con_ia(e, ficha, pyme_id)
        return {
            "campos": _campos_respuesta(),
            "respuestas": ficha,
            "faltante": None,
            "resultado": resultado,
            "modo_demo": resultado["modo_demo"],
        }

    actual = next((p for p in PREGUNTAS if p[0] == (solicitud.get("editar") or faltante)), None)
    historial = solicitud.get("historial") if isinstance(solicitud.get("historial"), list) else []
    turno = _mensaje_turno(ficha, actual, historial)
    return {
        "campos": _campos_respuesta(),
        "respuestas": ficha,
        "faltante": faltante,
        "mensaje": turno["datos"]["mensaje"],
        "opciones": turno["datos"]["opciones"] or (list(actual[3]) if actual else []),
        "modo_demo": turno["modo_demo"],
        "resultado": None,
    }
