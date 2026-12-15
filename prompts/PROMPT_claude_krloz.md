# PrimerMatch: prompt de desarrollo del prototipo

- **Autor:** (nombre del equipo)
- **Fecha:** 2026-12-15
- **Herramienta / modelo:** Claude Code (Claude Opus 5.5). El prototipo usa la API de Claude con `claude-sonnet-5-5`.
- **Objetivo:** que el asistente de código construya en una jornada el prototipo de la hackathon de Samsung: una plataforma que une a jóvenes que buscan su primer empleo con pymes que generan empleo. Debe incluir revisión de CV con IA, filtros de búsqueda útiles, match explicado, entrevista simulada y beneficios estatales para pymes, con una demo que funcione de punta a punta y un README que responda a la rúbrica del jurado.

## Prompt

```text
## Contexto

Estamos en una hackathon de Samsung de **una sola jornada**. Hay que entregar:
1. **Un prototipo funcionando en vivo** con al menos un componente de IA o de análisis de datos.
2. **Un repositorio** con código y un README que explique el problema, el usuario y cómo ejecutarlo.
3. **Un pitch con demo** ante el jurado al final del día.

Nuestra solución combina las dos líneas de trabajo:
- **Línea 1 · Acceso al primer empleo:** ¿cómo facilitamos la inserción laboral de jóvenes que enfrentan barreras para conseguir su primer empleo?
- **Línea 2 · Pymes que generan empleo:** ¿cómo fortalecemos a las pymes para que generen más y mejores oportunidades laborales para jóvenes?

Nombre de trabajo del producto: **"PrimerMatch"** (se puede cambiar). Es una plataforma con dos lados, joven y pyme, unidos por un motor de *match* con IA.

## Problemas que resolvemos (con lo que encontramos)

**Del lado del joven:**
- Los portales de empleo tienen **malos filtros**: no se puede filtrar bien por experiencia real exigida, tecnologías o requisitos, idioma ni modalidad.
- **La trampa de la experiencia:** piden experiencia para el primer empleo y el joven recién egresado no tiene dónde conseguirla ni dónde aprender lo que le falta.
- **No saben cómo les fue en la entrevista ni qué tal está su CV:** nadie les da retroalimentación.

**Del lado de la pyme:**
- No conoce los **subsidios, becas y programas del Estado** que le pagan parte del sueldo al contratar jóvenes o que le ayudan a crecer.
- No tiene tiempo ni área de RR.HH. para **encontrar y filtrar candidatos**.

## Funcionalidades (por prioridad)

### P0 — Lo mínimo para la demo (hay que construirlo sí o sí)

**Portal del joven**
1. **Perfil y carga de CV**: el joven sube su CV (PDF o texto pegado). La IA lo convierte en un perfil estructurado: habilidades, tecnologías, idiomas con nivel, educación, experiencia en meses y modalidad preferida.
2. **Revisión de CV con IA**: un puntaje de 0 a 100 desglosado por criterio (claridad, logros cuantificados, palabras clave, formato y ortografía), con **3 a 5 mejoras concretas** que muestren el "antes → después" en frases reales del CV.
3. **Buscador de ofertas con filtros buenos**:
   - Experiencia exigida: sin experiencia / menos de 1 año / 1 a 2 años / más de 2 años.
   - Requisitos y tecnologías: selección múltiple (por ejemplo React, Excel, SQL, atención al cliente o licencia B).
   - Idioma requerido y nivel (español, inglés B1/B2/C1, portugués…), pensado para empleos remotos en otros países.
   - Modalidad: presencial, híbrido o remoto.
   - Región/ciudad y "solo ofertas aptas para primer empleo".
4. **Match % por oferta**: cada oferta muestra qué tanto calza con el perfil del joven y explica **por qué** ("cumples 4 de 5 requisitos; te falta inglés B2").
5. **Brechas y ruta de aprendizaje**: por cada requisito que falte, sugerir un recurso gratuito o de bajo costo y una estimación de cuánto toma aprenderlo.
6. **Entrevista simulada con IA**: el joven elige una oferta y la IA actúa como entrevistador de esa pyme y ese cargo. Hace 5 preguntas, una a la vez, mezclando técnicas y conductuales. Al final entrega retroalimentación por respuesta (qué estuvo bien, qué mejorar, una respuesta modelo usando el método STAR) y un puntaje global.

**Portal de la pyme**
7. **Publicar oferta**: un formulario simple. La IA ayuda a redactarla y advierte si pide experiencia de más para un puesto junior ("estás pidiendo 2 años para un cargo de entrada; esto excluye al 80 % de los postulantes jóvenes").
8. **Candidatos rankeados**: la pyme ve a los jóvenes ordenados por match con su oferta, con el resumen de la IA y las brechas de cada uno.
9. **Beneficios para tu pyme**: un cuestionario corto (rubro, región, número de trabajadores, ventas anuales aproximadas, si contrata jóvenes) y un listado de los programas a los que podría postular, con el monto o beneficio, los requisitos y un enlace oficial. Ejemplos a investigar y verificar: Subsidio al Empleo Joven, programas SENCE (capacitación y franquicia tributaria), Sercotec (Capital Semilla, Crece), CORFO y bonos de contratación. **Guardar estos datos en un JSON de semillas con la fuente y la fecha de cada uno.**

### P1 — El diferenciador que conecta ambos lados (si da el tiempo)

10. **"Retos pyme" = experiencia verificable**: la pyme publica microproyectos pagados o de práctica, de 1 a 4 semanas (por ejemplo "arma el catálogo de Instagram" o "limpia esta planilla de inventario"). El joven que lo completa recibe una **insignia o referencia verificable** que aparece en su perfil y suma a su match. Así atacamos directamente la trampa de la experiencia, y la pyme obtiene ayuda barata y prueba talento antes de contratar.
11. **Panel de impacto**: jóvenes registrados, matches generados, entrevistas practicadas, retos completados y pymes que descubrieron un subsidio.

### P2 — Solo mencionar en el pitch como hoja de ruta
- Integración con la Bolsa Nacional de Empleo y otros portales.
- Entrevista simulada por voz.
- Verificación de identidad y de la pyme por RUT.

## Flujo de la demo (tiene que funcionar de punta a punta, sin fallas)

1. **Camila, 22 años**, técnica en administración recién titulada, sin experiencia formal. Sube su CV.
2. La IA le da un puntaje de 58/100 y 4 mejoras concretas. Ella aplica una con un clic.
3. Filtra por "sin experiencia + remoto + inglés B1 + Excel" y ve 6 ofertas con su match %.
4. Abre la oferta de la pyme "Ferretería Los Andes" (87 % de match), ve que le falta "SQL básico" y cuál es el recurso para aprenderlo.
5. Practica la entrevista simulada para esa oferta y recibe retroalimentación.
6. Cambio de rol a **la pyme**: ve su oferta, el ranking de candidatos con Camila arriba, y la sección "Beneficios" le muestra que puede optar a un subsidio por contratar a una persona joven.
7. (P1) La pyme publica un reto y Camila lo toma.

Hay que **precargar datos de semilla realistas**: unas 30 ofertas, unas 15 pymes y unos 10 perfiles de jóvenes, todo ficticio, con un botón "Restablecer demo".

## Requisitos técnicos

- **Stack**: Next.js (App Router) + TypeScript + Tailwind + shadcn/ui. Persistencia: SQLite (con Prisma o Drizzle), o JSON local si es más rápido. Sin autenticación real: un selector de rol "Joven / Pyme" y usuarios de demostración.
- **IA**: API de Claude (Anthropic SDK), modelo `claude-sonnet-5-5` por velocidad y costo, con la clave en `.env.local` como `ANTHROPIC_API_KEY`.
  - Usar **salidas estructuradas (JSON con esquema)** para extraer el perfil del CV, la revisión del CV, el match y la evaluación de la entrevista.
  - La entrevista simulada usa *streaming* para que se vea fluida.
- **Match híbrido** (explicable y rápido): un puntaje determinista con pesos (requisitos cumplidos 50 %, idioma 20 %, modalidad 10 %, experiencia 20 %) más una explicación en lenguaje natural generada por la IA solo para la oferta abierta. El match se calcula sin la IA para que el listado sea instantáneo.
- **Modo a prueba de demo**: si no hay API key o la API falla, usar respuestas de respaldo pregrabadas para el flujo de Camila. **La demo nunca puede caerse.**
- Interfaz en español de Chile, *mobile-first*, limpia y accesible. El jurado probablemente la vea en un proyector y quizás en un celular.

## Protección de datos (el jurado lo evalúa)

- Mínimo de datos: no pedir RUT, dirección ni foto al joven. El CV se procesa y **solo se guarda el perfil estructurado**; el PDF original se descarta.
- Consentimiento explícito antes de enviar el CV a la IA y antes de que una pyme pueda ver el perfil (el perfil es visible para pymes solo si el joven lo activa).
- La pyme ve un perfil anonimizado (nombre de pila e inicial) hasta que el joven acepte el contacto.
- Botón "Eliminar mis datos".
- Mencionar en el README el cumplimiento de la ley chilena de protección de datos personales (Ley 21.719) y que no se usan datos de usuarios para entrenar modelos.

## README (entregable obligatorio)

Debe incluir:
1. **Problema**, con datos y su fuente. Buscar y citar la cifra actual de desempleo juvenil (15 a 24 años) del INE y algún dato sobre cuántas pymes hay o cuánto empleo generan en Chile (por ejemplo del Ministerio de Economía o el SII). **No inventar cifras; dejar un `TODO: verificar` si no se encuentra la fuente.**
2. **Usuario**: el perfil de "Camila" y el de la pyme "Ferretería Los Andes", más la evidencia (entrevistas o experiencia propia del equipo).
3. **Solución** y cómo cada funcionalidad responde a cada problema.
4. **Cómo ejecutarlo**: `npm install`, configurar `.env.local`, `npm run seed` y `npm run dev`.
5. **Viabilidad**: quién la usa (jóvenes de 18 a 29 años y pymes), quién paga (modelo *freemium* para la pyme: publicar gratis y pagar por destacar ofertas o ver más candidatos; alianzas con municipios, OMIL, SENCE y la propia Samsung como RSE) y el primer paso para implementarla (piloto con una OMIL y 10 pymes de una comuna).
6. **Impacto**: estimación con supuestos explícitos (por ejemplo "si llegamos al X % de los jóvenes desocupados de la región…"), y métricas: tiempo hasta el primer empleo, tasa de entrevistas conseguidas y retos completados.
7. **Privacidad**: resumen de la sección anterior.

## Cómo trabajar

1. Primero propón la estructura de carpetas y el modelo de datos (Joven, Pyme, Oferta, Postulación, Reto, Beneficio) y espera mi confirmación.
2. Construye en este orden: datos de semilla → buscador con filtros → match → revisión de CV → entrevista simulada → portal pyme → beneficios → (P1) retos.
3. Después de cada bloque, deja la app ejecutable y dime cómo probarla.
4. Prioriza que el flujo de la demo funcione perfecto antes que agregar funcionalidades.
```

