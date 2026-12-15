"""Orientación privada por solicitud del joven."""
from sipi.comun import ia
from sipi.comun.acciones import accion
from sipi.comun.estado import ErrorDemo


@accion
def joven_orientacion(e, d, clave):
    tipo = d.get("tipo")
    texto = str(d.get("texto") or "").strip()
    joven = e.jovenes["camila"]
    if tipo == "puestos":
        return {"puestos": [{"id": o.id, "titulo": o.titulo} for o in e.oportunidades.values() if o.activa]}
    if tipo == "cv":
        if d.get("consentimiento") is not True:
            raise ErrorDemo("Autoriza el envío del CV antes de analizarlo.")
        if not 1 <= len(texto) <= 10000:
            raise ErrorDemo("Ingresa el texto del currículum (máximo 10.000 caracteres).")
        respuesta = ia.revisar_cv(texto, True)
    elif tipo == "chat":
        if not 1 <= len(texto) <= 800:
            raise ErrorDemo("Escribe tu consulta (máximo 800 caracteres).")
        historial = [{"de": m["de"], "texto": str(m.get("texto", ""))[:800]}
                     for m in (d.get("historial") or [])[-8:]
                     if isinstance(m, dict) and m.get("de") in ("usuario", "asistente")]
        historial.append({"de": "usuario", "texto": texto})
        respuesta = ia.responder_chat("joven", historial, {"habilidades": joven.habilidades}, dict)
    else:
        o = e.oportunidades.get(d.get("id"))
        if not o or not o.activa:
            raise ErrorDemo("Selecciona una oportunidad activa.")
        if tipo == "preguntas":
            respuesta = ia.preguntas_entrevista(e.pymes[o.pyme_id], o, joven, e.match_de(joven.id, o.id))
        elif tipo == "evaluar" and texto and d.get("pregunta"):
            respuesta = ia.retroalimentar_respuesta(str(d["pregunta"])[:800], texto[:1800], joven, o)
        else:
            raise ErrorDemo("Completa tu respuesta.")
    return ia.exigir_claude(respuesta)
