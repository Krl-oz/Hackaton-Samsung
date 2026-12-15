"""Ejecutar con python app.py desde la carpeta de la maqueta."""

import gradio as gr

from sipi import becas, fondos, joven, pyme
from sipi.comun import acciones as comun
from sipi.interfaz import construir, leer, navegacion


def crear_app() -> gr.Blocks:
    modulos = (pyme, fondos, joven, becas)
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
