# Plan de trabajo: SIPI

**SIPI** = Sistema Inteligente de Productividad e Inserción.
*Impulsamos pymes, conectamos talentos.*

Prompt base: [`prompts/prompt-definitivo-Debora.md`](prompts/prompt-definitivo-Debora.md).

## Regla de oro para no chocar

> **Cada persona trabaja solo en su rama y solo en sus carpetas.**
> Si necesitas cambiar algo que es de otra persona, se lo pides a esa persona (o lo hablan) en vez de tocarlo tú.

| Persona | Rama | Responsable de |
|---|---|---|
| **Carlos** | `carlos` | Base del proyecto, datos compartidos, motor de match, IA y swipe. **Integrador:** es quien une todo en `main`. |
| **Abraham** | `abraham` | Lado del joven: perfil, CV, brechas y cursos, mazo del joven, entrega de microproyectos. |
| **Felipe** | `felipe` | Lado de la pyme: asistente y diagnóstico, simulador, publicar ofertas y microproyectos, mazo de la pyme, revisión de entregas. |
| **Débora** | `debora` | Fondos y subsidios, verificación de datos y fuentes, README, guion de demo, pitch y pruebas del recorrido completo. |

## Qué carpetas son de quién

| Carpeta o archivo | Dueño |
|---|---|
| `package.json`, `package-lock.json`, configuración (`next.config`, `tsconfig`, `tailwind`, `.env.example`) | Carlos |
| `app/layout.tsx`, `app/page.tsx`, `app/globals.css`, `components/ui/**` (shadcn), `components/layout/**` (selector de rol) | Carlos |
| `lib/types.ts` (**contrato de datos**) | Carlos |
| `lib/store/**` (estado, persistencia, likes, matches, estados del microproyecto, restablecer demo) | Carlos |
| `lib/match/**` (`computeMatch` y sus pruebas) | Carlos |
| `lib/ai/**` (cliente de Claude, esquemas, respaldo sin API) | Carlos |
| `components/swipe/**` (tarjeta, mazo, pantalla "¡Es un match!") | Carlos |
| `data/seed/jovenes.json`, `pymes.json`, `oportunidades.json` | Carlos |
| `app/joven/**`, `features/joven/**`, `app/api/cv/**` | Abraham |
| `data/seed/recursos.json` (cursos y recursos de aprendizaje) | Abraham |
| `app/pyme/**` (salvo `app/pyme/fondos`), `features/pyme/**`, `app/api/pyme/**` | Felipe |
| `app/pyme/fondos/**`, `features/fondos/**`, `app/api/fondos/**` | Débora |
| `data/seed/programas.json` (fondos y subsidios, con fuente y fecha) | Débora |
| `README.md`, `docs/**`, `Presentacion/**`, `investigacion/**` | Débora |
| `prompts/**` | Cada uno su archivo |

Las piezas compartidas (tipos, estado, IA, swipe) se **usan** desde cualquier lado, pero solo Carlos las **modifica**. Si a alguien le falta una función o un campo, se lo pide a Carlos, que lo agrega y lo sube a `main`.

**Dependencias:** solo Carlos instala paquetes (así no chocan `package.json` ni `package-lock.json`). Si necesitas uno, pídeselo.

## Orden de trabajo

### Bloque 0: arranque (Carlos sube la base a `main`, unos 45 min)

**Carlos:** crea el proyecto Next.js con shadcn, el selector de rol, `lib/types.ts` con todos los tipos, el estado con funciones de mentira (stubs), los datos de semilla básicos y la API de IA con respaldo. Lo sube a `main` y avisa por el grupo.

Mientras tanto, sin tocar código del repo:
- **Abraham:** prepara el texto del CV de Camila, las 4 mejoras esperadas, los recursos de aprendizaje, el diseño de las pantallas del joven y las preguntas y respuestas modelo de la entrevista de Camila con Dulce Sur (para el modo de respaldo).
- **Felipe:** prepara las preguntas del asistente, las respuestas de Dulce Sur, el diagnóstico esperado, las fórmulas del simulador con números de prueba y las 2 o 3 preguntas propias que Dulce Sur haría en una entrevista.
- **Débora:** verifica las cifras del pitch y los programas estatales (enlace oficial, institución, para quién es, estado) y arma `programas.json`.

### Bloque 1: cada uno su módulo (en su rama)

Apenas la base esté en `main`, cada persona trae los cambios a su rama (ver comandos abajo) y construye lo suyo:

- **Carlos:** `computeMatch` con pruebas, el componente de swipe, la lógica de likes y match mutuo, y los estados del microproyecto. Incluye desde el inicio en `lib/types.ts` los campos `preguntasPyme` y `queValora` en la oportunidad, para que Felipe y Abraham no tengan que esperar.
- **Abraham:** perfil y CV con IA, brechas, "marcar curso como completado" que recalcula el match, mazo del joven, "Mis matches" y entrega del microproyecto.
- **Felipe:** asistente y diagnóstico, simulador de contratación, publicar como empleo o microproyecto (con el campo opcional de preguntas propias de la pyme), mazo de candidatos y revisión de entregas.
- **Débora:** sección de fondos (cuestionario, fichas, guía paso a paso y borrador de postulación con IA), README y `docs/DEMO.md`.

**Integración frecuente:** cada vez que termines una parte que funciona (idealmente cada 1 a 1,5 horas), abre un Pull Request de tu rama a `main`. Carlos lo revisa y lo une. Ramas cortas = menos choques.

