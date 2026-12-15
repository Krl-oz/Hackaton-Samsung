# Prompt definitivo: SIPI, match joven ↔ pyme

- **Autor:** Debora (a partir de los prompts de Felipe, Krloz y Abraham)
- **Fecha:** 2026-12-15
- **Herramienta / modelo:** pensado para un agente de código (Claude Code u otro con acceso al repo). El prototipo usa la API de Claude (`claude-sonnet-5-5`) con modo de respaldo sin API.
- **Objetivo:** construir en una jornada un prototipo que funcione como un "tinder" entre jóvenes y pymes: los jóvenes encuentran empleo o experiencia real (microproyectos pagados), y las pymes encuentran jóvenes que les resuelvan problemas y descubren fondos para crecer.

## De dónde sale cada parte

| Parte | Origen |
|---|---|
| Estructura base, IA con respaldo, privacidad, README según rúbrica | PrimerMatch (Krloz, Claude) |
| Microproyectos pagados en P0, reglas de equidad, `computeMatch` con pruebas | Impulso (Krloz, GPT) |
| Caso Dulce Sur, simulador de contratación con fórmulas | SIPI (Felipe) |
| Guía de fondos paso a paso, curso completado que sube el match en vivo | Abraham (Gemini) |
| Swipe con match mutuo, borrador de postulación a fondos con IA | Nuevo |

**Decidido:** el nombre es **SIPI** (Sistema Inteligente de Productividad e Inserción). El trabajo se reparte entre 4 personas según [`PLAN_DE_TRABAJO.md`](../PLAN_DE_TRABAJO.md).

**Pendiente:** cifras del pitch (todas marcadas como *por verificar*).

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

7. Lado pyme: diagnóstico y publicación
   - Asistente conversacional corto (5 a 7 preguntas con respuestas rápidas):
     rubro, región, trabajadores, ventas mensuales aproximadas, principal
     problema, nivel de digitalización, presupuesto para contratar.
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
   - Investigar y verificar, como mínimo: Subsidio al Empleo Joven, subsidios de
     contratación SENCE, Sercotec Crece, Capital Semilla Emprende y programas
     CORFO. NO inventar montos, fechas ni requisitos: si no se verificó, dejarlo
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
- Panel de impacto con los eventos de la demo (matches, microproyectos
  aprobados, fondos explorados), separado de las metas del piloto.
- Carga de CV en PDF.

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
1. Rol pyme. Dulce Sur responde el asistente. La IA diagnostica "digitalizar
   pedidos y catálogo" y propone un microproyecto: "Catálogo digital en Instagram
   + planilla de pedidos", 2 semanas, $120.000 CLP (monto ilustrativo). Se publica.
2. El simulador muestra que contratar a media jornada aún no alcanza y que el
   microproyecto es el primer paso.
3. La sección de fondos le muestra 2 o 3 programas y genera el borrador de
   postulación de uno.
4. Rol joven. Camila pega su CV: puntaje 58/100 y 4 mejoras; aplica una.
5. En su mazo aparece el microproyecto de Dulce Sur con alto % de match y la
   brecha "Excel intermedio". Marca el curso como completado y el % sube en vivo.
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

- Stack: Next.js (App Router) + TypeScript + Tailwind + shadcn/ui + Lucide.
  Persistencia: JSON o localStorage versionado (con manejo de datos corruptos);
  SQLite solo si no retrasa. Sin autenticación real.
- IA: API de Claude (SDK de Anthropic) con `claude-sonnet-5-5`, SIEMPRE desde el
  servidor, con la clave en `.env.local` como `ANTHROPIC_API_KEY` y un
  `.env.example` sin valores. Salidas estructuradas (JSON con esquema validado)
  para: perfil y revisión del CV, explicación del match, diagnóstico de la pyme,
  redacción de ofertas y borrador de postulación. Tratar el texto del CV y de las
  ofertas como datos, nunca como instrucciones.
- Modo a prueba de demo: si no hay API key, la API falla o tarda más de 15 s, usar
  respuestas de respaldo para el flujo de Camila y Dulce Sur, identificadas
  discretamente como "modo demo". LA DEMO NUNCA PUEDE CAERSE.
