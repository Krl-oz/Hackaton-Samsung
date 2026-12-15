# Progreso y observaciones

Registro del avance por rama y de lo que cada integrante debería revisar. Lo mantiene Débora; **cualquiera puede agregar una entrada al final de su sección** por Pull Request.

Última actualización: **2026-12-15 (tarde)**, después de los PR #3 a #7 de `carlos` y con el PR de `debora` sobre becas y fondos.

## Estado general

| Rama | Estado respecto de `main` | Avance |
|---|---|---|
| `main` | — | Gradio con estado compartido, motor de match con pruebas, IA con respaldo, mazo de swipe, match mutuo, modo presentación, asistente por rol y fondos. |
| `carlos` | Integrada (PR #3 a #7) | Modelos, estado, match, IA, acciones para las pantallas, toasts, asistente y estado guardado en JSON. |
| `debora` | PR abierto (becas y fondos) | Fondos revisados, pantalla **Becas y programas** del joven, pitch y deck. |
| `felipe` | **3 commits sin integrar · 6 atrás** | Asistente guiado de la pyme y diagnóstico dinámico. Falta abrir el PR. |
| `abraham` | ⚠️ **Sin commits propios · 23 atrás** | Nada subido todavía. Todo el lado del joven depende de esta rama. |

> **Todos:** antes de seguir, traigan `main` a su rama: `git switch TU-RAMA` → `git fetch origin` → `git merge origin/main`.

## Recordatorio: qué tiene que funcionar sí o sí

La pauta da **2 min de pitch, 1 min de demo y 1 pregunta** (detalle en [`Presentacion/guion-pitch.md`](../Presentacion/guion-pitch.md)). El pitch ahora se centra en el valor agregado: **SIPI parte de un problema de la pyme y genera la experiencia** (ver la sección "Nuestro valor agregado" del guion).

| Paso de la demo | Responsable | Estado (revisado en el código de `main`) |
|---|---|---|
| 1. Dulce Sur publica el microproyecto desde el diagnóstico | Felipe + Carlos | `sipi_publicar` y `sipi_diagnosticar` existen. **Falta el botón que publique desde el diagnóstico** (el diagnóstico de Felipe aún no está en `main` y no crea la oferta). |
| 2. Camila completa un curso, su % sube en vivo → "Me interesa" | Abraham + Carlos | `sipi_completar_curso` y el mazo compartido existen. Revisar en la app real. |
| 3. Dulce Sur dice "Sí" → **"¡Es un match!"** | Felipe + Carlos | Match mutuo en `estado.py` y en el mazo compartido. Revisar en la app real. |
| 4. Portafolio de Camila con el microproyecto aprobado | Abraham | Acción `sipi_mis_matches` → `portafolio` lista; falta la pantalla de Abraham. |

## Necesidades abiertas (15-12, tarde)

### A. Entrevista simulada adaptada a cada oferta y pyme

La idea del equipo: **la pyme cuenta su problema en el chatbot → la IA arma la oferta → el joven dice "Me interesa" → la IA genera una entrevista para ese cargo y esa pyme**. Hoy cada pieza existe por separado, pero no están unidas:

| Eslabón | Estado | Responsable | Qué falta |
|---|---|---|---|
| 1. Chatbot de la pyme → diagnóstico | 🟡 En la rama `felipe`, sin integrar | Felipe | Abrir el PR. Hoy usa reglas locales (`pyme/asistente.py`), no `sipi_diagnosticar`. |
| 2. Diagnóstico → oferta publicada | 🔴 Falta | Felipe (con Carlos) | Botón **"Publicar como microproyecto"** que llame a `sipi_publicar` con `titulo`, `descripcion` (**con las palabras de la pyme**, por ejemplo "se me pierden los pedidos"), `entregable`, `obligatorias` (del perfil sugerido), `pago_clp`, `plazo_semanas`, `preguntas_pyme` y `que_valora`. |
| 3. Joven → "Me interesa" | 🟢 En `main` | Carlos | — |
| 4. Entrevista simulada | 🟡 Motor listo, sin pantalla | Abraham | Mostrar **"Prepárate para esta entrevista"** apenas el joven da "Me interesa" (sin esperar el match). Pantalla: una pregunta a la vez con `sipi_preguntas_entrevista`, cuadro de respuesta y retroalimentación con `sipi_retro_entrevista` (bien, mejorar, respuesta modelo y puntaje). Es privada: la pyme no la ve. |

Para la demo de 1 minuto sigue siendo opcional (P1): va en el anexo y en la respuesta al jurado.

### Reunión por Zoom (decisión del equipo)

El pitch dice que, tras el match, la pyme agenda la reunión **con un enlace de Zoom automático**. En el prototipo basta con mostrarlo: **Carlos**, al agendar (`mazo.js`, aviso "Entrevista agendada para el…"), agregar una línea como *"Te enviamos el enlace de Zoom por correo"* o un enlace de ejemplo. No hace falta integrar la API de Zoom.

### C. CV adaptado a cada cargo o proyecto (nuevo, P1)

Decisión del equipo: **el joven sube su CV una vez y la IA lo reescribe para cada cargo o proyecto que generó la pyme.** Especificación completa en el prompt definitivo (v8, sección P1).

| Pieza | Estado | Responsable | Qué falta |
|---|---|---|---|
| Subir el CV una vez y extraer el perfil | 🟡 `revisar_cv` existe, pero el perfil **no se guarda** | Carlos | Guardar en `Joven` el **perfil estructurado** que devuelve `revisar_cv` (no el texto original, por privacidad). Hoy `acciones.py` dice que "el CV no se guarda": ajustar a "se guarda el perfil, no el texto". |
| Reescribir el CV para una oferta | 🔴 Falta | Carlos | `ia.cv_para_oferta(joven, oportunidad, pyme)` con esquema (`resumen`, `habilidades` ordenadas, `proyectos` relevantes, `palabras_clave`, `cambios` con su motivo, `brechas` aparte), respaldo por plantilla y acción `sipi_cv_para_oferta`. Prueba: el CV **no agrega habilidades que el joven no tiene**. |
| Pantalla | 🔴 Falta (`cv.html` es estático) | Abraham | En "Mi currículum": pegar el CV, consentimiento y perfil extraído. En cada oferta o match: botón **"Generar mi CV para este cargo"** con vista de documento, "Copiar" y enlace a "Practicar entrevista". Las brechas enlazan a "Becas y programas". |

### D. Modelo de créditos (decisión del equipo, viabilidad)

El joven parte con **10 créditos gratis** y gana más al aprender (+2 por curso, +5 por microproyecto aprobado); **la pyme compra paquetes** desde $9.990. Tabla completa en [`Presentacion/guion-pitch.md`](../Presentacion/guion-pitch.md#modelo-de-créditos-viabilidad). Para el prototipo **no se cobra nada de verdad**; basta con mostrarlo:
- **Carlos:** un contador de créditos en la barra superior de cada rol (joven: 10; pyme: 20 del paquete Inicio) que descuente al usar cada acción con IA. Nunca pedir datos de pago.
- **Abraham y Felipe:** mostrar el costo en créditos junto a cada botón con IA ("Generar mi CV para este cargo · 2 créditos").

### B. Programas para jóvenes y fondos de la pyme

Detalle y fuentes en [`investigacion/programas-jovenes-y-pymes.md`](../investigacion/programas-jovenes-y-pymes.md).

- **Carlos:** el PR de `debora` cambia **una línea de `app.py`** para registrar el módulo `sipi/becas` (menú del joven).
- **Carlos y Abraham:** en `sipi/datos/semilla.json` los cursos de "Mejorar habilidades" siguen con `"TODO: verificar enlace"` e institución "Por verificar". Propuesta para enlazarlos a programas reales y gratuitos:

  | Recurso | Programa sugerido | Enlace |
  |---|---|---|
  | `r-datos` (análisis de datos), `r-excel-intermedio` | Becas Google · Talento Digital (análisis de datos) | https://talentodigitalparachile.cl/ |
  | `r-web` (desarrollo web) | Cisco Networking Academy o Talento Digital | https://www.netacad.com/ |
  | `r-canva`, `r-instagram`, `r-fotos`, `r-whatsapp`, `r-redaccion`, `r-atencion`, `r-ingles` | Santander Open Academy (cursos gratuitos) | https://www.santanderopenacademy.com/ |

  Antes de publicar un enlace a un curso específico, abrirlo y confirmar que existe y es gratuito.
- **Felipe:** el **Programa Aprendices** (SENCE) pide **5 o más trabajadores**: Dulce Sur (3) no califica. Si el simulador o el diagnóstico mencionan subsidios, usar el **SUE**.
- **Todos (pitch):** la convocatoria de Talento Digital cierra hoy 15-12; no decir que está abierta. El "Subsidio al Empleo Joven" ya no existe: es el **SUE**.

---

## Débora (`debora`)

**Hecho**
- `sipi/fondos/`: **Fondos y subsidios** con 7 programas revisados (SUE, Aprendices, Crece, Capital Semilla, Centros de Negocios, Franquicia Tributaria y Chile Emprende). Corregido: la Franquicia Tributaria pide planilla **anual** sobre 35 UTM, no mensual.
- **Arreglado el error de "Preparar mi postulación"** que avisó Carlos: el navegador ahora envía un solo objeto `{id, negocio}` y Python acepta ese formato (con prueba).
- `sipi/becas/`: pantalla nueva del joven **Becas y programas** con 11 programas (Talento Digital, Becas Google, Forge, Samsung Innovation Campus, Cisco, Santander Open Academy, Laboratoria, SUE, Aprendices, BNE y Capital Semilla), filtro por interés y edad, y 4 pruebas.
- `Presentacion/`: guion del pitch centrado en el valor agregado y deck `SIPI-pitch.pptx` con notas del orador.
- `investigacion/`: competencia y programas para jóvenes y pymes, con fuentes.
- Este documento y `PLAN_DE_TRABAJO.md` actualizados al estado de `main`.

**Pendiente**
- Probar en el navegador real "Preparar mi postulación" y la pantalla de becas (se probaron con pruebas y en simulación).
- Verificar las cifras del pitch en el INE y el SII, en especial "7 de cada 10 pymes sin trabajadores", que sostiene el argumento principal.
- Entrevistas rápidas a jóvenes para la frase de evidencia de la lámina 2.
- `docs/DEMO.md` y README final.

## Carlos (`carlos`)

**Observaciones**
1. **Traer `main` a tu rama**: está 3 commits atrás y sin la maqueta.
2. **Camino crítico:** todavía no existen `sipi/comun/modelos.py`, `estado.py`, `match.py` ni `ia.py`. Los pasos 2 y 3 de la demo dependen de ellos. Sugerencia de orden: `match.py` con pruebas (es el análisis de datos que pide el jurado) → `estado.py` (likes, match mutuo, estados del microproyecto) → `ia.py` con respaldo.
3. **Pasar datos de cada módulo a las plantillas.** `interfaz.py` solo entrega `personas`, `oferta` e `iconos`. Propuesta: en `construir`, agregar `env.globals.update(getattr(modulo, "globales", {}))` por módulo. Mientras tanto, fondos lee su catálogo desde `sipi/fondos/programas.jinja`.
4. **La prueba `test_enlaces_y_recorrido` toma cualquier `<option>` como paso del recorrido de la demo.** Ningún módulo puede usar `<select>`. Propuesta: que el parser solo cuente los `<option>` dentro de `.tour`.
5. **El recorrido (`recorrido.json`) tiene 10 pasos**, pero la demo oficial es de 1 minuto con 4 pasos. Ajustarlo o agregar el **modo presentación** con atajos para saltar a cada paso.
6. Agregar a la oportunidad `preguntasPyme` y `queValora` (entrevista adaptada) desde el inicio.
7. El README de la app dice que "los fondos siguen pendientes": actualizarlo al integrar `debora`.

**Actualización de Carlos (2026-12-15)**

Hecho
- Observación 1: `carlos` está al día con `main`.
- Observaciones 2 y 6: `modelos.py`, `match.py`, `estado.py` e `ia.py` ya están en `main` (PR #3). La oportunidad trae `preguntas_pyme` y `que_valora` (en Python, con guion bajo).
- Observación 7: el README de la app ya no dice que los fondos están pendientes.
- `sipi/comun/acciones.py` conecta las pantallas con el estado, separado por pestaña, y `{{ui.mazo('joven')}}` / `{{ui.mazo('pyme')}}` agrega el mazo de swipe completo (PR #4). Probado en el navegador: 71 % → 100 % al completar el curso, "Me interesa", "Camila R." para la pyme, "¡Es un match!" y entrevista agendada.
- Observación 5: modo presentación. Se abre con `?presentar` o con **P**: teclas 1 a 4, Mayús + número para el respaldo y R dos veces para restablecer. Cada paso tiene un estado sembrado. Detalle en la sección "Modo presentación" del README de la app.
- Observación 3: cada módulo puede entregar datos a sus plantillas con un diccionario `globales` en su `__init__.py`.
- Observación 4: la prueba solo cuenta los `<option>` del recorrido. Ya se puede usar `<select>` en las pantallas.
- Observaciones 3, 4 y 5 en `main` con el PR #5.
- Acciones de IA para las pantallas: `sipi_chat` (Asistente por rol, con respuestas de ejemplo si no hay clave), `sipi_revisar_cv` (pide consentimiento), `sipi_diagnosticar`, `sipi_preguntas_entrevista` y `sipi_retro_entrevista`.
- Avisos tipo toast compartidos: `aviso("Oferta publicada", "exito")` desde cualquier `eventos.js`.
- Funcionalidad 1 del prompt: botón **Asistente** en ambos roles (panel lateral, una conversación por rol, no se guarda) y **Restablecer demo** con confirmación en el menú lateral.
- Privacidad: el perfil del joven es invisible por defecto (en la semilla solo Camila dio su consentimiento). Mostrarlo exige consentimiento (`sipi_visibilidad`); si un joven oculto dice "Me interesa", el mazo se lo ofrece.
- La tarjeta del candidato tiene "Resumen con IA" para la pyme: anónimo y sin recomendar contratar ni descartar.
- Persistencia: cada pestaña guarda su estado en `.sesiones/<id>.json` y lo recupera al recargar o reiniciar el servidor. La semilla no cambia; el chat y el texto del CV no se guardan.
- Recursos de aprendizaje con enlaces reales, verificados el 2026-12-15: edX (UPV), Canva Design School, Meta Blueprint, Sercotec y Pymes en Línea, Duolingo, MDN y WhatsApp Business. Todos son gratis; los de Sercotec piden ClaveÚnica o una cuenta Sercotec. Fotografía y redacción son las coincidencias más parciales: no hay un curso gratis y verificado exacto. El mazo muestra el enlace en cada recurso.
- IA probada con una clave real: las 6 funciones responden con IA, en 3 a 7 s. Se corrigió que la IA leía "suficiente" como "el perfil alcanza". El chat solo puede sugerir pantallas que existen en el rol.
- La clave va en `entregables/SIPI/.env` (no se sube a Git; `app.py` lo lee). Las pruebas nunca usan la clave real.
- Reunión de Zoom al agendar (decisión del equipo): al confirmar fecha y hora en "¡Es un match!", el diálogo muestra "Reunión de Zoom creada" con título (solo el nombre de la pyme), fecha, 30 min e ID de reunión. Es **simulada** (no llama a Zoom, no crea reuniones ni envía correos), pero la pantalla no lo dice: se explica en el pitch. Queda en `match.reunion`.
- CV adaptado a cada cargo (sección C, piezas de Carlos):
  - `sipi_revisar_cv` guarda en el joven el perfil estructurado (`perfil_cv`), nunca el texto original. En modo demo solo se guarda para Camila, porque el CV de ejemplo es suyo.
  - `sipi_cv_para_oferta` reescribe el CV para una oferta: resumen en primera persona orientado al problema de la pyme, habilidades que pide la oferta primero y trabajos revisados por pymes antes que los demás proyectos. Muestra qué cambió y por qué.
  - Nunca agrega habilidades que el joven no tiene: si la IA lo intenta, se quitan (probado con una respuesta falsa que agregaba "Excel intermedio" y "Photoshop"). Lo que falta va aparte en `brechas`, con su curso.
  - Sin IA: CV de ejemplo de Camila para Dulce Sur, o una plantilla que reordena el perfil. Probado con la IA real para Camila y para Tomás: no inventó nada (5 a 8 s).
- Créditos (sección D): contador en la barra superior de cada rol (joven 10, pyme 20) que se actualiza con cada acción. Descuentan las acciones con IA según la tabla del guion, solo si salen bien; si no alcanza, la acción no se hace y se explica cómo ganar más (joven) o que los paquetes parten en $9.990 (pyme). Completar un curso suma 2 y aprobar un microproyecto suma 5, con aviso. Los pasos del modo presentación traen los créditos ya usados (pyme: 12 desde el paso 2). Sin cobros reales ni datos de pago.
- Probado con Python 3.12.10, como pide el prompt, en un entorno nuevo con `requirements.txt` (gradio 6.30.0, Jinja2 3.1.6, anthropic 2.21.0). Pasan las 76 pruebas, y en el navegador funcionan los créditos, el mazo (71 %), la revisión del CV (58 %), las becas, el borrador de fondos y el asistente, sin errores.
- Revisión del 15 de diciembre en `carlos`. Pasaron 86 pruebas con Python 3.12.10 y 3.13, sin llamadas reales a la IA. En el navegador, Camila subió de 71 % a 100 %, ganó 2 créditos y apareció como Camila R. hasta el match. Probé el mazo de la pyme solo en memoria. Un doble clic en «Agendar entrevista» descontó 1 crédito.

Casos corregidos en la base compartida. Las líneas corresponden a `ccf720c`, antes de los cambios, dentro de `entregables/SIPI/sipi/comun/`.

| Archivo y línea | Cómo reproducir el problema anterior | Cambio |
|---|---|---|
| `ui.html:58–60,91–92`, `base.html:112–113`, `../interfaz.py:26` | Abrir la portada, el selector, Inicio de pyme o el resumen sin match. Se veía el nombre completo de Camila. | Las vistas públicas reciben inicial y usan un ícono. El nombre completo se mantiene para el joven y en la ficha de match mutuo. |
| `estado.py:190`, `acciones.py:166,230,239` | Diego indica interés y oculta su perfil. Pedir el resumen o responder como pyme aún devolvía datos. Además, el texto `"false"` se tomaba como sí. | Se exige interés, perfil visible y oferta activa. Las decisiones y la visibilidad exigen booleanos. |
| `acciones.py:98–100,118–142`, `estado.py:130` | Gastar en una pestaña y abrir otras 200 borraba el primer JSON. Dos escrituras simultáneas compartían el temporal. Un error no traía saldo. | Se conserva el archivo al liberar memoria y se ordenan las acciones por sesión. Los errores devuelven el saldo disponible. |
| `mazo.js:295`, `estado.py:228,316`, `acciones.py:213–217` | Repetir una cita idéntica cobraba dos veces. Inventar una habilidad o variar mayúsculas sumaba créditos. Publicar con `activa: false` cobraba por un borrador. | Una sola reunión por reintento, cursos del catálogo sin duplicar y validación previa al cobro. |
| `mazo.js:196–204,228–238,266` | Cambiar de tarjeta mientras llega la explicación, completar Excel y mirar la oferta siguiente, o cancelar el gesto. Podían quedar datos de otra tarjeta, porcentajes antiguos o decisiones involuntarias. | Se descartan respuestas vencidas, se recalcula el mazo y se cancela el gesto sin decidir. |
| `navegacion.js:110,306–311,341`, `ia.py:603` | Escribir sin enviar y cambiar de rol, restablecer durante una respuesta o consultar la brecha tras el 100 %. El texto cambiaba de rol, podía reaparecer el chat y se seguía sugiriendo Excel. | Se limpia el texto y se separan las respuestas por rol. Las sugerencias usan el menú del panel y la brecha vigente. |
| `ia.py:46–48,91,237,347`, `acciones.py:304,362` | Un CV con «Edad: 22», un chat con «Mi CV: …» o un diagnóstico con campos protegidos llegaban al mensaje para la IA. El esquema admitía campos extra. | Se filtran campos protegidos, se bloquean señales explícitas en texto y se exige el esquema estricto. La detección de texto libre es parcial. Usar solo datos ficticios. |
| `acciones.py:342`, `ia.py:305,313,355–369` | Revisar de nuevo en modo demo tras guardar un perfil real reemplazaba sus datos. Adaptar dos CV con el respaldo compartía el mismo diccionario. | Se conserva el perfil anterior y se copian los respaldos antes de personalizarlos. |

En los archivos revisados no encontré texto de usuario o IA insertado directamente como HTML. `navegacion.js:7` usa las plantillas de Jinja y `../joven/eventos.js:40` interpola un puntaje convertido a número.

- Fondos quedó corregido en `carlos`, a partir de la revisión del PR #19. Una sola acción valida el saldo, genera el borrador con la plantilla y cobra los 3 créditos al terminar. La interfaz bloquea clics repetidos, enfoca el error y limpia el borrador anterior. Los botones de Fondos y de agendar muestran su costo. Pasaron 88 pruebas en Python 3.13. En navegador, un doble clic bajó de 20 a 17. El séptimo intento quedó bloqueado con 2 créditos y sin el mensaje de éxito anterior.
- Revisión en el navegador de `main` (18a0052), con 88 pruebas: portada y selector sin el nombre completo; Camila 71 % → 100 % y +2 créditos; la pyme ve "Camila R." hasta el match; un doble clic en "Agendar entrevista" cobra 1 crédito; botones con su costo; borrador de Fondos −3; asistente por rol; los 4 pasos del modo presentación y "R dos veces" con el saldo correcto. Consola sin errores.
- `docs/DEMO.md`: guion paso a paso de la demo de 1 minuto, atajos del modo presentación, cómo restablecer y qué hacer si falla la IA o un paso.

- Revisión de `main` tras los PR #23 (entrevista simulada) y #24 (Felipe): 108 pruebas y consola sin errores. El paso 1 solo funciona con la IA real; el plan B sin IA quedó en `docs/DEMO.md`.
- Paso 4 (hecho por Carlos como integrador, a pedido del equipo): portafolio en "Mi perfil" con la evidencia "Revisado por Dulce Sur" y el alza del match (Asistente de marketing junior, 74 % → 85 %). `sipi_mis_matches` devuelve `impacto`. 109 pruebas.
- Arreglo: `navegacion.js` envía `sipi-reset` al restablecer o cargar un paso. Sin eso, después de publicar, Mayús + 3 dejaba el mazo de la pyme en "Cargando…".
- Video de respaldo de la demo (61 s, IA real), grabado con Playwright. No está en Git.

Pendiente
- Ensayar la demo de corrido, del paso 1 al 4, en una sola pestaña, con la IA real y con el plan B sin IA.
- Decidir dónde corre la demo ante el jurado (laptop o Hugging Face Spaces).
- "Eliminar mis datos": la acción existe; encaja en el perfil del joven (Abraham).

Avisos para el equipo
- **Débora, PR #19** — La corrección quedó en `carlos`. `fondos/eventos.js` usa `sipi_borrador_fondos` para recibir el texto y el saldo juntos. Esta versión incorpora las etiquetas de costo del PR #19 y corrige el descuento duplicado.
- **Abraham:** hice el paso 4 en tu carpeta: `yprofile.html` (sección Portafolio), el final de `eventos.js` y de `estilos.css`. Trae `main` antes de seguir para no chocar.
- **Felipe:** tu código escuchaba `sipi-reset`, pero nadie lo enviaba; ahora `navegacion.js` lo envía al restablecer o cargar un paso.
- **Abraham** — En `sipi/joven/eventos.js:127–137`, cambia la frase original tras revisar y pulsa «Aplicar mejora». Si ya no coincide, agrega texto de ejemplo a Experiencia. Pedir confirmación o descartar esa mejora. En las líneas 163–172 y 196–201, desmarcar y volver a marcar el consentimiento durante una revisión habilita otro envío y otro cobro. Mantener el bloqueo hasta que termine y descartar la respuesta si cambió el formulario. Revisar también `r.guardado` cuando actúa el respaldo.
- **Felipe** — En `sipi/pyme/pyme.html:15,23` y `sipi/pyme/applications.html:4–7`, entrar con una sesión nueva muestra candidatos y una entrevista de ejemplo sin match. La macro compartida ya oculta el nombre completo. Conectar esas vistas al estado para evitar anunciar una reunión previa al match.
- **Abraham:** en `jobs.html`, `{{ui.mazo('joven')}}` entrega el paso 2 de la demo (curso que sube el % y "Me interesa"). Para "Mis matches" y el portafolio, usa `sipi("sipi_mis_matches", {joven_id: "camila"})`.
- **Felipe:** en `matches.html`, `{{ui.mazo('pyme', oportunidad='ds-catalogo')}}` entrega el paso 3 ("¡Es un match!"). Para publicar desde el diagnóstico, usa `sipi("sipi_publicar", {...})`: valida pago mayor a cero y 1 a 4 semanas. En el paso 1 del modo presentación, `ds-catalogo` está en borrador: publícalo con `id: "ds-catalogo"` para que aparezca en el mazo de Camila.
- **Abraham:** el perfil del joven es invisible por defecto. En "Mi perfil" conviene un interruptor "Mostrar mi perfil a las pymes" con `sipi("sipi_visibilidad", {joven_id, visible, consentimiento: true})`.
- **Abraham:** el paso 4 del modo presentación abre `yprofile` con la evidencia aprobada (`sipi_mis_matches` → `portafolio`). Si el portafolio va en otra pantalla, cambia el `destino` del paso 4 en `sipi/datos/presentacion.json` o avísale a Carlos.
- **Felipe y Abraham:** el botón **Asistente** de la barra superior ya abre un chat por rol que funciona sin clave. En sus pantallas `chat` e `ychat`, un botón con `data-asistente` lo abre; también pueden usar `sipi("sipi_chat", {rol, historial})` directamente. Abraham: CV con `sipi_revisar_cv` y entrevista con `sipi_preguntas_entrevista` / `sipi_retro_entrevista`. Felipe: diagnóstico con `sipi_diagnosticar`.
- **Débora:** en este documento, la tabla "Estado general" y la de los 4 pasos siguen con el estado de antes de los PR #3 a #5 (dicen que no existe el match mutuo). En `PLAN_DE_TRABAJO.md`, la línea 22 dice que las funciones de negocio son trabajo pendiente. ¿Puedes actualizarlas?
- **Débora:** agregué `docs/DEMO.md` (lo pide el prompt junto al README). Está en tu carpeta `docs/`: revísalo y cámbialo si quieres. Su nota de estado dice qué pasos faltan por integrar. Recuerda el README raíz con las 8 secciones del prompt (hoy tiene una).
- **Débora:** ~~"Preparar mi postulación" fallaba~~. Arreglado en el PR #8 y probado en el navegador por Carlos al integrar.
- **Abraham:** tu PR #12 lo integró Carlos. Cambios al integrar: (1) tu rama partía de un `main` muy antiguo y chocaba en `estilos.css` y `jobs.html`: quedaron tus versiones; (2) se sacaron los archivos `__pycache__/*.pyc` (Git ya los ignora); (3) se borró `sipi/joven/acciones.py` porque repetía `sipi_revisar_cv`, que ya existe en `sipi/comun` y además guarda el perfil del CV. En `eventos.js`, `r.revision` pasó a `r.datos`. El servidor ahora acepta CV de hasta 6000 caracteres, como muestra tu contador. Probado en el navegador: mazo, consentimiento, revisión (58 %) y "Aplicar mejora". **Antes de seguir:** `git switch abraham` → `git fetch origin` → `git merge origin/main`.
- **Abraham y Felipe:** créditos (sección D). El cobro ya ocurre en las acciones; solo falta mostrar el costo junto a cada botón con IA ("Generar mi CV para este cargo · 2 créditos"). La tabla viene en `sipi("sipi_creditos")` → `costos`. Si una acción responde `ok: false` por falta de créditos, muestra `r.error`.
- **Abraham:** CV adaptado (sección C). En "Mi currículum": consentimiento → `sipi("sipi_revisar_cv", {joven_id, texto, consentimiento: true})` y mostrar `datos.perfil` (queda guardado). En cada oferta o match, "Generar mi CV para este cargo" → `sipi("sipi_cv_para_oferta", {joven_id, oportunidad_id})`: vista de documento con `nombre`, `resumen`, `habilidades`, `proyectos`; "Copiar"; los `cambios` con su motivo; y las `brechas` con su enlace a "Becas y programas" o al curso (`recursos[0].enlace`). Después, el enlace a "Practicar entrevista" (`sipi_preguntas_entrevista`).
- **Abraham y Felipe:** después de agendar, `match.reunion` trae la reunión simulada (`titulo`, `inicio`, `duracion_min`, `id`, `simulada: true`). Llega en `sipi_mis_matches` (joven) y en la respuesta de `sipi_agendar`, por si "Mis matches" o "Postulaciones" quieren mostrarla.
- **Débora:** la reunión de Zoom ya se muestra al agendar. La pantalla no dice que es simulada (decisión del equipo): hay que mencionarlo en el pitch.
- **Débora:** los enlaces de "Mejorar habilidades" ya están (PR #9): cursos específicos, gratuitos y verificados (edX, Canva, Meta, Sercotec, Duolingo, MDN, WhatsApp Business). La propuesta de la sección B (Talento Digital, Cisco, Santander) ya no hace falta; puedes quitarla de tu sección cuando quieras.

## Abraham (`abraham`)

**Observaciones**
1. **Traer `main` a tu rama**: está 3 commits atrás y sin la maqueta.
2. Tu parte es **más de la mitad de la demo**: el paso 2 (curso completado que sube el % en vivo, "Me interesa") y el paso 4 (portafolio). Priorizar eso sobre CV y entrevista.
3. Hoy los porcentajes salen fijos de `sipi/datos/jovenes.json`. Cuando Carlos tenga `match.py`, el % debe calcularse; mientras tanto, se puede avanzar la interacción con un cálculo local marcado `# TODO: mover a compartido`.
4. **Ojo con `<select>`** en tus pantallas (ver la observación 4 de Carlos): usa botones de opción o chips mientras no cambie la prueba.
5. Para eventos en tus pantallas: crea `sipi/joven/eventos.js`, usa delegación sobre `panel` y revisa `panel.dataset.vista`. `sipi/fondos/eventos.js` sirve de ejemplo, incluido cómo llamar a una función de Python con `server.<funcion>()`.
6. Entrevista adaptada: sigue siendo P1. Preparar las preguntas y respuestas modelo de Camila con Dulce Sur para el modo de respaldo.

## Felipe (`felipe`)

**Observaciones**
1. La base de Gradio quedó integrada (PR #1). Tu rama está 1 commit atrás: traer `main`.
2. **Pasos 1 y 3 de la demo:** "Publicar como microproyecto" tiene que crear la oportunidad de verdad (que aparezca en el mazo de Camila), y el mazo de candidatos tiene que llegar a "¡Es un match!". Ambos dependen del estado de Carlos: coordinar la interfaz de funciones cuanto antes.
3. El **simulador de contratación** (`budget.html`) muestra valores fijos (`fakeInput`). Convertirlo en campos reales con las fórmulas del prompt. Validar la división por cero.
4. Agregar al formulario de publicación los campos opcionales **"Preguntas que te gustaría hacer"** y **"Qué valoras en quien postule"**.
5. Para el pitch: si Dulce Sur contrata a una persona joven, puede optar al **Subsidio Unificado al Empleo**. La pantalla de Fondos ya lo muestra; se puede enlazar con `data-go="fondos"` desde el diagnóstico o el simulador.
6. **Ojo con `<select>`** (ver la observación 4 de Carlos).

---

## Registro de integraciones

| Fecha | PR | Rama | Qué entró |
|---|---|---|---|
| 2026-12-15 | #1 | `felipe` | Maqueta de Gradio por módulos, plan y prompt en Python. |
| 2026-12-15 | #2 | `debora` | Fondos y subsidios, competencia, guion del pitch, SUE. |
| 2026-12-15 | #3 a #7 | `carlos` | Modelos, estado, match, IA con respaldo, mazo de swipe, modo presentación, asistente, toasts y estado en JSON. |
| 2026-12-15 | #8, #10 | `debora` | Becas y programas para jóvenes, fondos revisados, borrador de postulación arreglado, especificación del CV adaptado y pitch. |
| 2026-12-15 | #9, #11, #13 | `carlos` | Enlaces reales de los recursos, IA probada con clave real, reunión de Zoom al agendar y CV adaptado a cada cargo. |
| 2026-12-15 | #12 | `abraham` | Mazo en "Oportunidades" (paso 2 de la demo) y "Mi currículum" editable con revisión por IA. Integrado por Carlos (ver aviso para Abraham). |
