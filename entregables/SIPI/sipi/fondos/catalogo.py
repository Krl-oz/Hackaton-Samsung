"""Catálogo de fondos y borrador de postulación. Sin llamadas externas."""

from functools import cache
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

BASE = Path(__file__).resolve().parent.parent
LARGO_MAXIMO = 400
CAMPOS = ("nombre", "rubro", "region", "problema", "proyecto")


@cache
def cargar():
    """Lee el catálogo desde la misma fuente que usa la plantilla."""
    env = Environment(loader=FileSystemLoader(BASE))
    return env.get_template("fondos/programas.jinja").module.catalogo


def programa(identificador):
    for item in cargar()["programas"]:
        if item["id"] == identificador:
            return item
    raise KeyError(f"Programa desconocido: {identificador}")


def recomendar(etapa, necesidades):
    """Programas que aplican a la etapa y a alguna necesidad, los específicos primero."""
    necesidades = set(necesidades)
    puntajes = []
    for item in cargar()["programas"]:
        coincidencias = len(necesidades & set(item["necesidades"]))
        if etapa in item["etapas"] and coincidencias:
            puntajes.append((item["general"], -coincidencias, item["id"]))
    # Primero los programas específicos; los generales (asesoría, buscador) al final.
    return [identificador for *_, identificador in sorted(puntajes, key=lambda t: t[:2])]


def _limpiar(negocio):
    datos = {}
    for campo in CAMPOS:
        valor = " ".join(str((negocio or {}).get(campo, "")).split())
        datos[campo] = valor[:LARGO_MAXIMO] or f"[completar {campo}]"
    return datos


def borrador_postulacion(identificador, negocio=None):
    """Arma un borrador editable con los datos que escribió la pyme.

    Desde el navegador llega un solo objeto ``{"id": ..., "negocio": {...}}``: las
    funciones de servidor de Gradio reciben un único argumento.

    Modo plantilla: no usa IA ni inventa cifras. Cuando exista sipi/comun/ia.py,
    la IA podrá redactarlo a partir de este mismo esquema, con este texto como respaldo.
    """
    if isinstance(identificador, dict):
        identificador, negocio = identificador.get("id"), identificador.get("negocio")
    item = programa(identificador)
    d = _limpiar(negocio if isinstance(negocio, dict) else {})
    encabezado = (
        f"Borrador para: {item['nombre']} ({item['institucion']})\n"
        f"Negocio: {d['nombre']} · {d['rubro']} · Región {d['region']}\n"
    )
    if item["tipo"] == "Fondo concursable":
        cuerpo = (
            "1. Descripción del negocio\n"
            f"{d['nombre']} es un negocio de {d['rubro'].lower()} ubicado en la Región {d['region']}. "
            "[Agregar: años funcionando, productos principales, número de trabajadores y ventas aproximadas.]\n\n"
            "2. Problema u oportunidad\n"
            f"{d['problema']}\n\n"
            "3. Proyecto propuesto\n"
            f"{d['proyecto']}\n"
            "[Agregar: en qué se invertiría el apoyo, con cotizaciones.]\n\n"
            "4. Resultados esperados\n"
            "[Agregar 2 o 3 indicadores medibles, por ejemplo: pedidos registrados al mes, ventas por canal digital.]\n\n"
            "5. Empleo\n"
            "El proyecto considera sumar a una persona joven, primero con un microproyecto pagado y, "
            "si los resultados acompañan, con una contratación formal."
        )
    elif item["tipo"] == "Subsidio a la contratación":
        cuerpo = (
            "Resumen para preparar la postulación como empleador\n"
            f"- Puesto: [nombre del cargo], relacionado con: {d['proyecto']}\n"
            "- Persona a contratar: [nombre], [edad]. Verificar en el sitio oficial que cumpla los requisitos.\n"
            "- Tipo de contrato y jornada: [indefinido / plazo fijo] · [completa / parcial]\n"
            "- Fecha de inicio: [dd-mm-aaaa]\n\n"
            "Antes de postular\n"
            "- Contrato firmado y cotizaciones pagadas.\n"
            "- Revisar las condiciones vigentes para empleadores en el sitio oficial."
        )
    elif item["tipo"] == "Asesoría gratuita":
        cuerpo = (
            "Mensaje para pedir una primera reunión\n"
            f"Hola, soy de {d['nombre']}, un negocio de {d['rubro'].lower()} en la Región {d['region']}. "
            f"Nuestro principal desafío es: {d['problema']} "
            f"Nos gustaría avanzar en: {d['proyecto']} "
            "¿Podemos agendar una primera reunión para revisar opciones de apoyo?"
        )
    else:
        cuerpo = (
            "Notas para tu postulación\n"
            f"- Problema: {d['problema']}\n"
            f"- Qué quieres lograr: {d['proyecto']}\n"
            "- Revisa los requisitos y documentos en el sitio oficial."
        )
    pie = f"\n\nFuente del programa: {item['enlace']}\nRevisa las bases vigentes antes de postular."
    return {"titulo": f"Borrador · {item['nombre']}", "texto": encabezado + "\n" + cuerpo + pie, "modo": "plantilla"}
