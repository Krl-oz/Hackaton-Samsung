# Prompt definitivo: SIPI, match joven ↔ pyme

- **Autor:** Debora (a partir de los prompts de Felipe, Krloz y Abraham)
- **Fecha:** 2026-12-15
- **Herramienta / modelo:** pensado para un agente de código (Claude Code u otro con acceso al repo). La base visual usa Python y Gradio. Para la IA se propone la API de Claude (`claude-sonnet-5-5`) con modo de respaldo sin API.
- **Objetivo:** construir en una jornada un prototipo que funcione como un "tinder" entre jóvenes y pymes: los jóvenes encuentran empleo o experiencia real (microproyectos pagados), y las pymes encuentran jóvenes que les resuelvan problemas y descubren fondos para crecer.

## De dónde sale cada parte

| Parte | Origen |
|---|---|
| Estructura base, IA con respaldo, privacidad, README según rúbrica | PrimerMatch (Krloz, Claude) |
| Microproyectos pagados en P0, reglas de equidad, `computeMatch` con pruebas | Impulso (Krloz, GPT) |
| Caso Dulce Sur, chatbot para ambos roles y simulador de contratación con fórmulas | SIPI (Felipe) |
| Guía de fondos paso a paso, curso completado que sube el match en vivo | Abraham (Gemini) |
| Swipe con match mutuo, borrador de postulación a fondos con IA | Nuevo |

**Decidido:** el nombre es **SIPI** (Sistema Inteligente de Productividad e Inserción). La base es [Python con Gradio](../entregables/SIPI/README.md). El trabajo se reparte entre 4 personas según [`PLAN_DE_TRABAJO.md`](../PLAN_DE_TRABAJO.md).

**Pendiente:** cifras del pitch (todas marcadas como *por verificar*).

## El chatbot en la demo

El botón **Asistente** abre una conversación privada con la IA. Dulce Sur lo usa para convertir un problema del negocio en un microproyecto pagado. Camila lo usa para entender qué puede aportar y qué le falta aprender.

| Quién pregunta | Qué le dice al chatbot | Ejemplo de respuesta | Siguiente paso |
|---|---|---|---|
| Dulce Sur | «Se nos pierden los pedidos de WhatsApp. ¿A quién podríamos contratar?» | «Alguien que maneje Instagram y Excel podría armarles un catálogo y una planilla de pedidos. ¿Revisamos un microproyecto pagado de dos semanas?» | La pyme revisa el borrador, ajusta el pago y decide si publica. |
| Camila | «¿Por qué me aparece este proyecto si solo sé Excel básico?» | «Tu experiencia con Instagram sirve para el catálogo. Para la planilla piden Excel intermedio. ¿Quieres ver un curso para practicar?» | Camila revisa el curso y decide si postula al proyecto. |

Las conversaciones quedan separadas. Camila y Dulce Sur solo se conectan cuando ambas dicen que sí.

## Prompt