### Bloque 2: integración y guion completo

- **Carlos** une todo y arregla lo que no calce.
- **Débora** recorre el guion de Dulce Sur y Camila de punta a punta, también sin API key, y anota los errores para cada responsable.
- Los demás corrigen lo suyo y, si sobra tiempo, hacen P1 (entrevista simulada adaptada: Abraham; panel de impacto: Débora).

### Bloque 3: congelamiento (última hora antes del pitch)

- **`main` se congela:** solo entran arreglos de errores aprobados por Carlos.
- Ensayo con el guion de [`Presentacion/guion-pitch.md`](Presentacion/guion-pitch.md): pitch de **2 min**, demo de **1 min**, y una ronda de preguntas con el banco de respuestas. Al menos 3 veces, una sin API key.
- Respaldo: navegador abierto con la demo, el estado ya avanzado sembrado y una copia local del repo.

## La demo dura 1 minuto: qué significa para cada uno

La pauta da **2 min de pitch, 1 min de demo y 1 pregunta**. La demo muestra solo 4 pasos (ver `Presentacion/guion-pitch.md`): publicar microproyecto → Camila completa un curso y su match sube → match mutuo → portafolio con experiencia aprobada.

| Quién | Prioridad nueva |
|---|---|
| Carlos | Que esos 4 pasos respondan al instante (sin esperar a la IA) y un **modo presentación** con atajos para saltar a cada paso y restablecer. |
| Abraham | Mazo del joven, curso que sube el match y portafolio: es más de la mitad de la demo. |
| Felipe | Botón "Publicar como microproyecto" desde el diagnóstico y mazo de candidatos con "¡Es un match!". |
| Débora | Guion, cifras verificadas, entrevistas rápidas a jóvenes y ensayos cronometrados. |

CV, entrevista adaptada, fondos y simulador se siguen haciendo (el jurado puede preguntar), pero **después** de que esos 4 pasos funcionen perfecto.

## Entrevistas adaptadas a cada pyme y cada puesto

La entrevista simulada **no es genérica**: el joven la inicia desde una oportunidad concreta ("Practicar entrevista para este puesto") y la IA hace de entrevistadora de **esa** pyme.

- **Qué usa la IA:** rubro y problema de la pyme, tareas y requisitos del cargo o microproyecto, las preguntas propias que la pyme escribió al publicar, y el perfil del joven con sus brechas para esa oferta.
- **Qué pregunta (4 o 5, una a la vez):** motivación por esa pyme, una conductual STAR sobre las tareas reales, una situacional sobre el problema concreto (en Dulce Sur: *"Un sábado llegan 30 pedidos por WhatsApp, ¿cómo los ordenas?"*), una sobre su brecha principal y las preguntas propias de la pyme.
- **Qué devuelve:** retroalimentación por respuesta, una respuesta modelo STAR sin inventar experiencia, un puntaje con rúbrica y qué preparar antes de la entrevista real con esa pyme.
- **Privacidad:** es solo para practicar. La pyme no la ve y no afecta el match.

| Quién | Qué hace |
|---|---|
| Carlos | Agrega `preguntasPyme` y `queValora` a la oportunidad en `lib/types.ts` y prepara en `lib/ai` la llamada de entrevista con su respaldo. |
| Felipe | Agrega al formulario de publicación los campos "Preguntas que te gustaría hacer" y "Qué valoras en quien postule". |
| Abraham | Construye la pantalla de entrevista (botón en la oferta, chat, retroalimentación, aviso en "Mis matches"). |
| Débora | Prueba la entrevista con al menos 2 ofertas distintas y verifica que las preguntas cambien según la pyme. |

Sigue siendo **P1**: se hace después de que el guion principal funcione.

## Comandos de Git (copiar y pegar)

**Primera vez:**

```bash
git clone https://github.com/Krl-oz/Hackaton-Samsung.git
cd Hackaton-Samsung
git checkout TU-RAMA          # carlos, abraham, felipe o debora
```

**Al empezar a trabajar y cada vez que Carlos avise que hay algo nuevo en `main`:**

```bash
git checkout TU-RAMA
git pull origin main          # trae lo nuevo de main a tu rama
npm install                   # por si Carlos agregó dependencias
```

**Para guardar y subir tu avance (seguido, varias veces por hora):**

```bash
git add .
git commit -m "Qué hiciste, en una frase"
git push origin TU-RAMA
```

**Para entregar a `main`:** en GitHub, abre un **Pull Request** de `TU-RAMA` hacia `main` y avisa a Carlos. Antes de abrirlo, corre `git pull origin main` y `npm run build` y revisa que no haya errores.

**Nunca:**
- Hacer `git push origin main` directo (solo Carlos une a `main`, mediante Pull Requests).
- Usar `git push --force`.
- Subir `.env.local` ni claves de API.
- Editar archivos de otra persona sin avisarle.

**Si aparece un conflicto:** no lo resuelvas a ciegas. Avisa a Carlos y al dueño del archivo y lo resuelven juntos.

## Cómo usar el prompt con tu agente de código

1. Abre el agente (Claude Code u otro) dentro del repo, **en tu rama**.
2. Pega el contenido del prompt definitivo.
3. Agrega al final: **"Soy [TU NOMBRE]. Trabaja solo en mis carpetas según `PLAN_DE_TRABAJO.md` y no modifiques archivos de otras personas."**
