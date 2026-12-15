"""Puente entre las pantallas (JavaScript) y el estado de la demo (Python).

Desde cualquier ``eventos.js`` se llama con el ayudante ``sipi`` de navegacion.js::

    const r = await sipi("sipi_mazo_joven", {joven_id: "camila"});
    if (!r.ok) avisar(r.error);   // mensaje listo para un toast

``sipi`` agrega ``sesion``: un id aleatorio por pestaña. Gradio no entrega a estas
funciones el ``session_hash``, así que sin ese id todas las pestañas compartirían estado.

Reglas:
- Cada función recibe UN diccionario. Gradio junta varios argumentos en una lista,
  así que un solo objeto evita errores.
- Todas devuelven ``{"ok": True, ...}`` o ``{"ok": False, "error": "mensaje"}``. Nunca lanzan.
- El estado va separado por pestaña. Lo que hace la pyme se ve en el joven dentro de la
  misma pestaña, como pide el guion.
- Persistencia: cada acción que cambia algo guarda el estado de esa pestaña en
  ``.sesiones/<id>.json`` (JSON versionado, escritura atómica). La semilla nunca se modifica.
  Si el archivo está dañado, se recupera desde la semilla. El chat no se guarda. Del CV se
  guarda solo el perfil estructurado que extrae la IA, nunca el texto original.
  ``SIPI_SESIONES=off`` lo desactiva; ``SIPI_SESIONES=<carpeta>`` cambia la carpeta.
"""

from __future__ import annotations

import logging
import os
import re
import time
from collections import OrderedDict
from dataclasses import fields
from functools import wraps
from pathlib import Path
from threading import Lock
from weakref import WeakValueDictionary

import gradio as gr

from . import ia
from .match import compute_match, tiene
from .estado import COSTOS, ErrorDemo, Estado, estado_avanzado, estado_paso, nuevo_estado
from .modelos import Oportunidad
from ..fondos.catalogo import borrador_postulacion

MAX_SESIONES = 200
MAX_EDAD_SEGUNDOS = 2 * 24 * 3600  # Archivos de sesión más viejos se borran al iniciar.
_config = os.environ.get("SIPI_SESIONES", "")
CARPETA: Path | None = None if _config.lower() == "off" else Path(_config or Path(__file__).parents[2] / ".sesiones")
log = logging.getLogger(__name__)
_sesiones: OrderedDict[str, Estado] = OrderedDict()
_candado = Lock()
# Cada petición mantiene vivo su candado hasta terminar la escritura del JSON.
_candados_sesion = WeakValueDictionary()
_ID_VALIDO = re.compile(r"[A-Za-z0-9_-]{1,64}")


def _clave(datos: dict, request) -> str:
    # El id llega del navegador: solo letras, números y guiones, para usarlo como nombre de archivo.
    sesion = str(datos.get("sesion") or "")
    if _ID_VALIDO.fullmatch(sesion):
        return sesion
    alternativa = str(getattr(request, "session_hash", None) or "")
    return alternativa if _ID_VALIDO.fullmatch(alternativa) else "local"


def _ruta(clave: str) -> Path | None:
    return CARPETA / f"{clave}.json" if CARPETA else None


def _guardar(clave: str) -> None:
    """Nunca interrumpe la demo: si no se puede escribir, solo se registra."""
    ruta = _ruta(clave)
    if not ruta:
        return
    try:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        with _candado:
            estado = _sesiones.get(clave)
        if estado:
            estado.guardar(ruta)
    except OSError:
        log.exception("No se pudo guardar la sesión %s", clave)


def _limpiar_viejas() -> None:
    if not CARPETA or not CARPETA.is_dir():
        return
    limite = time.time() - MAX_EDAD_SEGUNDOS
    for archivo in CARPETA.glob("*.json"):
        try:
            if archivo.stat().st_mtime < limite:
                archivo.unlink()
        except OSError:
            pass


