---
title: SIPI
emoji: 🟦
colorFrom: blue
colorTo: indigo
sdk: gradio
sdk_version: 6.30.0
app_file: app.py
---

# SIPI · Impulsamos pymes, conectamos talentos

Maqueta navegable de Gradio con dos vistas. Dulce Sur busca ayuda para ordenar los pedidos y Camila quiere sumar su primera experiencia laboral. **Probar demostración** recorre diez pantallas. Los chats, el perfil, los porcentajes y los montos son ejemplos fijos. La IA, el motor de compatibilidad, las postulaciones, los fondos y los pagos siguen pendientes.

## Iniciar

Usa Python 3.12. Abre una terminal en esta carpeta, `entregables/SIPI`. Desde un entorno virtual activo ejecuta lo siguiente.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python app.py
```

Abre la dirección local que muestra Gradio. Para detener el proceso usa Ctrl+C. La aplicación incluye las imágenes y la fuente. Se puede ejecutar sin clave de IA.

Para crear el entorno en Windows desde PowerShell, usa `py -3.12 -m venv .venv` y `.\.venv\Scripts\Activate.ps1`. También puedes reemplazar `python` por `.\.venv\Scripts\python.exe` en los tres comandos. En macOS o Linux, usa `python3.12 -m venv .venv` y `source .venv/bin/activate`.

## Trabajo por ramas

| Rama | Carpeta | Dónde comenzar |
|---|---|---|
| `carlos` | `sipi/comun/`, `sipi/datos/`, `sipi/recursos/` | `app.py`, `sipi/interfaz.py`, navegación, estilos generales y datos compartidos |
| `felipe` | `sipi/pyme/` | `chat.html`, `diagnosis.html`, `budget.html`, `offers.html` y `matches.html` |
| `abraham` | `sipi/joven/` | `cv.html`, `ychat.html`, `jobs.html`, `learn.html` y `status.html` |
| `debora` | `sipi/fondos/` | `library.html`, `resumen.html`, fuentes y documentación |

1. Trae la última versión integrada de `main` a tu rama personal antes de editar.
2. Abre el `__init__.py` de tu carpeta. Cada entrada de `menu` contiene la clave de navegación, el título y un icono de `sipi/recursos/iconos.json`.
3. Edita la plantilla del mismo nombre. Para agregar otra pantalla, elige una clave única, crea su archivo HTML y registra la entrada en tu menú. Por ejemplo, `"fondos": ("Fondos", "Wallet")` usa `sipi/fondos/fondos.html`. Conecta botones con `data-go="fondos"`.
4. Los estilos locales van en `estilos.css` dentro del módulo. Usa selectores específicos de tu pantalla. El cargador los incluye al iniciar. Reinicia Gradio para ver los cambios.
5. Ejecuta las pruebas, revisa ambos roles en el navegador y abre un pull request desde tu rama hacia `main`. Carlos revisa la integración.

## Cómo está construida

`app.py` monta un `gr.Blocks` con un componente `gr.HTML`. Python y Jinja generan las vistas desde los módulos. `sipi/comun/ui.html` contiene elementos compartidos y `sipi/comun/navegacion.js` cambia las pantallas en el navegador. El selector de rol y el índice del recorrido son locales a la pestaña. El recorrido se edita en `sipi/datos/recorrido.json`.

Cada módulo reserva una lista `acciones` para registrar sus futuras funciones de Python en `server_functions` de Gradio. Las listas están vacías en esta versión. Si tu pantalla necesita eventos, crea `eventos.js` junto al `__init__.py` de tu módulo. Registra el evento en `panel` y comprueba `panel.dataset.vista` antes de actuar. Por ejemplo, en la vista del CV ese valor es `cv`, y puedes limitar sus estilos con `.screens[data-vista="cv"]`.

Antes de conectar perfiles reales, separa los datos por sesión y valida los permisos del usuario en el servidor. Todas las vistas de esta maqueta se entregan juntas al navegador. Usa únicamente datos ficticios.

## Compartir la maqueta

Para preparar un Space de Gradio, usa el **contenido de esta carpeta** como raíz del Space. Incluye `app.py`, `README.md`, `requirements.txt` y todo `sipi/`. Deja fuera el entorno virtual y las credenciales. El archivo `.env.example` solo documenta el nombre de una variable futura.

## Recursos visuales

Inter y Lucide incluyen sus licencias en `sipi/recursos/`. La foto y los retratos son imágenes ficticias generadas con la herramienta integrada de imágenes de OpenAI. Las indicaciones originales se conservan en [IMAGENES.md](sipi/recursos/IMAGENES.md).
