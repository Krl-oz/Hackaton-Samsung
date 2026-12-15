# Progreso y observaciones

Registro del avance por rama y de lo que cada integrante debería revisar. Lo mantiene Débora; **cualquiera puede agregar una entrada al final de su sección** por Pull Request.

Última actualización: **2026-12-15**, después de integrar la maqueta de Gradio (PR #1 de `felipe`).

## Estado general

| Rama | Estado respecto de `main` | Avance |
|---|---|---|
| `main` | — | Maqueta navegable de Gradio con vistas de pyme, joven y fondos. Datos y porcentajes fijos; sin IA ni motor de match todavía. |
| `felipe` | Integrada (PR #1) · 1 commit atrás | Base de Gradio por módulos, plan y prompt actualizados a Python. |
| `debora` | PR #2 abierto | Fondos y subsidios funcional, investigación de competencia, guion del pitch. |
| `carlos` | **Sin commits propios · 3 atrás** | Pendiente: modelos, estado, match e IA. |
| `abraham` | **Sin commits propios · 3 atrás** | Pendiente: lado joven con datos reales. |

> **Todos:** antes de seguir, traigan `main` a su rama: `git switch TU-RAMA` → `git fetch origin` → `git merge origin/main`. Las ramas `carlos` y `abraham` todavía no tienen la maqueta de Gradio.

## Recordatorio: qué tiene que funcionar sí o sí

La pauta da **2 min de pitch, 1 min de demo y 1 pregunta** (detalle en [`Presentacion/guion-pitch.md`](../Presentacion/guion-pitch.md)). La demo muestra solo 4 pasos, y hoy **ninguno funciona con datos reales**: todo es fijo.

| Paso de la demo | Responsable | Estado |
|---|---|---|
| 1. Dulce Sur publica el microproyecto desde el diagnóstico | Felipe | Pantalla fija, el botón no crea nada |
| 2. Camila completa un curso y su % de match **sube en vivo** → "Me interesa" | Abraham + Carlos (match) | Porcentajes fijos en `jovenes.json` |
| 3. Dulce Sur dice "Sí" → **"¡Es un match!"** | Felipe + Carlos (estado) | No existe el match mutuo |
| 4. Portafolio de Camila con el microproyecto aprobado | Abraham | Pendiente |

El jurado exige un componente real de **IA o análisis de datos**. El candidato más directo es el motor de match (`match.py`), así que es el camino crítico.

---

## Débora (`debora`)

**Hecho**
- `sipi/fondos/`: pantalla **Fondos y subsidios** con 6 programas verificados (SUE, Crece, Capital Semilla, Centros de Negocios, Franquicia Tributaria y Chile Emprende), filtro por etapa y necesidad, guía paso a paso, documentos, enlace oficial, estado y fecha de revisión.
- Borrador de postulación desde Python (`server.borrador_postulacion`), por plantilla y sin inventar cifras. Listo para que la IA lo reemplace.
- `tests/test_fondos.py`: 8 pruebas nuevas. En total pasan 13.
- `investigacion/competencia.md`: competencia en Chile y referentes internacionales, juntando el documento del equipo y la búsqueda web.
- `Presentacion/guion-pitch.md`: pitch de 2 min, demo de 1 min y banco de respuestas.
- Prompt corregido: el **Subsidio al Empleo Joven ya no recibe postulaciones**; lo reemplazó el **Subsidio Unificado al Empleo (SUE)** desde el 1 de octubre de 2026 (Ley 21.808).

**Pendiente**
- Probar en el navegador el botón "Preparar mi postulación" dentro de Gradio (se probó en simulación, no en la app real).
- Verificar las cifras del pitch en el INE y el SII.
- Hacer 3 a 5 entrevistas rápidas a jóvenes para la evidencia del pitch.
- Chatbot por ficha ("¿Qué necesito para postular?"): espera la IA de Carlos.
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
- Persistencia: cada pestaña guarda su estado en `.sesiones/<id>.json` y lo recupera al recargar o reiniciar el servidor. La semilla no cambia; el chat y el CV no se guardan.
- Recursos de aprendizaje con enlaces reales, verificados el 2026-12-15: edX (UPV), Canva Design School, Meta Blueprint, Sercotec y Pymes en Línea, Duolingo, MDN y WhatsApp Business. Todos son gratis; los de Sercotec piden ClaveÚnica o una cuenta Sercotec. Fotografía y redacción son las coincidencias más parciales: no hay un curso gratis y verificado exacto. El mazo muestra el enlace en cada recurso.
- IA probada con una clave real: las 6 funciones responden con IA, en 3 a 7 s. Se corrigió que la IA leía "suficiente" como "el perfil alcanza". El chat solo puede sugerir pantallas que existen en el rol.
- La clave va en `entregables/SIPI/.env` (no se sube a Git; `app.py` lo lee). Las pruebas nunca usan la clave real.
- 62 pruebas pasan. Cómo usar todo esto: sección "Estado, match y mazo" del [README de la app](../entregables/SIPI/README.md).

Pendiente
- Probar con Python 3.12, como pide el prompt (el entorno local usa 3.13).
- Al integrar: arreglar entre todos "Preparar mi postulación" (ver el aviso para Débora).
- "Eliminar mis datos": la acción existe; encaja en el perfil del joven (Abraham).

Avisos para el equipo
- **Abraham:** en `jobs.html`, `{{ui.mazo('joven')}}` entrega el paso 2 de la demo (curso que sube el % y "Me interesa"). Para "Mis matches" y el portafolio, usa `sipi("sipi_mis_matches", {joven_id: "camila"})`.
- **Felipe:** en `matches.html`, `{{ui.mazo('pyme', oportunidad='ds-catalogo')}}` entrega el paso 3 ("¡Es un match!"). Para publicar desde el diagnóstico, usa `sipi("sipi_publicar", {...})`: valida pago mayor a cero y 1 a 4 semanas. En el paso 1 del modo presentación, `ds-catalogo` está en borrador: publícalo con `id: "ds-catalogo"` para que aparezca en el mazo de Camila.
- **Abraham:** el perfil del joven es invisible por defecto. En "Mi perfil" conviene un interruptor "Mostrar mi perfil a las pymes" con `sipi("sipi_visibilidad", {joven_id, visible, consentimiento: true})`.
- **Abraham:** el paso 4 del modo presentación abre `yprofile` con la evidencia aprobada (`sipi_mis_matches` → `portafolio`). Si el portafolio va en otra pantalla, cambia el `destino` del paso 4 en `sipi/datos/presentacion.json` o avísale a Carlos.
- **Felipe y Abraham:** el botón **Asistente** de la barra superior ya abre un chat por rol que funciona sin clave. En sus pantallas `chat` e `ychat`, un botón con `data-asistente` lo abre; también pueden usar `sipi("sipi_chat", {rol, historial})` directamente. Abraham: CV con `sipi_revisar_cv` y entrevista con `sipi_preguntas_entrevista` / `sipi_retro_entrevista`. Felipe: diagnóstico con `sipi_diagnosticar`.
- **Débora:** en este documento, la tabla "Estado general" y la de los 4 pasos siguen con el estado de antes de los PR #3 a #5 (dicen que no existe el match mutuo). En `PLAN_DE_TRABAJO.md`, la línea 22 dice que las funciones de negocio son trabajo pendiente. ¿Puedes actualizarlas?
- **Débora:** "Preparar mi postulación" falla en la app real con Internal Server Error. `server.borrador_postulacion(id, negocio)` llega a Python como una sola lista `[id, negocio]`. Solución: pasar un solo objeto, por ejemplo `{id, negocio}`, o usar el ayudante `sipi(...)`.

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
| 2026-12-15 | #2 (abierto) | `debora` | Fondos y subsidios, competencia, guion del pitch, SUE. |
