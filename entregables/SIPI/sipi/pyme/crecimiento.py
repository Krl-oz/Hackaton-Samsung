"""Panel y borradores de crecimiento. La publicación siempre requiere confirmación."""
from sipi.comun import ia
from sipi.comun.acciones import accion
from sipi.comun.estado import ErrorDemo
from .asistente import validar, DULCE_SUR


@accion
def pyme_panel(e, datos, clave):
    pyme = e.pymes["dulce-sur"]
    ofertas = [o for o in e.oportunidades.values() if o.pyme_id == pyme.id and o.activa]
    pendientes = []
    personas = set()
    for o in ofertas:
        tarjetas = e.mazo_pyme(o.id)
        personas.update(t["joven_id"] for t in tarjetas)
        if tarjetas:
            pendientes.append({"id": o.id, "titulo": o.titulo, "cantidad": len(tarjetas)})
    matches = [m for m in e.matches.values() if e.oportunidades[m.oportunidad_id].pyme_id == pyme.id]
    proyectos = [e.microproyectos[m.id] for m in matches if m.id in e.microproyectos]
    return dict(nombre=pyme.nombre, presupuesto=pyme.presupuesto_mensual, ofertas=len(ofertas),
                pendientes=pendientes, candidatos=len(personas), matches=len(matches),
                activos=sum(p.estado in ("en_curso", "ajustes") for p in proyectos),
                entregas=sum(p.estado == "entregado" for p in proyectos),
                entrevistas=sorted(m.entrevista for m in matches if m.entrevista))


def _ficha(datos):
    recibida = datos.get("respuestas")
    if not isinstance(recibida, dict):
        raise ErrorDemo("Revisa la ficha del negocio.")
    try:
        return {k: validar(k, recibida.get(k)) for k in DULCE_SUR}
    except ValueError as error:
        raise ErrorDemo(str(error)) from error


ETAPA = ia._obj(accion=ia.TEXTO, motivo=ia.TEXTO, recursos=ia.TEXTO,
                habilidades=ia.LISTA_TEXTO, costo=ia.ENTERO, meta=ia.TEXTO, perfil=ia.TEXTO)
PERIODOS = ("30", "60", "90")


@accion
def pyme_plan(e, datos, clave):
    f = _ficha(datos)
    r = ia.generar("Genera un plan concreto a 30, 60 y 90 días. En cada fase indica una acción, "
                   "motivo, recursos, habilidades, costo estimado en CLP dentro del presupuesto mensual, "
                   "meta medible y perfil junior. Adapta todo al problema y al diagnóstico.",
                   {"ficha": f, "diagnostico": str(datos.get("diagnostico", ""))[:1500]},
                   ia._obj(**{k: ETAPA for k in PERIODOS}), dict)
    ia.exigir_claude(r)
    if any(not 0 <= v["costo"] <= f["presupuesto"] for v in r["datos"].values()):
        raise ErrorDemo("Claude propuso un costo fuera del presupuesto. Regenera el plan.")
    return r


@accion
def pyme_mejorar(e, datos, clave):
    f = _ficha(datos) if datos.get("respuestas") else {}
    oferta = datos.get("oferta", {})
    if not isinstance(oferta, dict):
        raise ErrorDemo("Revisa los campos de la oferta.")
    campos = ("tipo", "titulo", "descripcion", "obligatorias", "deseables", "pago_clp",
              "horas_semana", "region", "modalidad", "entregable", "plazo_semanas", "que_valora")
    o = {k: str(oferta.get(k, ""))[:1500] for k in campos}
    if not any(o[k].strip() for k in ("titulo", "descripcion", "entregable")):
        raise ErrorDemo("Escribe un título o describe la tarea para mejorar la oferta.")
    esquema = ia._obj(titulo=ia.TEXTO, objetivo=ia.TEXTO, responsabilidades=ia.TEXTO,
                      habilidades=ia.LISTA_TEXTO, blandas=ia.TEXTO, herramientas=ia.TEXTO,
                      aprendizaje=ia.TEXTO, indicador=ia.TEXTO, incorporacion=ia.TEXTO,
                      preguntas=ia.LISTA_TEXTO)
    r = ia.generar("Redacta una oferta breve y accesible para jóvenes sin experiencia. Conserva "
                      "la necesidad y condiciones del borrador. Incluye 2 preguntas concretas de entrevista, "
                      "un indicador medible y una incorporación realista. Máximo 120 caracteres por campo.",
                      {"ficha": f, "borrador": o}, esquema, dict)
    return ia.exigir_claude(r)