def estado_de(clave: str) -> Estado:
    """Estado de la pestaña: en memoria, o recuperado de su archivo, o la semilla.
    Al liberar memoria se conserva el archivo para recuperar la pestaña."""
    with _candado:
        if clave not in _sesiones:
            _sesiones[clave] = nuevo_estado(_ruta(clave))
            while len(_sesiones) > MAX_SESIONES:
                vieja = next((k for k in _sesiones if k != clave and k not in _candados_sesion), None)
                if vieja is None:
                    break
                del _sesiones[vieja]
        _sesiones.move_to_end(clave)
        return _sesiones[clave]


def _reemplazar(clave: str, estado: Estado) -> None:
    with _candado:
        _sesiones[clave] = estado


def accion(fn):
    """Convierte errores en ``{"ok": False}`` para que la demo nunca se caiga."""

    def ejecutar(datos, clave):
        try:
            e = estado_de(clave)
            concepto = COBRAN.get(fn.__name__)
            if concepto == "reunion":
                m = e.matches.get(datos.get("match_id"))
                if m and m.reunion and m.entrevista == datos.get("fecha_hora"):
                    return {"ok": True, "match": m.a_dict(), "creditos": dict(e.creditos)}
            if concepto:
                e.puede_gastar(concepto)  # Si no alcanza, la acción no se hace.
            antes = dict(e.creditos)
            respuesta = {"ok": True, **fn(e, datos, clave)}
            if concepto:
                respuesta["gasto"] = e.gastar(concepto)  # Solo si la acción salió bien.
            # Créditos ganados (curso completado, microproyecto aprobado). Al restablecer no cuenta.
            if fn.__name__ not in ("sipi_restablecer", "sipi_preparar_paso"):
                ganancia = {r: n - antes[r] for r, n in e.creditos.items() if n > antes[r]}
                if ganancia:
                    respuesta["ganancia"] = ganancia
            # Todas las respuestas traen el saldo: el contador de la barra se actualiza solo.
            respuesta["creditos"] = dict(estado_de(clave).creditos)
            if fn.__name__ in GUARDAN or concepto:
                _guardar(clave)
            return respuesta
        except (ErrorDemo, ia.DatosPrivados) as error:
            mensaje = str(error)
        except KeyError as error:
            mensaje = f"No encontramos {error}."
        except Exception:  # noqa: BLE001
            log.exception("Error en %s", fn.__name__)
            mensaje = "Algo falló. Inténtalo de nuevo."
        with _candado:
            estado = _sesiones.get(clave)
            return {"ok": False, "error": mensaje, "creditos": dict(estado.creditos) if estado else None}

    @wraps(fn)
    def envoltura(datos=None, request: gr.Request = None):
        datos = datos if isinstance(datos, dict) else {}
        clave = _clave(datos, request)
        # Validación, acción, cobro y guardado en orden, sin bloquear otras pestañas.
        with _candado:
            candado = _candados_sesion.setdefault(clave, Lock())
        with candado:
            return ejecutar(datos, clave)

    # Gradio inyecta gr.Request mirando la firma: debe ser la de la envoltura, no la de fn.
    del envoltura.__wrapped__
    envoltura.__annotations__ = {"datos": dict, "request": gr.Request}
    return envoltura


# ---------------------------------------------------------------- Joven

@accion
def sipi_mazo_joven(e: Estado, d: dict, _r):
    return {"tarjetas": e.mazo_joven(d.get("joven_id", "camila"))}


@accion
def sipi_match(e: Estado, d: dict, _r):
    return {"match": e.match_de(d["joven_id"], d["oportunidad_id"]).a_dict()}


