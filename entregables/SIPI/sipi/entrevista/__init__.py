"""Entrevista simulada del joven, adaptada a cada pyme y oportunidad. Se integra en el menú del joven.

El joven dice «Me interesa» en el mazo y SIPI le ofrece practicar la entrevista de ESA pyme
para ESE puesto. Las preguntas y la retroalimentación vienen de ``sipi_preguntas_entrevista``
y ``sipi_retro_entrevista`` (sipi/comun). La práctica es privada: la pyme no la ve.
"""

from sipi.comun.acciones import accion

rol = "joven"
menu = {"entrevista": ("Entrevista simulada", "MessagesSquare")}


@accion
def sipi_entrevistas_joven(e, d, _r):
    """Oportunidades para practicar: primero las que le interesan al joven, luego el resto."""
    joven_id = d.get("joven_id", "camila")
    if joven_id not in e.jovenes:
        return {"oportunidades": []}
    lista = []
    for o in e.oportunidades.values():
        if not o.activa:
            continue
        like = e._like(joven_id, o.id, "joven")
        lista.append({"id": o.id, "titulo": o.titulo, "tipo": o.tipo, "pyme": e.pymes[o.pyme_id].nombre,
                      "interesa": bool(like and like.si), "puntaje": e.match_de(joven_id, o.id).puntaje})
    lista.sort(key=lambda x: (not x["interesa"], -(x["puntaje"] or 0)))
    return {"oportunidades": lista}


acciones = [sipi_entrevistas_joven]
