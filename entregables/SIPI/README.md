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

Prototipo de Gradio con dos vistas. Dulce Sur busca ayuda para ordenar los pedidos y Camila quiere sumar su primera experiencia laboral. **Probar demostración** recorre diez pantallas.

Ya funcionan el motor de compatibilidad, el estado de la demo (likes, match mutuo y microproyectos), la IA con modo de respaldo, el mazo de swipe y la sección **Fondos y subsidios**. Varias pantallas todavía muestran ejemplos fijos mientras cada integrante las conecta al estado. Los pagos nunca se procesan: se muestran como acordados.

## Iniciar

Usa Python 3.12. Abre una terminal en esta carpeta, `entregables/SIPI`. Desde un entorno virtual activo ejecuta lo siguiente.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python app.py
```

Abre la dirección local que muestra Gradio. Para detener el proceso usa Ctrl+C. La aplicación incluye las imágenes y la fuente. Se puede ejecutar sin clave de IA.

**Con IA.** Copia `.env.example` como `.env` en esta carpeta y pega tu clave después de `ANTHROPIC_API_KEY=`. `app.py` lo lee al iniciar y `.env` no se sube a Git. No compartas la clave en chats ni la escribas en archivos versionados.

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

Cada módulo tiene una lista `acciones` con sus funciones de Python para `server_functions` de Gradio. Las acciones compartidas están en `sipi/comun/acciones.py` (ver la sección siguiente). Si tu pantalla necesita eventos, crea `eventos.js` junto al `__init__.py` de tu módulo. Registra el evento en `panel` y comprueba `panel.dataset.vista` antes de actuar. Por ejemplo, en la vista del CV ese valor es `cv`, y puedes limitar sus estilos con `.screens[data-vista="cv"]`.

El estado de la demo se separa por pestaña, pero no hay autenticación: antes de conectar perfiles reales, valida los permisos del usuario en el servidor. Todas las vistas se entregan juntas al navegador. Usa únicamente datos ficticios.

## Estado, match y mazo (para todo el equipo)

Estos archivos son de Carlos. Úsalos desde tu módulo sin editarlos; si te falta un campo o una acción, pídelo.

| Archivo | Qué tiene |
|---|---|
| `sipi/comun/modelos.py` | Contrato de datos: `Joven`, `Pyme`, `Oportunidad`, `Like`, `Match`, `Microproyecto`, `Evidencia`, `Recurso` y `Programa`. |
| `sipi/datos/semilla.json` | Datos ficticios: 5 pymes, 20 oportunidades, 10 jóvenes y recursos de aprendizaje. `jovenes.json` y `oferta.json` siguen para las plantillas antiguas. |
| `sipi/comun/match.py` | `compute_match(joven, oportunidad)` (alias `computeMatch`). Sin IA y sin atributos protegidos. |
| `sipi/comun/estado.py` | Mazos, likes, match mutuo, entrevista, curso completado, ciclo del microproyecto y portafolio. |
| `sipi/comun/ia.py` | Llamadas a Claude con respaldo: explicación del match, CV, diagnóstico, borrador de postulación, entrevista y chat. |
| `sipi/comun/acciones.py` | Funciones que las pantallas llaman desde JavaScript. |
| `sipi/comun/mazo.js` | Mazo de swipe compartido. |

**Nombres de campos.** En Python se usan minúsculas con guion bajo: la oportunidad trae `preguntas_pyme` (hasta 3) y `que_valora`, que el plan menciona como `preguntasPyme` y `queValora`.

**Poner el mazo en una pantalla.** Una sola línea en tu plantilla:

```jinja
{{ui.mazo('joven')}}                               {# oportunidades para Camila #}
{{ui.mazo('pyme', oportunidad='ds-catalogo')}}     {# candidatos de esa oferta #}
```

Incluye deslizar con el mouse o el dedo, botones, flechas ← y → del teclado, "¿Por qué este %?" con el recurso y "Marcar como completado" (el % sube en vivo), el perfil anónimo para la pyme, "Ver como lista" y la pantalla "¡Es un match!" con "Agendar entrevista".

**Llamar a Python desde tu `eventos.js`.** Usa el ayudante `sipi`, que agrega el id de la pestaña:

```js
const r = await sipi("sipi_mazo_joven", {joven_id: "camila"});
if (!r.ok) aviso(r.error, "error");   // el mensaje ya está listo para mostrarlo
```

**Avisos tipo toast.** `aviso(mensaje, tipo)` muestra un aviso abajo a la derecha que se cierra solo. Tipos: `info`, `exito` y `error`. Úsalo para confirmar acciones ("Oferta publicada") y mostrar errores, en vez de armar uno propio en cada pantalla.

Cada acción recibe **un solo objeto**. Gradio junta varios argumentos en una lista, así que `server.fn(a, b)` llega a Python como `fn([a, b])`. Todas devuelven `{ok: true, ...}` o `{ok: false, error}` y nunca botan la demo.

| Acción | Datos | Devuelve |
|---|---|---|
| `sipi_mazo_joven` | `joven_id` | `tarjetas` con oportunidad, pyme, match, 3 razones y brecha |
| `sipi_mazo_pyme` | `oportunidad_id` | `tarjetas` anonimizadas de quienes dijeron "Me interesa" |
| `sipi_decidir` | `joven_id`, `oportunidad_id`, `de` (`joven` o `pyme`), `si` | `match` si ambos dijeron que sí, y `visible` (si el joven tiene el perfil oculto, la pyme no lo verá) |
| `sipi_match` | `joven_id`, `oportunidad_id` | `match` con puntaje, cumplidos, faltantes y resumen |
| `sipi_explicar_match` | `joven_id`, `oportunidad_id`, `para` (`joven` o `pyme`) | explicación, `modo_demo` y `recursos` para la brecha. Con `para: "pyme"`, resumen anónimo del candidato y sin recursos |
| `sipi_completar_curso` | `joven_id`, `habilidad`, `oportunidad_id` | `antes` y el `match` nuevo |
| `sipi_mis_matches` | `joven_id` | `matches`, `habilidades` y `portafolio` |
| `sipi_ofertas_pyme` | `pyme_id` | `ofertas` de esa pyme |
| `sipi_publicar` | campos de `Oportunidad` | la `oportunidad` publicada (valida pago mayor a cero y 1 a 4 semanas) |
| `sipi_agendar` | `match_id`, `fecha_hora` | el `match` con la entrevista y su reunión de Zoom en `reunion` (ambas simuladas: no se crea nada en Zoom ni se envían correos) |
| `sipi_microproyecto` | `match_id`, `paso` (`iniciar`, `entregar`, `ajustes`, `aprobar`), `texto` | la `ficha` actualizada; al aprobar se crea la evidencia |
| `sipi_restablecer` | `avanzado` (opcional) | estado inicial, o el paso 7 del guion con la entrega lista |
| `sipi_preparar_paso` | `paso` (1 a 4) | carga el estado sembrado de ese paso de la demo |
| `sipi_eliminar_datos` | `joven_id` | borra perfil, likes, matches y evidencias |
| `sipi_visibilidad` | `joven_id`, `visible`, `consentimiento` | `visible`. Mostrar el perfil exige `consentimiento: true`; ocultarlo no |
| `sipi_modo_ia` | — | `ia`: si hay clave de IA activa |
| `sipi_creditos` | — | `costos`: {concepto: {`rol`, `creditos`, `nombre`}}, para mostrar el costo junto a cada botón con IA |
| `sipi_gastar_creditos` | `concepto` (hoy solo `borrador_fondos`) | `gasto`. Para funciones con IA de otros módulos que no pasan por estas acciones: llamarla antes y, si responde `ok: false`, mostrar el error y no seguir |

Acciones de IA (todas devuelven `datos` y `modo_demo`):

| Acción | Datos | `datos` trae |
|---|---|---|
| `sipi_chat` | `rol` (`pyme` o `joven`), `historial` [{`de`: `usuario`/`asistente`, `texto`}], `pantalla` | `mensaje`, `opciones` (botones de respuesta rápida) y `accion_sugerida` (una pantalla o vacío) |
| `sipi_revisar_cv` | `texto`, `consentimiento: true`, `joven_id` (por defecto `camila`) | `perfil` extraído, `puntaje`, `rubrica`, `mejoras` [{`antes`, `despues`, `motivo`}] y `guardado`. El `perfil` queda en `joven.perfil_cv`; el texto del CV no se guarda. Sin `consentimiento` responde un error. En modo demo el perfil de ejemplo es de Camila y solo se guarda para ella |
| `sipi_cv_para_oferta` | `oportunidad_id`, `joven_id` (por defecto `camila`) | "Generar mi CV para este cargo": `resumen`, `habilidades` (lo que pide la oferta primero), `proyectos` (los revisados por pymes primero), `palabras_clave`, `cambios` [{`cambio`, `motivo`}], `brechas` [{`habilidad`, `recursos`}], `quitadas`, `nombre`, `oportunidad` y `pyme`. Nunca agrega habilidades que el joven no tiene: si la IA lo intenta, se quitan y quedan en `quitadas`. Lo que falta va en `brechas`, con su curso. Sin IA: CV de ejemplo de Camila para Dulce Sur, o una plantilla que reordena el perfil |
| `sipi_diagnosticar` | `pyme_id`, `respuestas` | `diagnostico`, `acciones` (cada una con su `oferta` sugerida) y `advertencias`; además `borradores`: ids en borrador listos para publicar |
| `sipi_preguntas_entrevista` | `oportunidad_id`, `joven_id` | `preguntas` [{`tipo`, `texto`}] adaptadas a esa pyme y ese puesto |
| `sipi_retro_entrevista` | `oportunidad_id`, `pregunta`, `respuesta` | `bien`, `mejorar`, `respuesta_modelo`, `puntaje` |

**Asistente y Restablecer demo (ya incluidos).** La barra superior tiene el botón **Asistente** en ambos roles: abre un panel lateral que usa `sipi_chat`, con una conversación por rol que solo vive en la pestaña. Al cambiar de rol se oculta la otra y no se envía a la IA. Para abrirlo desde tu pantalla, agrega `data-asistente` a cualquier botón; no hace falta armar otro chat. El menú lateral tiene **Restablecer demo**, que pide confirmación, vuelve a los datos de ejemplo y borra las conversaciones. Si tu pantalla borra datos (por ejemplo "Eliminar mis datos"), llama también a `olvidarChat()`. Lo que sugiere la IA es un borrador: la persona lo revisa y confirma antes de publicar o guardar.

**Créditos.** Toda respuesta trae `creditos` ({`joven`, `pyme`}) y el contador de la barra superior se actualiza solo. Parten en 10 (joven) y 20 (pyme, paquete Inicio). Cobran: `sipi_revisar_cv` 1, `sipi_cv_para_oferta` 2, `sipi_preguntas_entrevista` 3, `sipi_diagnosticar` 3, `sipi_publicar` 5 y `sipi_agendar` 1 (Zoom); el borrador de fondos, 3 con `sipi_gastar_creditos`. Solo se descuenta si la acción sale bien; si no alcanza, la acción no se hace y responde `ok: false` con el motivo. Completar un curso nuevo suma 2 y aprobar un microproyecto suma 5 (llega en `ganancia` y se avisa). No hay cobros reales ni se piden datos de pago. Valores en `COSTOS` de `sipi/comun/estado.py`.

**Estado y privacidad.** El estado va por pestaña y se guarda en `.sesiones/<id>.json` después de cada acción que cambia algo (no se sube a Git; los archivos de más de 2 días se borran al iniciar). Recargar la página o reiniciar el servidor lo recupera; una pestaña nueva parte de los datos de ejemplo, que nunca se modifican. El chat y el texto del CV no se guardan; del CV se guarda solo el perfil que extrae la IA. `SIPI_SESIONES=off` desactiva el guardado. El perfil de cada joven es **invisible por defecto**: en los datos de ejemplo solo Camila dio su consentimiento. Si un joven oculto dice "Me interesa", el mazo le ofrece mostrar su perfil, y ese clic es el consentimiento. En el perfil del joven, `sipi_visibilidad` sirve para el interruptor "Mostrar mi perfil a las pymes".

Para una función nueva de tu módulo, sigue el mismo patrón y agrégala a la lista `acciones` de tu `__init__.py`.

**Datos para tus plantillas.** Si tu `__init__.py` define un diccionario `globales`, sus claves quedan disponibles en todas las plantillas. Usa nombres propios de tu módulo para no chocar.

**IA.** Sin `ANTHROPIC_API_KEY`, o si la API falla o tarda más de 15 s, cada función de `ia.py` responde con un respaldo y `modo_demo: true`. Con `SIPI_IA=off` se fuerza el modo demo para ensayar.

## Modo presentación (demo de 1 minuto)

Abre la app con `?presentar` al final de la dirección (por ejemplo `http://127.0.0.1:7860/?presentar`) o pulsa **P**. Aparece una barra con los 4 pasos del guion de [`Presentacion/guion-pitch.md`](../../Presentacion/guion-pitch.md). Los pasos y sus pantallas se editan en `sipi/datos/presentacion.json`.

| Tecla | Qué hace |
|---|---|
| **1** a **4** | Va a la pantalla del paso y conserva lo que se hizo en vivo. |
| **Mayús + 1** a **4**, o **Respaldo** | Carga el estado sembrado de ese paso y va a su pantalla. Es el plan B si algo falla. |
| **R** dos veces, o **Restablecer** dos veces | Vuelve al paso 1 con el estado inicial. |
| **P** | Muestra u oculta la barra. |

Las teclas no actúan mientras se escribe en un campo.

| Paso | Pantalla | Estado sembrado |
|---|---|---|
| 1 · Publicar | `diagnosis` | Dulce Sur con el microproyecto `ds-catalogo` en **borrador** (`activa: false`). Publicarlo con `sipi_publicar` y el mismo `id` lo activa. |
| 2 · Curso y match | `jobs` | Publicado: Camila lo ve primero, con 71 % y la brecha "Excel intermedio". |
| 3 · ¡Es un match! | `matches` | Camila completó el curso y dijo "Me interesa": la pyme la ve como "Camila R.". |
| 4 · Portafolio | `yprofile` | Siempre sembrado ("dos semanas después"): entrega aprobada y evidencia "revisado por Dulce Sur" en el portafolio. |

Al abrir la barra desde la portada, la demo parte sembrada en el paso 1. Si el botón de publicar del paso 1 todavía no está conectado, usa **Mayús + 2** para seguir.

## Compartir la maqueta

Para preparar un Space de Gradio, usa el **contenido de esta carpeta** como raíz del Space. Incluye `app.py`, `README.md`, `requirements.txt` y todo `sipi/`. Deja fuera el entorno virtual y las credenciales. El archivo `.env.example` documenta `ANTHROPIC_API_KEY`, que en el Space se configura como secreto.

## Recursos visuales

Inter y Lucide incluyen sus licencias en `sipi/recursos/`. La foto y los retratos son imágenes ficticias generadas con la herramienta integrada de imágenes de OpenAI. Las indicaciones originales se conservan en [IMAGENES.md](sipi/recursos/IMAGENES.md).