@accion
def sipi_explicar_match(e: Estado, d: dict, _r):
    """``para``: "joven" (por defecto, con recursos para la brecha) o "pyme" (resumen anónimo)."""
    joven, oportunidad = e.jovenes[d["joven_id"]], e.oportunidades[d["oportunidad_id"]]
    para = "pyme" if d.get("para") == "pyme" else "joven"
    if para == "pyme":
        e.validar_candidato(joven.id, oportunidad.id)
    r = e.match_de(joven.id, oportunidad.id)
    respuesta = ia.explicar_match(joven, oportunidad, r, para=para)
    recursos = ([x.a_dict() for x in e.recursos_para(r.brecha_principal)]
                if r.brecha_principal and para == "joven" else [])
    return {**respuesta, "match": r.a_dict(), "recursos": recursos}


@accion
def sipi_completar_curso(e: Estado, d: dict, _r):
    """Devuelve el % antes y después para animar la subida en vivo."""
    oportunidad_id = d.get("oportunidad_id")
    antes = e.match_de(d["joven_id"], oportunidad_id).puntaje if oportunidad_id else None
    e.completar_curso(d["joven_id"], d["habilidad"])
    despues = e.match_de(d["joven_id"], oportunidad_id).a_dict() if oportunidad_id else None
    return {"antes": antes, "match": despues, "habilidades": e.jovenes[d["joven_id"]].habilidades}


@accion
def sipi_mis_matches(e: Estado, d: dict, _r):
    joven_id = d.get("joven_id", "camila")
    j = e.jovenes[joven_id]
    evidencias = e.evidencias_de(joven_id)
    return {"matches": e.matches_de_joven(joven_id), "habilidades": j.habilidades,
            "portafolio": [x.a_dict() for x in evidencias],
            "impacto": _impacto_portafolio(e, joven_id, evidencias)}


def _impacto_portafolio(e: Estado, joven_id: str, evidencias) -> list[dict]:
    """Empleos activos cuyo match sube gracias a la experiencia revisada, de mayor a menor alza."""
    if not evidencias:
        return []
    joven, filas = e.jovenes[joven_id], []
    for o in e.oportunidades.values():
        if not o.activa or o.tipo != "empleo":
            continue
        antes = compute_match(joven, o, []).puntaje
        ahora = compute_match(joven, o, evidencias).puntaje
        if antes is not None and ahora is not None and ahora > antes:
            filas.append({"oportunidad_id": o.id, "titulo": o.titulo, "pyme": e.pymes[o.pyme_id].nombre,
                          "antes": antes, "ahora": ahora})
    return sorted(filas, key=lambda f: f["antes"] - f["ahora"])


# ---------------------------------------------------------------- Pyme

@accion
def sipi_mazo_pyme(e: Estado, d: dict, _r):
    oportunidad_id = d.get("oportunidad_id", "ds-catalogo")
    o = e.oportunidades[oportunidad_id]
    if not o.activa:
        raise ErrorDemo("La oferta aún está en borrador. Publícala desde Mis ofertas.")
    # Solo se publica un total agregado, sin identidades ni datos de no postulantes.
    compatibles = None
    if o.obligatorias:
        compatibles = sum(
            all(tiene(j.habilidades, h) for h in o.obligatorias)
            for j in e.jovenes.values() if j.visible and j.acepta_recomendaciones
        )
    revisados = sum(1 for like in e.likes if like.oportunidad_id == o.id and like.de == "pyme")
    return {"tarjetas": e.mazo_pyme(oportunidad_id), "oportunidad": o.a_dict(),
            "compatibles": compatibles, "revisados": revisados}


@accion
def sipi_ofertas_pyme(e: Estado, d: dict, _r):
    pyme_id = d.get("pyme_id", "dulce-sur")
    return {"ofertas": [o.a_dict() for o in e.oportunidades.values() if o.pyme_id == pyme_id]}


@accion
def sipi_publicar(e: Estado, d: dict, _r):
    """Publica una oportunidad. Campos como en ``Oportunidad``; el id se genera si falta."""
    validos = {f.name for f in fields(Oportunidad)}
    datos = {k: v for k, v in d.items() if k in validos}
    datos.setdefault("pyme_id", "dulce-sur")
    datos.setdefault("id", f"{datos['pyme_id']}-{len(e.oportunidades) + 1}")
    if datos.get("activa", True) is not True:
        raise ErrorDemo("Para publicar la oportunidad debe estar activa.")
    for campo in ("pago_clp", "plazo_semanas", "horas_semana", "experiencia_meses"):
        if datos.get(campo) not in (None, ""):
            datos[campo] = int(datos[campo])
        else:
            datos.pop(campo, None)
    return {"oportunidad": e.publicar(Oportunidad.desde_dict(datos)).a_dict()}


