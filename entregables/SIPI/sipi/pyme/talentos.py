"""Recomendaciones profesionales independientes de las postulaciones."""
from sipi.comun.acciones import accion
from sipi.comun.estado import ErrorDemo
from sipi.comun.match import compute_match, tiene, _normal
import re
from sipi.comun.modelos import Oportunidad


@accion
def preferencias_talento(e, datos, clave):
    # SIPI usa un perfil juvenil por sesión.
    j = e.jovenes["camila"]
    if "permitir" in datos:
        if not isinstance(datos["permitir"], bool):
            raise ErrorDemo("Confirma si quieres aparecer en recomendaciones.")
        j.acepta_recomendaciones = datos["permitir"]
    return {"permitir": j.acepta_recomendaciones, "visible": j.visible}


def _oferta(e, datos):
    if "oportunidad_id" in datos:
        o = e.oportunidades.get(datos["oportunidad_id"])
        if not o or o.pyme_id != "dulce-sur" or not o.activa:
            raise ErrorDemo("Selecciona una oferta activa de tu negocio.")
        return o
    borrador = datos.get("borrador")
    if not isinstance(borrador, dict):
        raise ErrorDemo("Primero completa el diagnóstico.")
    def requisitos(campo):
        valores = borrador.get(campo, [])
        if not isinstance(valores, list):
            raise ErrorDemo("Revisa las habilidades de la propuesta.")
        return [v.strip() for v in valores[:20] if isinstance(v, str) and v.strip()]
    return Oportunidad(id="borrador", pyme_id="dulce-sur", tipo="microproyecto",
                       titulo=str(borrador.get("titulo", "")), activa=False,
                       obligatorias=requisitos("obligatorias"), deseables=requisitos("deseables"))


# Para tareas descritas en lenguaje cotidiano, ofrecer alternativas sin acreditar
# requisitos que el perfil no ha declarado. No se usan datos de identidad.
_AFINES = (
    (r"\b(planillas?|hojas? de calculo|excel|registro de (?:pedidos|ventas|stock)|control de costos|inventarios?)\b",
     ("Excel", "Análisis de datos")),
    (r"\b(?:redes sociales|contenido digital|publicaciones|catalogo digital|marketing digital)\b",
     ("Instagram", "Canva", "Edición de video")),
    (r"\b(?:fotos?|fotografia|fotografias)\b", ("Fotografía de productos",)),
    (r"\b(?:sitios? web|paginas? web|tienda online|comercio electronico)\b", ("Desarrollo web",)),
    (r"\b(?:atencion al publico|servicio al cliente|atender clientes)\b", ("Atención al cliente",)),
)


@accion
def pyme_talentos(e, datos, clave):
    o = _oferta(e, datos)
    # No puntuar como falta de habilidad una condición que la ficha no recoge.
    condiciones = [h for h in o.obligatorias + o.deseables if re.search(
        r"^(?:disponibilidad|compromiso|residir|vivir|interes en|puntualidad|responsabilidad)\b",
        _normal(h))]
    posibles = []
    afines = []
    texto = _normal(" ".join([o.titulo, *o.obligatorias, *o.deseables]))
    relacionadas = {h for patron, grupo in _AFINES if re.search(patron, texto) for h in grupo}
    for j in e.jovenes.values():
        if not j.visible or not j.acepta_recomendaciones:
            continue
        if o.activa and (e._like(j.id, o.id, "joven") or e._like(j.id, o.id, "pyme")):
            continue
        obligatorias = [h for h in o.obligatorias if tiene(j.habilidades, h)]
        deseables = [h for h in o.deseables if tiene(j.habilidades, h)]
        if not obligatorias and not deseables:
            habilidades = [h for h in j.habilidades if any(tiene([h], x) for x in relacionadas)]
            if habilidades:
                afines.append({"nombre": j.nombre_anonimo, "area": j.area, "puntaje": None,
                               "coinciden": habilidades, "pendientes": o.obligatorias, "verificar": []})
            continue
        r = compute_match(j, o, e.evidencias_de(j.id))
        if r.puntaje is None:
            continue
        posibles.append({
            "nombre": j.nombre_anonimo, "area": j.area, "puntaje": r.puntaje,
            "coinciden": [h for h in j.habilidades if any(tiene([h], x) for x in obligatorias + deseables)], "principales": len(obligatorias),
            "pendientes": [h for h in o.obligatorias if h not in obligatorias],
            "verificar": [h for h in r.faltantes + r.desconocidos
                          if h not in o.obligatorias + o.deseables],
        })
    posibles.sort(key=lambda p: (p["principales"], p["puntaje"]), reverse=True)
    if condiciones:
        for perfil in posibles + afines:
            perfil["puntaje"] = None
            perfil["pendientes"] = [h for h in perfil["pendientes"] if h not in condiciones]
            perfil["verificar"].extend(condiciones)
    afines.sort(key=lambda p: -len(p["coinciden"]))
    return {"perfiles": (posibles or afines)[:3], "requisitos": o.obligatorias + o.deseables,
            "titulo": o.titulo, "preliminar": not o.activa}