## Resultado

Pendiente: todavía no se ejecuta. Al usarlo, anotar aquí qué devolvió, el enlace al repositorio y si la demo funcionó de punta a punta.

## Notas y mejoras

- **Antes del pitch, verificar los datos externos:** los programas estatales (Subsidio al Empleo Joven, SENCE, Sercotec, CORFO) y la cifra de desempleo juvenil del INE no están verificados. El prompt pide citarlos con su fuente o marcarlos con `TODO: verificar`.
- **Si el tiempo no alcanza, recortar en este orden:** primero P2, luego P1 (retos pyme y panel de impacto). El flujo de demo P0 no se recorta.
- **Gancho del pitch:** los "retos pyme" unen ambas líneas y responden a "no tengo cómo conseguir experiencia".
- **Cómo cubre la rúbrica del jurado:**

| Criterio | Qué lo cubre |
|---|---|
| **Impacto (20 %)** | Dato del INE sobre desempleo juvenil, estimación de alcance y un cambio concreto: *conseguir* empleo (match y entrevistas) y *crear* empleo (pymes con subsidio y retos). |
| **Problema y usuario (20 %)** | Camila y la ferretería como usuarias caracterizadas, evidencia con fuente y la experiencia propia del equipo; cada funcionalidad responde a un dolor identificado. |
| **Prototipo en vivo (15 %)** | El flujo de 7 pasos guionado, datos de semilla, modo de respaldo sin API y botón para restablecer la demo. |
| **Viabilidad (15 %)** | El modelo freemium para la pyme y las alianzas con OMIL, SENCE y municipios, el piloto en una comuna como primer paso, y la sección de privacidad. |

## Versiones

- v1 (2026-12-15): versión inicial.
