"""Ejecutar con python app.py desde la carpeta de la maqueta."""

import os
from pathlib import Path

import gradio as gr


def cargar_env(ruta: Path = Path(__file__).with_name(".env")) -> None:
    """Lee ``.env`` (CLAVE=valor) si existe. No pisa variables ya definidas, así que en
    Hugging Face Spaces mandan los secretos del Space. ``.env`` no se sube a Git."""
    if not ruta.is_file():
        return
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        valor = valor.strip().strip('"').strip("'")
        if valor:
            os.environ.setdefault(clave.strip(), valor)


cargar_env()

from sipi import becas, entrevista, fondos, joven, pyme
from sipi.comun import acciones as comun
from sipi.interfaz import construir, leer, navegacion


def crear_app() -> gr.Blocks:
    modulos = (pyme, fondos, joven, entrevista, becas)
    with gr.Blocks(title="SIPI · Maqueta visual", fill_width=True, analytics_enabled=False) as demo:
        gr.HTML(
            '<div id="sipi-root"></div>',
            elem_id="sipi-frame",
            apply_default_css=False,
            js_on_load=navegacion(modulos),
            server_functions=[*comun.acciones, *(accion for modulo in modulos for accion in modulo.acciones)],
            **construir(modulos),
        )
    return demo


demo = crear_app()

if __name__ == "__main__":
    demo.launch(
        footer_links=[],
        theme=gr.themes.Base(font=["Arial", "sans-serif"]),
        css=leer("comun/gradio.css"),
    )