@accion
def sipi_agendar(e: Estado, d: dict, _r):
    return {"match": e.agendar_entrevista(d["match_id"], d["fecha_hora"]).a_dict()}


# ---------------------------------------------------------------- Ambos

@accion
def sipi_decidir(e: Estado, d: dict, _r):
    """Joven: "Me interesa" / "Paso". Pyme: "Sí" / "No". Devuelve el match si es mutuo."""
    if not isinstance(d.get("si"), bool):
        raise ErrorDemo("Confirma tu decisión con Sí o No.")
    m = e.decidir(d["joven_id"], d["oportunidad_id"], d["de"], d["si"])
    # Si el joven dice "Me interesa" con el perfil oculto, la pyme no lo verá: la UI le
    # ofrece hacerlo visible (con su consentimiento).
    return {"match": e.ficha_match(m.id) if m else None, "visible": e.jovenes[d["joven_id"]].visible}


@accion
def sipi_visibilidad(e: Estado, d: dict, _r):
    """Mostrar u ocultar el perfil a las pymes. Mostrarlo exige ``consentimiento: true``."""
    if not isinstance(d.get("visible"), bool):
        raise ErrorDemo("Indica si quieres mostrar u ocultar tu perfil.")
    e.cambiar_visibilidad(d["joven_id"], d["visible"], d.get("consentimiento") is True)
    return {"visible": e.jovenes[d["joven_id"]].visible}


@accion
def sipi_microproyecto(e: Estado, d: dict, _r):
    """``paso``: iniciar, entregar, ajustes o aprobar. ``texto`` para entrega o comentario."""
    mid, paso, texto = d["match_id"], d["paso"], d.get("texto", "")
    if paso == "iniciar":
        e.iniciar(mid)
    elif paso == "entregar":
        e.entregar(mid, texto)
    elif paso == "ajustes":
        e.pedir_ajustes(mid, texto)
    elif paso == "aprobar":
        e.aprobar(mid)
    else:
        raise ErrorDemo("Paso desconocido.")
    return {"ficha": e.ficha_match(mid)}


@accion
def sipi_restablecer(e: Estado, d: dict, clave):
    """``avanzado: true`` carga el paso 7 del guion (Camila ya entregó)."""
    _reemplazar(clave, estado_avanzado() if d.get("avanzado") else nuevo_estado())
    return {"avanzado": bool(d.get("avanzado"))}


@accion
def sipi_preparar_paso(e: Estado, d: dict, clave):
    """Modo presentación: carga el estado sembrado del paso 1 a 4 de la demo."""
    paso = int(d.get("paso", 1))
    _reemplazar(clave, estado_paso(paso))
    return {"paso": paso}


@accion
def sipi_eliminar_datos(e: Estado, d: dict, _r):
    e.eliminar_datos(d["joven_id"])
    return {}


# ---------------------------------------------------------------- IA para las pantallas
# Todas responden aunque no haya clave: con `modo_demo: true` y respuestas de ejemplo.

ROLES = ("pyme", "joven")
MAX_HISTORIAL = 12
MAX_TEXTO = 4000
MAX_CV = 6000  # La pantalla "Mi currículum" muestra este mismo límite.


def _texto(valor, campo: str, maximo: int = MAX_TEXTO) -> str:
    texto = " ".join(str(valor or "").split())
    if not texto:
        raise ErrorDemo(f"Falta {campo}.")
    return texto[:maximo]