```text
# Contexto

Estamos en una hackathon de Samsung de UNA sola jornada. Hay que entregar:
1. Un prototipo funcionando en vivo con al menos un componente de IA o de análisis de datos.
2. Un repositorio con código y un README que explique el problema, el usuario y cómo ejecutarlo.
3. Un pitch con demo ante el jurado al final del día.

Combinamos las dos líneas del desafío:
- Línea 1 · Acceso al primer empleo: facilitar la inserción laboral de jóvenes sin experiencia.
- Línea 2 · Pymes que generan empleo: fortalecer a las pymes para que generen más y mejores oportunidades para jóvenes.

Producto: "SIPI" (Sistema Inteligente de Productividad e Inserción).
Eslogan: "Impulsamos pymes, conectamos talentos."
Concepto: un "tinder" entre jóvenes y pymes. El joven desliza oportunidades
(empleos, prácticas y microproyectos pagados); la pyme desliza candidatos. Solo
cuando AMBOS dicen "sí" hay match y se desbloquea el contacto. Alrededor del
match, la IA ayuda a cada lado a llegar mejor preparado: al joven con su CV, sus
brechas y entrevistas; a la pyme con un diagnóstico de qué talento necesita y
con fondos públicos a los que puede postular para crecer.

Contexto: Chile. Todo en español de Chile, montos en CLP, ejemplos locales.

# Problemas que resolvemos

Joven:
- Piden experiencia para el primer empleo y no hay dónde conseguirla.
- Los portales tienen malos filtros (experiencia real exigida, habilidades, idioma, modalidad).
- Nadie le da retroalimentación sobre su CV ni sus entrevistas.

Pyme:
- No sabe qué perfil necesita para crecer ni si le alcanza para contratar.
- No tiene área de RR.HH. para buscar y filtrar candidatos.
- No conoce o no sabe postular a fondos y subsidios del Estado.

# Funcionalidades

## P0 — Obligatorio para la demo (en este orden de construcción)

1. Datos de semilla y selector de rol
   - Selector "Joven / Pyme" siempre visible, sin autenticación real.
   - Estado compartido y persistente entre roles: lo que hace un lado se ve en el otro.
   - Botón "Restablecer demo" (con confirmación).
   - Botón "Asistente" en ambos roles. El chatbot guía los pasos de P0 desde
     la pantalla actual. Permite escribir o elegir respuestas rápidas. Usa
     español de Chile. El asistente hace una pregunta a la vez y al final
     sugiere una acción que el usuario puede revisar y confirmar. Mantener
     disponible el recorrido por formularios y botones.

2. Motor de compatibilidad (análisis de datos, núcleo del producto)
   - Función pura y testeable `computeMatch(perfil, oportunidad)`.
   - Pesos configurables: habilidades obligatorias 40, habilidades deseables 10,
     experiencia o evidencia equivalente 20, idioma 10, modalidad y ubicación 10,
     disponibilidad horaria 10.
   - Cada dimensión va de 0 a 1. Si una oportunidad no tiene requisitos en una
     dimensión, se excluye y se renormaliza. Si no hay nada evaluable, devolver
     "información insuficiente", nunca 100 %.
   - Devuelve: puntaje, aporte por dimensión, requisitos cumplidos, faltantes y
     desconocidos. La UI lo muestra como "cumples 4 de 5 requisitos; te falta X".
   - NO usa nombre, foto, género, edad, comuna, nacionalidad ni discapacidad.
   - El porcentaje es compatibilidad con criterios, no probabilidad de contratación.
   - Se calcula sin IA para que sea instantáneo. La IA solo redacta la explicación
     en lenguaje natural de la oportunidad abierta.
   - Pruebas mínimas: perfil idéntico = máximo; habilidad obligatoria faltante baja
     el puntaje y aparece como brecha; sin requisito de idioma no penaliza; agregar
     una habilidad pertinente sube el puntaje; cambiar un atributo protegido no
     cambia nada; sin datos no muestra 100 %.

3. Swipe con match mutuo (el gancho del pitch)
   - Joven: mazo de tarjetas de oportunidades ordenadas por compatibilidad. Cada
     tarjeta muestra tipo (empleo / práctica / microproyecto pagado), pyme, % de
     match, 3 razones y la brecha principal. "Me interesa" equivale a postular;
     "Paso" la descarta.
   - Pyme: por cada publicación, mazo de candidatos que dieron "Me interesa",
     ANONIMIZADOS (nombre de pila e inicial, sin foto), con % de match, resumen de
     la IA, brechas y evidencias del portafolio.
   - Cuando ambos dicen sí: pantalla "¡Es un match!", se desbloquea el nombre
     completo y un botón "Agendar entrevista" (modal con fecha y hora, dentro de la
     simulación; no enviar correos reales). El joven ve el cambio en "Mis matches".
   - Además del swipe (gestos y animación suave), ofrecer botones y atajos de
     teclado para accesibilidad, y una vista de lista ordenada para la pyme.

4. Perfil del joven y revisión de CV con IA
   - El joven pega su CV o llena un formulario corto (educación, habilidades,
     idiomas con nivel, proyectos, disponibilidad, modalidad preferida).
   - Consentimiento explícito antes de enviar el CV a la IA.
   - La IA lo convierte en un perfil estructurado (JSON con esquema) y entrega un
     puntaje de 0 a 100 con rúbrica visible (claridad, logros, palabras clave,
     formato) y 3 a 5 mejoras "antes → después" sobre frases reales del CV, que se
     aplican con un clic y son editables.
   - Nunca inventar experiencia, logros ni certificaciones. Ayudar a reconocer
     experiencia en proyectos académicos, voluntariados, emprendimientos familiares
     o redes sociales gestionadas.
   - Si el joven no sabe qué poner en el CV, el chatbot pregunta "¿Qué hiciste
     en un proyecto, voluntariado o negocio familiar?". A partir de su respuesta
     propone una frase editable. Solo incorporarla si el joven la confirma.
   - Solo se guarda el perfil estructurado; el texto original del CV se descarta.

5. Microproyectos pagados (experiencia real para el joven, ayuda concreta para la pyme)
   - La pyme convierte un problema en un microproyecto de 1 a 4 semanas: problema,
     entregable, criterios de aceptación, habilidades, plazo y pago en CLP mayor a
     cero (no se permite trabajo productivo gratis).
   - Aparece en el mazo del joven y pasa por el mismo swipe y match.
   - Estados: publicado → match → en curso → entregado → (ajustes) → aprobado.
     El joven entrega un enlace o texto como evidencia; la pyme aprueba o pide
     ajustes con comentario.
   - Al aprobar, se crea una evidencia en el portafolio del joven ("revisado por
     [pyme]", no es certificación oficial) que suma en `computeMatch` para otras
     oportunidades donde esa habilidad sea pertinente.
   - No procesar pagos reales; mostrar el pago como "acordado", no como realizado.

6. Brechas y ruta de aprendizaje
   - Por cada requisito faltante de una oportunidad: un recurso gratuito o de bajo
     costo (desde el JSON de semillas, con institución y enlace), un tiempo
     estimado y una tarea práctica.
   - Botón "Marcar como completado": agrega la habilidad como "declarada" al
     perfil y el % de match se recalcula EN VIVO con animación. La UI distingue
     habilidad declarada, con evidencia y revisada por una pyme.
   - En la tarjeta, "¿Por qué tengo este porcentaje?" abre el chatbot. Explicar
     el resultado de `computeMatch` con un requisito cumplido y la brecha principal,
     si existen. Distinguir lo que falta de lo que se desconoce. Si hay una
     brecha, ofrecer "Ver recurso". El chatbot nunca modifica el puntaje.

7. Lado pyme: diagnóstico y publicación
   - El chatbot inicia el diagnóstico con "¿Qué problema te gustaría resolver
     en tu negocio?". Ofrecer opciones como "Ordenar pedidos", "Vender más"
     y "No sé a quién contratar", además de aceptar texto libre.
   - Hacer de 5 a 7 preguntas breves sin repetir datos. Antes del diagnóstico,
     permitir que la pyme revise y corrija el resumen de sus respuestas sobre
     rubro, región, trabajadores, ventas mensuales aproximadas, principal
     problema, nivel de digitalización y presupuesto para contratar.
   - La IA devuelve un diagnóstico breve con 1 a 3 acciones de crecimiento y, para
     cada una, el perfil joven que podría ejecutarla, con botones
     "Publicar como microproyecto" o "Publicar como empleo". La oferta se redacta
     con IA y es editable. Advertir si pide más experiencia de la necesaria para
     un cargo de entrada (sin inventar porcentajes).
   - Campo opcional al publicar: "Preguntas que te gustaría hacer" (hasta 3) y
     "Qué valoras en quien postule". Se guardan en la oportunidad y alimentan la
     entrevista simulada adaptada (ver P1).
   - Simulador de contratación con supuestos editables:
       costo mensual = sueldo bruto + costos del empleador (configurable)
       ventas adicionales necesarias = costo mensual / margen de contribución
       crecimiento requerido = ventas adicionales / ventas actuales × 100
     Validar divisiones por cero. Si no alcanza el presupuesto, sugerir partir con
     un microproyecto. No garantizar rentabilidad.

8. Fondos y subsidios para la pyme (ingresos adicionales)
   - Cuestionario rápido (etapa del negocio, necesidad: capital, digitalización o
     contratación, región, tamaño) que filtra un catálogo de programas desde un
     JSON de semillas. Cada ficha: nombre, institución, tipo (fondo, subsidio,
     capacitación, asesoría), para quién es, enlace oficial, fecha de revisión de
     la ficha y estado ("verificado abierto", "cerrado" o "consulta condiciones
     vigentes").
   - En cada ficha, el chatbot responde a la pregunta "¿Qué necesito para
     postular?" usando solo la guía y el checklist del catálogo. Si falta
     información, mostrar "consulta condiciones vigentes" y el enlace oficial.
   - Investigar y verificar, como mínimo: Subsidio Unificado al Empleo (SUE, de
     SENCE; reemplazó al Subsidio al Empleo Joven desde el 1 de octubre de 2026,
     Ley 21.808), Franquicia Tributaria SENCE, Sercotec Crece, Capital Semilla
     Emprende, Centros de Negocios Sercotec y el buscador Chile Emprende. Catálogo
     ya armado en sipi/fondos/programas.jinja. NO inventar montos, fechas ni requisitos: si no se verificó, dejarlo
     como "consulta condiciones vigentes".
   - Por programa: guía paso a paso y checklist de documentos.
   - Botón "Preparar mi postulación": la IA redacta un borrador editable de la
     descripción del proyecto usando los datos del diagnóstico de la pyme. Aclarar
     que es un borrador de apoyo y que la postulación se hace en el sitio oficial.

## P1 — Si sobra tiempo (sin romper P0)

- Entrevista simulada ADAPTADA A CADA PYME Y CADA OPORTUNIDAD (la primera de P1):
  - Se inicia desde la tarjeta o el detalle de una oportunidad con el botón
    "Practicar entrevista para este puesto". No hay entrevistas genéricas: cada
    entrevista se arma con los datos de ESA pyme y ESE puesto.
  - La IA recibe como contexto: nombre, rubro y región de la pyme; su problema
    o diagnóstico; el cargo o microproyecto (tareas, entregable, criterios de
    aceptación, habilidades obligatorias y deseables, modalidad); las preguntas
    propias que la pyme haya agregado al publicar; y el perfil del joven con sus
    brechas para esa oportunidad.
  - La IA actúa como la persona que entrevista en esa pyme (por ejemplo, la dueña
    de Dulce Sur) y hace 4 o 5 preguntas, una a la vez, con streaming:
    motivación por ESA pyme y ESE rubro; una conductual STAR ligada a las tareas
    reales del puesto; una técnica o situacional sobre el problema concreto de la
    pyme (en Dulce Sur: "Un sábado llegan 30 pedidos por WhatsApp, ¿cómo los
    ordenas?"); una sobre la brecha principal del joven, planteada como
    oportunidad ("¿Cómo aprenderías X?"); y, si existen, las preguntas propias de
    la pyme.
  - Al final: retroalimentación por respuesta (qué estuvo bien, qué mejorar y
    una respuesta modelo STAR que use solo hechos del perfil, sin inventar
    experiencia), un puntaje global con rúbrica visible y 2 o 3 cosas para
    investigar o preparar sobre esa pyme antes de la entrevista real.
  - Si el joven tiene un match con esa pyme y una entrevista agendada, mostrarle
    "Prepárate para tu entrevista con [pyme]" en "Mis matches".
  - Modo de respaldo: preguntas y retroalimentación pregrabadas para Camila con
    Dulce Sur; para otras oportunidades, preguntas armadas con plantillas a
    partir de los datos de la oferta (sin IA), nunca una lista fija genérica.
  - Es privada: nunca se comparte con la pyme, no afecta el match y no se usa
    para seleccionar. No evaluar voz, rostro ni personalidad.
- CV ADAPTADO A CADA CARGO O PROYECTO (segunda de P1):
  - El joven sube su CV UNA VEZ en "Mi currículum" (texto pegado; PDF solo si
    sobra tiempo), con consentimiento explícito antes de enviarlo a la IA.
  - La IA lo convierte en un perfil estructurado (formación, habilidades,
    proyectos, idiomas, disponibilidad) con `revisar_cv`. Se guarda ese perfil
    en el estado del joven, NO el texto original (minimización de datos).
  - Desde cualquier oportunidad o match, el botón "Generar mi CV para este
    cargo" llama a la IA con el perfil del joven + la oferta (título, tareas,
    entregable, habilidades obligatorias y deseables, y el problema de la pyme
    que dio origen al proyecto).
  - La IA reescribe el CV para ESE cargo: un resumen de 2 o 3 líneas orientado al
    problema de la pyme, las habilidades ordenadas según lo que pide la oferta,
    los proyectos y evidencias más relevantes primero (incluidos microproyectos
    aprobados en SIPI) y las palabras clave de la oferta cuando el joven
    realmente las tiene.
  - Reglas: NUNCA inventar experiencia, cargos, fechas, títulos ni habilidades.
    Si a la oferta le falta algo que el joven no tiene, no se agrega al CV: se
    muestra aparte como brecha, con el curso o la beca sugeridos ("Becas y
    programas"). Sin edad, género, comuna, nacionalidad ni foto en el CV.
  - Resultado editable: vista de documento, botón "Copiar" y, si sobra tiempo,
    descarga. Muestra qué cambió respecto del perfil base y por qué.
  - Modo de respaldo: CV pregrabado de Camila para la oferta de Dulce Sur; para
    otras ofertas, plantilla que reordena el perfil según las habilidades
    obligatorias, sin IA.
  - Conecta con la entrevista simulada: "Ya tienes tu CV para este cargo:
    practica la entrevista".
- Panel de impacto con los eventos de la demo (matches, microproyectos
  aprobados, fondos explorados), separado de las metas del piloto.
- Carga de CV en PDF (ver "CV adaptado a cada cargo").

## P2 — Solo en el pitch como hoja de ruta

Integración con la Bolsa Nacional de Empleo y OMIL, verificación de pymes por
RUT, pagos reales de microproyectos, entrevista por voz, app móvil.

# Formato de la presentación (condiciona todo el prototipo)

Pitch de 2 minutos, demo en vivo de MÁXIMO 1 MINUTO y una pregunta del jurado.
Pauta: Impacto 20 %, Problema y usuario 20 %, Prototipo en vivo 15 %,
Viabilidad 15 %, Pitch 10 %. Para "Prototipo en vivo" el jurado pide que
funcione sin fallas y muestre el flujo principal de punta a punta, coherente con
el pitch.

Demo de 1 minuto (todo con clics, sin escribir en vivo):
1. Pyme Dulce Sur con el diagnóstico ya hecho → "Publicar como microproyecto".
2. Joven Camila → ve el microproyecto con su % y la brecha "Excel intermedio" →
   "Marcar curso como completado" (el % sube en vivo) → "Me interesa".
3. Pyme → "Camila R." arriba en su mazo → "Sí" → "¡Es un match!".
4. Joven → portafolio con el microproyecto ya aprobado (estado sembrado) y su
   match con una vacante junior más alto.

Requisitos que se derivan:
- Cada uno de esos 4 pasos debe responder en menos de 1 segundo: nada de
  esperar a la IA durante la demo (las respuestas de IA de este recorrido se
  precalculan o se sirven desde el respaldo).
- Un "modo presentación" discreto (por ejemplo, un atajo de teclado) con botones
  para saltar directo a cada uno de los 4 pasos y para restablecer, por si algo
  falla en vivo.
- El cambio de rol debe ser de un clic y dejar al usuario en la pantalla
  correcta del paso siguiente.
- Lo que no entra en el minuto (CV, entrevista, fondos, simulador) igual debe
  funcionar, por si el jurado pregunta, pero va después en prioridad que estos
  4 pasos.

# Caso completo (para probar todo el producto; la demo de 1 minuto es un recorte)

Pyme ficticia "Dulce Sur": pastelería artesanal en Santiago, 3 trabajadores,
ventas de $3.000.000 CLP al mes, margen de 50 %, presupuesto de $400.000 CLP al
mes. Problemas: pedidos desordenados por WhatsApp, poca presencia en redes, no
sabe a quién contratar.

Joven ficticia "Camila", 22 años, técnica en administración recién titulada, sin
experiencia formal. Sabe Canva y Excel básico; manejó el Instagram del
emprendimiento de su familia.

Guion:
1. Rol pyme. Dulce Sur abre el chatbot y elige "Ordenar pedidos". La pyme
   confirma el resumen. La IA diagnostica "digitalizar pedidos y catálogo" y
   propone el microproyecto "Catálogo digital en Instagram + planilla de pedidos"
   de 2 semanas por $120.000 CLP (monto ilustrativo). Dulce Sur revisa el borrador
   y lo publica.
2. El simulador muestra que contratar a media jornada aún no alcanza y que el
   microproyecto es el primer paso.
3. La sección de fondos le muestra 2 o 3 programas y genera el borrador de
   postulación de uno.
4. Rol joven. Camila pega su CV y autoriza la revisión. Obtiene 58/100 y 4
   mejoras. El chatbot le propone "Gestioné la cuenta de Instagram del
   emprendimiento familiar". Camila revisa la frase y aplica esa mejora.
5. En su mazo aparece el microproyecto de Dulce Sur con alto % de match y la
   brecha "Excel intermedio". Camila pide al chatbot que le explique el % y
   elige "Ver recurso". Marca el curso como completado y el % sube en vivo.
   Da "Me interesa".
   (Si P1 está listo) Pulsa "Practicar entrevista para este puesto": la IA,
   como dueña de Dulce Sur, le pregunta cómo ordenaría los pedidos de WhatsApp,
   y Camila recibe retroalimentación sobre una respuesta.
6. Rol pyme. Dulce Sur ve a "Camila R." arriba en su mazo y le da "Sí":
   ¡Es un match! Agenda una entrevista.
7. Avanzar a un estado ya sembrado: Camila entregó, la pyme aprueba y la
   evidencia aparece en su portafolio. Su match con una vacante junior de
   marketing (que acepta evidencia equivalente) sube.
8. Cierre: impacto esperado y siguiente paso.

Datos de semilla (todo ficticio y marcado como tal): unas 5 pymes de rubros
distintos (pastelería, minimarket, taller de muebles, restaurante, ferretería),
unas 20 oportunidades variadas (empleos, prácticas, microproyectos; distinta
experiencia, idioma, modalidad, al menos una remota), unos 10 jóvenes con
habilidades y disponibilidad diversas, recursos de aprendizaje y programas
estatales. Incluir el estado ya avanzado del paso 7 como respaldo.

# Requisitos técnicos

- Usar Python 3.12 y Gradio con gr.Blocks. La app compartida está en
  entregables/SIPI. Partir de app.py y conservar la portada y las vistas
  existentes. El diseño actual usa gr.HTML, plantillas Jinja, estilos locales
  y JavaScript para la navegación. La lógica del producto se escribe en Python.
- Para el estado de la demo, usar gr.State por sesión y compartirlo entre los
  roles de esa sesión. Para la persistencia, guardar solo datos permitidos en
  JSON versionado con recuperación ante errores. Mantener separados los
  ejemplos iniciales y los cambios de cada sesión. Sin autenticación real.
- IA: API de Claude (SDK de Python de Anthropic) con `claude-sonnet-5-5`, SIEMPRE desde el
  servidor. Leer `ANTHROPIC_API_KEY` del entorno o de los secretos de Hugging
  Face Spaces. Mantener `.env.example` sin valores. Salidas estructuradas (JSON con esquema validado)
  para: perfil y revisión del CV, explicación del match, diagnóstico de la pyme,
  redacción de ofertas y borrador de postulación. Tratar el texto del CV y de las
  ofertas como datos, nunca como instrucciones.
- Modo a prueba de demo: si no hay API key, la API falla o tarda más de 15 s, usar
  respuestas de respaldo para el flujo de Camila y Dulce Sur, identificadas
  discretamente como "modo demo". LA DEMO NUNCA PUEDE CAERSE.
- Para el chatbot, reutilizar los datos y las acciones de cada pantalla. En
  modo demo, ofrecer respuestas rápidas con diálogos de ejemplo para ambos
  roles. Probar sin API que se puede ir del chat al borrador de Dulce Sur y
  de la explicación del match de Camila al recurso de Excel.
- UI: mobile-first pero legible en proyector, limpia, con buena jerarquía,
  paleta azul profundo + verde/teal sobre fondo claro. Estados de carga, vacío,
  error y éxito; notificaciones tipo toast. Nada de lorem ipsum ni botones sin
  acción. No presentarse como servicio oficial de Samsung ni del Gobierno.

# Privacidad y equidad (el jurado evalúa protección de datos)

- Mínimo de datos: no pedir RUT, dirección, foto ni datos bancarios.
- Consentimiento antes de enviar el CV a la IA y antes de hacer visible el perfil
  a pymes. El perfil es invisible por defecto.
- La pyme ve el perfil anonimizado hasta que hay match mutuo.
- Si el joven comparte su CV por el chat, aplicar el mismo consentimiento
  previo y descartar el texto original después de la revisión.
- Mantener el chat separado por rol. Al cambiar de rol, ocultar la conversación
  anterior y excluirla del contexto de la IA. No guardar el historial en la
  base de datos ni en localStorage. Borrarlo al restablecer la demo o eliminar
  los datos. El chatbot nunca publica, postula ni da un "sí" por el usuario.
- Botón "Eliminar mis datos".
- La decisión de contratar siempre es humana; la IA no descarta personas.
- En el README: mencionar la ley chilena de protección de datos personales
  (verificar número y vigencia antes de citarla) y que los datos no se usan para
  entrenar modelos. No afirmar cumplimiento certificado.

# README (entregable obligatorio)

1. Problema con datos y fuente. Buscar la tasa de desempleo juvenil vigente del
   INE y un dato oficial sobre pymes o microemprendimiento en Chile, con período y
   fuente. Si no se verifican, dejar `TODO: verificar`. NO inventar cifras.
2. Usuarios: Camila y Dulce Sur, y la evidencia del equipo (entrevistas o
   experiencia propia; no inventar entrevistas).
3. Solución: qué problema resuelve cada funcionalidad.
4. Cómo ejecutarlo: comandos exactos y verificados.
5. Cómo funciona el match (pesos, exclusiones, pruebas).
6. Viabilidad: gratis para jóvenes; pymes con publicación básica gratis y
   funciones pagadas; alianzas posibles con OMIL, municipios, institutos y
   programas de RSE (como hipótesis, sin afirmar acuerdos). Primer paso: piloto de
   3 meses en una comuna con una institución educativa y unas 10 pymes.
7. Impacto: métricas (matches, microproyectos aprobados, entrevistas,
   contrataciones, tiempo hasta el primer empleo) y supuestos explícitos.
8. Privacidad y limitaciones del prototipo.

Además, `docs/DEMO.md` con el guion paso a paso, cómo restablecer y qué hacer si
falla la API.

# Trabajo en equipo (4 personas, 4 agentes en paralelo)

Somos 4 personas y cada una trabaja con su propio agente, en su propia rama de
Git. Lee `PLAN_DE_TRABAJO.md` en la raíz del repo: ahí está qué carpetas son de
quién. Al final de este prompt te diré quién soy. Las rutas de la aplicación
son relativas a entregables/SIPI. Los documentos generales siguen en la raíz.

| Persona | Rama | Responsable de |
|---|---|---|
| Carlos | carlos | app.py, requirements.txt, sipi/interfaz.py, sipi/comun/, sipi/datos/, sipi/recursos/ y pruebas comunes. Integra main. Funcionalidades 1, 2 y 3, lógica de estados de la 5, IA y respaldo. |
| Abraham | abraham | sipi/joven/. Funcionalidades 4 y 6, recursos, mazo del joven, "Mis matches" y entrega de microproyectos. P1 incluye la entrevista adaptada a la oferta y las preguntas de la pyme. |
| Felipe | felipe | sipi/pyme/. Funcionalidad 7, asistente de la pyme, preguntas propias de la oferta, mazo de candidatos, publicación y revisión de microproyectos. |
| Débora | debora | sipi/fondos/, README.md y docs/. Funcionalidad 8, programas, fuentes, docs/DEMO.md, guion del pitch (Presentacion/guion-pitch.md) y pruebas de la demo de 1 minuto. P1 incluye el panel de impacto. |

Reglas para no chocar versiones:
- Modifica SOLO las carpetas de la persona que te lo pide. Puedes usar (importar)
  lo compartido, pero no lo edites.
- Cada módulo registra sus vistas en su propio __init__.py y mantiene allí
  sus funciones de Gradio en la lista acciones. Usa una clave única por vista.
- Si falta un tipo, función o dependencia común, coordina con Carlos. Puedes
  usar un ejemplo temporal en tu carpeta con `# TODO: mover a compartido`.