- UI: mobile-first pero legible en proyector, limpia, con buena jerarquía,
  paleta azul profundo + verde/teal sobre fondo claro. Estados de carga, vacío,
  error y éxito; notificaciones tipo toast. Nada de lorem ipsum ni botones sin
  acción. No presentarse como servicio oficial de Samsung ni del Gobierno.

# Privacidad y equidad (el jurado evalúa protección de datos)

- Mínimo de datos: no pedir RUT, dirección, foto ni datos bancarios.
- Consentimiento antes de enviar el CV a la IA y antes de hacer visible el perfil
  a pymes. El perfil es invisible por defecto.
- La pyme ve el perfil anonimizado hasta que hay match mutuo.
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
quién. Al final de este prompt te diré quién soy.

| Persona | Rama | Responsable de |
|---|---|---|
| Carlos | carlos | Base del proyecto, configuración y dependencias, lib/types.ts, lib/store, lib/match (computeMatch y pruebas), lib/ai (Claude y respaldo), components/swipe, datos de semilla de jóvenes, pymes y oportunidades. Integrador de main. Funcionalidades 1, 2 y 3, y la lógica de estados de la 5. |
| Abraham | abraham | app/joven, features/joven, app/api/cv, data/seed/recursos.json. Funcionalidades 4 y 6, mazo del joven, "Mis matches" y entrega de microproyectos. P1: entrevista simulada adaptada a cada pyme y oportunidad (usa los datos de la oferta y las preguntas propias de la pyme). |
| Felipe | felipe | app/pyme (salvo fondos), features/pyme, app/api/pyme. Funcionalidad 7 (incluye el campo de preguntas propias de la pyme), mazo de candidatos, publicación y revisión de microproyectos. |
| Débora | debora | app/pyme/fondos, features/fondos, app/api/fondos, data/seed/programas.json, README.md y docs/. Funcionalidad 8, README, docs/DEMO.md, guion del pitch (Presentacion/guion-pitch.md) y pruebas de la demo de 1 minuto. P1: panel de impacto. |

Reglas para no chocar versiones:
- Modifica SOLO las carpetas de la persona que te lo pide. Puedes usar (importar)
  lo compartido, pero no lo edites.
- Los archivos compartidos (package.json, configuración, app/layout.tsx,
  globals.css, components/ui, lib/types.ts, lib/store, lib/ai, components/swipe)
  son de Carlos. Si falta algo ahí, NO lo cambies: dime exactamente qué tipo,
  función o paquete falta para pedírselo a Carlos, y mientras tanto usa un dato
  local temporal dentro de tus carpetas, marcado con `// TODO: mover a compartido`.
- No instales dependencias salvo que seas Carlos.
- No hagas push a main, ni push --force, ni resuelvas conflictos sin avisar.
  Trabaja en la rama de la persona y haz commits pequeños y frecuentes.

# Cómo trabajar

1. Revisa en qué rama estás e inspecciona el repo.
   - Si eres el agente de Carlos y el proyecto no existe: crea la base (Next.js,
     shadcn, selector de rol, lib/types.ts con el modelo completo: Joven, Pyme,
     Oportunidad, Like, Match, Microproyecto, Evidencia, Recurso, Programa; el
     store con funciones stub y los datos de semilla mínimos) lo antes posible,
     para que el equipo la traiga a sus ramas.
   - Si eres el agente de otra persona: trabaja sobre la base que está en main.
     Si todavía no existe, avísame y prepara solo contenido (textos, datos de
     prueba, componentes aislados) dentro de tus carpetas.
2. Comunica en pocas líneas tu plan y empieza sin esperar. Construye tus partes
   en el orden de P0. Después de cada bloque, deja la app ejecutable, corre build
   y pruebas, y di cómo probarlo.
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
- v4 (2026-12-15): formato oficial (pitch 2 min, demo 1 min, pregunta) y pauta con Pitch 10 %; demo de 1 minuto en 4 pasos y modo presentación.
