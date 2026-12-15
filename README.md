# SIPI · Hackatón Samsung

**Sistema Inteligente de Productividad e Inserción.** *Impulsamos pymes, conectamos talentos.*

Un "tinder" entre jóvenes y pymes: los jóvenes encuentran empleo o experiencia real (microproyectos pagados) y las pymes encuentran jóvenes que les resuelvan problemas y fondos para crecer.

## Abrir SIPI en Gradio

La [maqueta navegable](entregables/SIPI/README.md) usa Python 3.12. Con el entorno virtual activo, ejecuta desde la raíz del repositorio lo siguiente.

```sh
cd entregables/SIPI
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python app.py
```

El recorrido usa datos ficticios y funciona sin clave de IA. Las funcionalidades descritas en el prompt son objetivos del equipo.

- 👉 **Antes de programar, lee el [Plan de trabajo](PLAN_DE_TRABAJO.md)**: ramas, carpetas de cada persona y comandos de Git.
- Prompt base: [`prompts/prompt-definitivo-Debora.md`](prompts/prompt-definitivo-Debora.md)

| Carpeta | Contenido |
|---|---|
| [`entregables/`](entregables/) | Entregables oficiales del hackatón |
| [`investigacion/`](investigacion/) | Fuentes, notas y hallazgos de investigación |
| [`Presentacion/`](Presentacion/) | Deck y material para la presentación |
| [`prompts/`](prompts/) | Prompts que usamos con IA, para revisarlos en equipo |

| Persona | Rama |
|---|---|
| Carlos (integrador) | `carlos` |
| Abraham | `abraham` |
| Felipe | `felipe` |
| Débora | `debora` |