- Cada integrante instala requirements.txt en su entorno virtual. Carlos
  coordina los cambios de dependencias compartidas.
- No hagas push a main, ni push --force, ni resuelvas conflictos sin avisar.
  Trabaja en la rama de la persona y haz commits pequeños y frecuentes.

# Cómo trabajar

1. Revisa en qué rama estás e inspecciona el repo.
   - La maqueta visual está en entregables/SIPI. Abre su README.md y revisa
     el módulo que te corresponde. Si tu rama aún no tiene la base, trae
     la versión integrada de main antes de crear archivos compartidos.
   - Carlos define el contrato en sipi/comun/modelos.py para Joven, Pyme,
     Oportunidad, Like, Match, Microproyecto, Evidencia, Recurso y Programa.
     El resto del equipo usa los campos compartidos al conectar su módulo.
2. Comunica tu plan en pocas líneas y construye tus partes en el orden de P0.
   Desde entregables/SIPI y con el entorno virtual activo, instala una vez con
   `python -m pip install -r requirements.txt`. Después de cada bloque ejecuta
   `python -m unittest discover -s tests -v` y `python app.py`. Explica cómo
   revisar a mano las pantallas que cambiaste.
3. Primero que el guion de la demo funcione perfecto; después P1.
4. No presentes como hecho nada que no hayas probado. No hagas push ni
   despliegues sin autorización del equipo.
