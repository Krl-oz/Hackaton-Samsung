"""Prepara la interfaz de demostración sin archivos compilados ni llamadas externas."""

import json
from base64 import b64encode
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from .comun.estado import COSTOS
from .comun.modelos import nombre_publico

BASE = Path(__file__).resolve().parent


def leer(nombre):
    return (BASE / nombre).read_text(encoding="utf-8")


def recurso(nombre):
    return b64encode((BASE / "recursos" / nombre).read_bytes()).decode("ascii")


def construir(modulos):
    env = Environment(
        loader=FileSystemLoader(BASE), autoescape=True, undefined=StrictUndefined,
        trim_blocks=True, lstrip_blocks=True,
    )
    perfiles = json.loads(leer("datos/jovenes.json"))
    # Portada, macros y plantillas estáticas de la pyme nunca acreditan un match.
    env.globals.update(
        personas=[dict(p, name=nombre_publico(p["name"])) for p in perfiles],
        oferta=json.loads(leer("datos/oferta.json")),
        iconos=json.loads(leer("recursos/iconos.json")),
        costos_creditos={concepto: costo for concepto, (_, costo, _) in COSTOS.items()},
    )
    vistas = {}
    estilos = [leer("comun/estilos.css")]
    for modulo in modulos:
        carpeta = modulo.__name__.split(".")[-1]
        for clave, (nombre, icono) in modulo.menu.items():
            if clave in vistas:
                raise ValueError(f"Ruta repetida en {carpeta}: {clave}")
            vistas[clave] = dict(rol=modulo.rol, nombre=nombre, icono=icono,
                                 archivo=f"{carpeta}/{clave}.html")
        # Cada módulo puede entregar datos a sus plantillas con un dict `globales`.
        env.globals.update(getattr(modulo, "globales", {}))
        css = BASE / carpeta / "estilos.css"
        if css.is_file():
            estilos.append(css.read_text(encoding="utf-8"))

    contenido = env.get_template("comun/base.html").render(
        vistas=vistas, perfiles_joven=perfiles, pasos=json.loads(leer("datos/recorrido.json")),
        presentacion=json.loads(leer("datos/presentacion.json")),
    )
    css = "\n".join(estilos)
    return {
        "contenido": contenido,
        "estilos": css.replace("BAKERY_BASE64", recurso("pasteleria.webp"))
                       .replace("PEOPLE_BASE64", recurso("personas.webp")),
        "fuente": recurso("inter.woff2"),
    }


def navegacion(modulos):
    """Cada módulo puede registrar sus propios eventos sobre el panel persistente."""
    scripts = [leer("comun/navegacion.js"), "{\n" + leer("comun/mazo.js") + "\n}"]
    for modulo in modulos:
        script = Path(modulo.__file__).with_name("eventos.js")
        if script.is_file():
            scripts.append("{\n" + script.read_text(encoding="utf-8") + "\n}")
    return "\n".join(scripts)