@accion
def sipi_chat(e: Estado, d: dict, _r):
    """Un turno del Asistente. ``historial``: [{de: "usuario"|"asistente", texto}], solo del rol
    actual. El servidor no lo guarda: la pantalla lo borra al cambiar de rol o restablecer."""
    rol = d.get("rol")
    if rol not in ROLES:
        raise ErrorDemo("El asistente necesita saber si eres pyme o joven.")
    historial = [{"de": "usuario" if m.get("de") == "usuario" else "asistente",
                  "texto": str(m.get("texto", ""))[:MAX_TEXTO]}
                 for m in (d.get("historial") or [])[-MAX_HISTORIAL:] if isinstance(m, dict)]
    contexto = {"pantalla": str(d.get("pantalla", ""))[:40]}
    # Pantallas del rol que envía la UI: la IA solo puede sugerir una de ellas.
    pantallas = d.get("pantallas") if isinstance(d.get("pantallas"), dict) else {}
    pantallas = {str(k)[:40]: str(v)[:60] for k, v in list(pantallas.items())[:30]}
    if pantallas:
        contexto["pantallas"] = pantallas
    if rol == "joven":
        if any(m["de"] == "usuario" and re.search(
                r"\b(?:cv|curr[ií]culum(?: vitae)?)\s*[:\n]|"
                r"\b(?:experiencia (?:laboral|profesional)|formaci[oó]n acad[eé]mica)\s*:",
                m["texto"], re.IGNORECASE) for m in historial):
            raise ErrorDemo("Para revisar tu CV, usa Mi currículum y autoriza el envío ahí.")
        joven_id, oportunidad_id = d.get("joven_id", "camila"), d.get("oportunidad_id", "ds-catalogo")
        if joven_id in e.jovenes and oportunidad_id in e.oportunidades:
            r = e.match_de(joven_id, oportunidad_id)
            contexto.update(oportunidad=e.oportunidades[oportunidad_id].titulo,
                            puntaje=r.puntaje, resumen=r.resumen, brecha=r.brecha_principal)
    else:
        pyme = e.pymes.get(d.get("pyme_id", "dulce-sur"))
        if pyme:
            contexto.update(pyme=pyme.nombre, rubro=pyme.rubro, problemas=pyme.problemas)
    respuesta = ia.responder_chat(rol, historial, contexto,
                                  lambda: ia.respaldo_chat(rol, historial, contexto))
    if pantallas and respuesta["datos"].get("accion_sugerida") not in pantallas:
        respuesta["datos"]["accion_sugerida"] = ""
    return respuesta


@accion
def sipi_revisar_cv(e: Estado, d: dict, _r):
    """Necesita ``consentimiento: true``. Se guarda en el joven el perfil estructurado que
    devuelve la IA (``perfil_cv``), nunca el texto original del CV (minimización de datos).

    En modo demo solo se guarda el ejemplo para Camila si no tiene un perfil previo.
    """
    if d.get("consentimiento") is not True:
        raise ErrorDemo("Antes de revisar tu CV con IA necesitamos tu autorización.")
    joven = e.jovenes[d.get("joven_id", "camila")]
    resultado = ia.revisar_cv(_texto(d.get("texto"), "el texto del CV", MAX_CV), consentimiento=True)
    guardado = not resultado["modo_demo"] or (joven.id == "camila" and joven.perfil_cv is None)
    if guardado:
        joven.perfil_cv = resultado["datos"]["perfil"]
    return {**resultado, "guardado": guardado}


@accion
def sipi_cv_para_oferta(e: Estado, d: dict, _r):
    """"Generar mi CV para este cargo": el CV del joven reescrito para una oferta o match.
    Nunca agrega habilidades que el joven no tiene; lo que falta va en ``brechas``."""
    joven, oportunidad = e.jovenes[d.get("joven_id", "camila")], e.oportunidades[d["oportunidad_id"]]
    return ia.cv_para_oferta(joven, oportunidad, e.pymes[oportunidad.pyme_id],
                             e.match_de(joven.id, oportunidad.id), e.evidencias_de(joven.id),
                             e.recursos)