5. Al final: resumen de lo implementado, lo verificado, lo pendiente y qué
   probar a mano antes del pitch.
```

## Resultado

Pendiente de ejecución. Anotar aquí qué devolvió el agente, el enlace al código y si la demo funcionó de punta a punta.

## Notas y mejoras

- **Al ejecutarlo:** pegar el prompt en el agente, dentro de tu rama, y agregar al final: *"Soy [TU NOMBRE]. Trabaja solo en mis carpetas según `PLAN_DE_TRABAJO.md`."*
- **Cifras sin verificar:** el prompt no incluye cifras a propósito. Las de Impulso (23,5 % de desempleo juvenil según el CEP y 1.998.178 microemprendedores) sirven como punto de partida, pero hay que comprobarlas en la fuente antes del pitch.
- **Si falta tiempo, recortar en este orden:** P1 completo, simulador de contratación, borrador de postulación. Nunca recortar el swipe, el match mutuo ni el microproyecto.
- **Pendiente:** que Abraham vuelva a subir su prompt completo (el archivo quedó cortado).

## Versiones

- v1 (2026-12-15): versión inicial, que combina los cuatro prompts del equipo.
- v2 (2026-12-15): nombre SIPI y división del trabajo entre Carlos, Abraham, Felipe y Débora, con una rama por persona.
- v3 (2026-12-15): entrevista simulada adaptada a cada pyme y oportunidad; la pyme puede agregar sus propias preguntas al publicar.
- v4 (2026-12-15) — Se integra el chatbot en los pasos existentes de P0 y se añaden ejemplos para Camila y Dulce Sur, privacidad por rol y respaldo sin API.
- v5 (2026-12-15) — Python y Gradio para todo el equipo. Se actualizan carpetas, responsables, ejecución y pruebas.
- v6 (2026-12-15) — Formato oficial (pitch 2 min, demo 1 min, pregunta) y pauta con Pitch 10 %; demo de 1 minuto en 4 pasos y modo presentación.
- v7 (2026-12-15) — El Subsidio al Empleo Joven se reemplaza por el Subsidio Unificado al Empleo (SUE) en la lista de programas.
- v8 (2026-12-15) — CV adaptado a cada cargo o proyecto: el joven sube su CV una vez y la IA lo reescribe para cada oferta, sin inventar experiencia.
