"""Asistente de pymes conectado al estado por sesión y a Claude (con respaldo)."""

from __future__ import annotations

import re
import unicodedata

from sipi.comun import ia
from sipi.comun.acciones import accion
from sipi.comun.estado import ErrorDemo, Estado
from sipi.comun.modelos import Pyme

PREGUNTAS = (
    ("problema", "Prioridad", "¿Qué te gustaría mejorar en tu negocio?",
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

class Aclaracion(ValueError):
    """Un turno de conversación que no debe escribirse en la ficha."""


_SALUDO = re.compile(
    r"^(?:h+o+l+a+s*|holi+s*|buenas(?: tardes| noches)?|buenos dias|buen dia|hey|saludos)"
    r"(?:\s+(?:sipi|como estas|que tal|como va|buenos dias|buenas tardes|buenas noches))*(?!\w)",
    re.I,
)
_VAGO = re.compile(
    r"(?:si|no|ok(?:ay)?|dale|gracias|muchas gracias|bien|listo|nada|no se(?: que poner| por donde empezar)?|"
    r"ni idea|no tengo idea|no entiendo|no estoy segur[oa]|ayuda|necesito ayuda|quiero ayuda|"
    r"como estas|que tal|tengo un problema|mi negocio|prueba|test|[a-z]\b)"
)


def _respuesta_util(clave: str, texto: str) -> str:
    limpio = re.sub(r"[^\w]+", " ", _normalizar(texto)).strip()
    saludo = _SALUDO.match(limpio)
    if saludo:
        # Contar palabras permite conservar tildes, cifras y signos de la respuesta.
        palabras = list(re.finditer(r"\w+", texto))
        fin = palabras[len(saludo.group().split()) - 1].end()
        texto = re.sub(r"^[^\w$]+", "", texto[fin:])
        limpio = re.sub(r"[^\w]+", " ", _normalizar(texto)).strip()
    pregunta = next(p[2] for p in PREGUNTAS if p[0] == clave)
    if clave == "digital" and limpio in ("no", "nada", "ninguna", "ninguno"):
        return "No uso herramientas"
    if not limpio or _VAGO.fullmatch(limpio) or re.fullmatch(r"(\w)\1{2,}", limpio):
        inicio = "¡Hola! Qué gusto saludarte. " if saludo or limpio in ("como estas", "que tal") else "Vamos paso a paso. "
        if clave == "problema":
            raise Aclaracion(inicio + "¿Qué te gustaría mejorar? Puedes contarme qué te cuesta más en el día a día o elegir una opción.")
        raise Aclaracion(inicio + pregunta)
    if clave == "problema" and re.fullmatch(
        r"(?:(?:tengo|somos|es|soy|mi negocio es) (?:un|una) )?"
        r"(?:panaderia|pasteleria|almacen|tienda|peluqueria|restaurante|negocio|pyme)(?: vendo pan)?", limpio
    ):
        raise Aclaracion("¡Gracias por contarme! ¿Qué te gustaría mejorar en tu negocio? "
                         "Por ejemplo, ¿te cuesta vender, calcular costos u organizar los pedidos?")
    return texto


def validar(clave: str, valor) -> str | int:
    if not isinstance(valor, (str, int)) or isinstance(valor, bool):
        raise ValueError("Escribe una respuesta o elige una opción.")
    texto = " ".join(str(valor).split())
    limite = 240 if clave == "problema" else 80
    if not texto or len(texto) > limite:
        raise ValueError(f"Escribe una respuesta de hasta {limite} caracteres.")
    texto = _respuesta_util(clave, texto)
    if clave == "equipo":
        if not re.fullmatch(r"[1-9][0-9]{0,5}", texto):
            raise ValueError("Indica el número de personas con un entero mayor que cero.")
        return int(texto)
    if clave in ("ventas", "presupuesto"):
        natural = re.fullmatch(
            r"(?:(?:vendo|tengo|dispongo de) )?(?:(?:aproximadamente|unos|cerca de) )?"
            r"(\d{1,9}(?:[.,]\d{1,3})?|un|uno|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez) "
            r"(mil|millón|millon|millones)(?: de pesos| pesos)?(?: al mes)?", texto.lower())
        if natural:
            from decimal import Decimal
            palabras = "cero uno dos tres cuatro cinco seis siete ocho nueve diez".split()
            numero, unidad = natural.groups()
            numero = "uno" if numero == "un" else numero
            factor = 1000 if unidad == "mil" else 1000000
            valor = palabras.index(numero) if numero in palabras else Decimal(numero.replace(",", "."))
            texto = str(int(valor * factor))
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


def _pyme_para_diagnostico(ficha: dict) -> Pyme:
    return Pyme(
        id="pyme-sesion",
        nombre="Tu pyme",
        rubro=ficha["rubro"],
        region=ficha["region"],
        trabajadores=ficha["equipo"],
        ventas_mensuales=ficha["ventas"],
        margen=None,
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


def _diagnosticar_con_ia(ficha: dict) -> dict:
    pyme = _pyme_para_diagnostico(ficha)
    respuesta = ia.diagnosticar_pyme(pyme, ficha)
    datos = ia.exigir_claude(respuesta)["datos"]
    if not datos["diagnostico"].strip() or not datos["acciones"]:
        raise ErrorDemo("Claude devolvió un diagnóstico incompleto. Vuelve a intentarlo.")
    resultado = {
        "diagnostico": datos["diagnostico"],
        "acciones": datos["acciones"],
        "advertencias": datos.get("advertencias", []),
        "modo_demo": respuesta["modo_demo"],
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

    ficha = {}
    if solicitud.get("duda") and solicitud.get("editar") in CAMPOS:
        try:
            _respuesta_util(solicitud["editar"], str(solicitud["duda"])[:240])
        except Aclaracion as mensaje:
            return {"aclaracion": str(mensaje), "campo": solicitud["editar"]}
    for clave, valor in recibidas.items():
        try:
            ficha[clave] = validar(clave, valor)
        except Aclaracion as mensaje:
            return {"aclaracion": str(mensaje), "campo": clave}
        except ValueError as error:
            return {"error": str(error), "campo": clave}

    faltante = next((k for k, *_ in PREGUNTAS if k not in ficha), None)
    confirmar = solicitud.get("confirmar") is True
    if solicitud.get("solo_validar") is True:
        return {"respuestas": ficha, "faltante": faltante}
    if confirmar and faltante:
        return {"error": "Completa la ficha antes de confirmar.", "campo": faltante}

    if solicitud.get("reiniciar") is True:
        ficha = {}
        faltante = PREGUNTAS[0][0]

    if confirmar:
        resultado = _diagnosticar_con_ia(ficha)
        return {
            "campos": _campos_respuesta(),
            "respuestas": ficha,
            "faltante": None,
            "resultado": resultado,
            "modo_demo": resultado["modo_demo"],
        }

    actual = next((p for p in PREGUNTAS if p[0] == (solicitud.get("editar") or faltante)), None)
    historial = solicitud.get("historial") if isinstance(solicitud.get("historial"), list) else []
    if solicitud.get("duda"):
        duda = str(solicitud["duda"])[:240]
        contexto = {"pantalla": "chat", "respuestas": ficha, "pregunta_base": actual[2] if actual else ""}
        turno = ia.responder_chat("pyme", historial[-8:] + [{"de":"usuario","texto":duda}], contexto,
                                  lambda: {"mensaje": "",
                                           "opciones": [], "accion_sugerida": ""})
        ia.exigir_claude(turno)
    else:
        turno = _mensaje_turno(ficha, actual, historial)
    return {
        "campos": _campos_respuesta(),
        "respuestas": ficha,
        "faltante": faltante,
        "mensaje": turno["datos"]["mensaje"],
        "opciones": turno["datos"]["opciones"] or (list(actual[3]) if actual else []),
        "modo_demo": turno["modo_demo"],
        "motivo": turno.get("motivo", ""),
        "resultado": None,
    }

@accion
def pyme_revisiones(e: Estado, solicitud: dict, _clave: str) -> dict:
    """Solo postulaciones con match de la pyme activa de la demo."""
    return {"fichas": [
        {**e.ficha_match(m.id), "criterios": e.oportunidades[m.oportunidad_id].criterios}
        for m in e.matches.values()
        if e.oportunidades[m.oportunidad_id].pyme_id == "dulce-sur"
    ]}