@accion
def sipi_diagnosticar(e: Estado, d: dict, _r):
    """``respuestas``: el resumen que la pyme confirmó. ``borradores``: ids que se pueden publicar."""
    pyme = e.pymes[d.get("pyme_id", "dulce-sur")]
    respuestas = d.get("respuestas") if isinstance(d.get("respuestas"), dict) else {}
    resultado = ia.diagnosticar_pyme(pyme, respuestas)
    borradores = [o.id for o in e.oportunidades.values() if o.pyme_id == pyme.id and not o.activa]
    return {**resultado, "borradores": borradores}


@accion
def sipi_preguntas_entrevista(e: Estado, d: dict, _r):
    """Entrevista simulada adaptada a ESA pyme y ESE puesto. Privada: la pyme no la ve."""
    joven, oportunidad = e.jovenes[d.get("joven_id", "camila")], e.oportunidades[d["oportunidad_id"]]
    pyme = e.pymes[oportunidad.pyme_id]
    return ia.preguntas_entrevista(pyme, oportunidad, joven, e.match_de(joven.id, oportunidad.id))


@accion
def sipi_retro_entrevista(e: Estado, d: dict, _r):
    joven, oportunidad = e.jovenes[d.get("joven_id", "camila")], e.oportunidades[d["oportunidad_id"]]
    return ia.retroalimentar_respuesta(_texto(d.get("pregunta"), "la pregunta"),
                                       _texto(d.get("respuesta"), "tu respuesta"), joven, oportunidad)


@accion
def sipi_modo_ia(e: Estado, d: dict, _r):
    return {"ia": ia.ia_disponible()}


# ---------------------------------------------------------------- Créditos

@accion
def sipi_creditos(e: Estado, d: dict, _r):
    """Saldo por rol (llega en ``creditos``, como en toda respuesta) y la tabla de costos,
    para mostrar el costo junto a cada botón con IA."""
    return {"costos": {c: {"rol": rol, "creditos": n, "nombre": nombre}
                       for c, (rol, n, nombre) in COSTOS.items()}}


@accion
def sipi_borrador_fondos(e: Estado, d: dict, _r):
    """Prepara el borrador antes de descontar créditos en la misma acción."""
    try:
        return borrador_postulacion(d)
    except KeyError:
        raise ErrorDemo("No encontramos el programa de fondos seleccionado.") from None


# Acciones que usan créditos (guion del pitch, "Modelo de créditos"). Sin cobros reales.
COBRAN = {
    "sipi_revisar_cv": "revisar_cv", "sipi_cv_para_oferta": "cv_para_oferta",
    "sipi_preguntas_entrevista": "entrevista", "sipi_diagnosticar": "diagnostico",
    "sipi_publicar": "publicar", "sipi_agendar": "reunion",
    "sipi_borrador_fondos": "borrador_fondos",
}


# Acciones que cambian el estado: después de cada una se guarda el archivo de la sesión.
GUARDAN = {
    "sipi_completar_curso", "sipi_publicar", "sipi_agendar", "sipi_decidir", "sipi_microproyecto",
    "sipi_restablecer", "sipi_preparar_paso", "sipi_eliminar_datos", "sipi_visibilidad",
    "sipi_revisar_cv",
}

_limpiar_viejas()

acciones = [
    sipi_mazo_joven, sipi_match, sipi_explicar_match, sipi_completar_curso, sipi_mis_matches,
    sipi_mazo_pyme, sipi_ofertas_pyme, sipi_publicar, sipi_agendar, sipi_decidir,
    sipi_microproyecto, sipi_restablecer, sipi_preparar_paso, sipi_eliminar_datos, sipi_modo_ia,
    sipi_visibilidad, sipi_creditos, sipi_borrador_fondos,
    sipi_chat, sipi_revisar_cv, sipi_cv_para_oferta, sipi_diagnosticar, sipi_preguntas_entrevista, sipi_retro_entrevista,
]
