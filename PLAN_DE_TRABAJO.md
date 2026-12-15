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
| **Débora** | `debora` | Fondos y subsidios, becas y programas para jóvenes (`sipi/becas/`), verificación de datos y fuentes, README, guion de demo, pitch y pruebas del recorrido completo. |

## Qué carpetas son de quién

La aplicación se encuentra en [`entregables/SIPI/`](entregables/SIPI/README.md). Las rutas de código de la tabla parten de esa carpeta. Las funciones de negocio (modelos, estado, match e IA con respaldo) ya están en `sipi/comun/`; lo que queda es conectarlas en las pantallas de cada módulo.

| Carpeta o archivo | Responsable |
|---|---|
| `app.py`, `requirements.txt`, `.env.example`, `sipi/interfaz.py` y pruebas comunes | Carlos |
| `sipi/comun/`, `sipi/recursos/` y `sipi/datos/`. Portada, diseño, navegación y datos compartidos | Carlos |
| `sipi/comun/modelos.py`, `estado.py`, `match.py` e `ia.py`, previstos para la implementación | Carlos |
| `sipi/joven/`. Incluye `cv.html`, `jobs.html`, `learn.html`, `ychat.html` y los futuros recursos de aprendizaje | Abraham |
| `sipi/pyme/`. Incluye `chat.html`, `diagnosis.html`, `budget.html`, `offers.html` y `matches.html` | Felipe |
| `sipi/fondos/`. Incluye `library.html`, `resumen.html` y el futuro catálogo de programas | Débora |
| `sipi/becas/` (becas y programas para jóvenes, menú del joven) | Débora |
| Documentación, `README.md`, `docs/`, `Presentacion/` e `investigacion/` en la raíz del repositorio | Débora |
| `prompts/` en la raíz del repositorio | Cada integrante mantiene su archivo |

Cada módulo tiene su propio `__init__.py` para registrar vistas y acciones. Las plantillas se editan directamente en su carpeta. Guarda ahí también el código Python y los estilos específicos. Si falta un campo o una dependencia compartida, coordina con Carlos. Cada integrante instala las mismas versiones desde `requirements.txt`.

## Orden de trabajo

### Bloque 0: arranque (Carlos sube la base a `main`, unos 45 min)

**Carlos** revisa la base de Gradio de la rama `felipe` y la integra por pull request. Comprueba ambos roles y avisa cuando esté disponible en `main`. Luego define los modelos y el estado de sesión en Python, el motor de compatibilidad y la conexión de IA con respaldo.

Mientras se integra la base, cada integrante prepara su contenido.

- **Abraham:** prepara el texto del CV de Camila, las 4 mejoras esperadas, los recursos de aprendizaje, el diseño de las pantallas del joven y las preguntas y respuestas modelo de la entrevista de Camila con Dulce Sur (para el modo de respaldo).
- **Felipe:** prepara las preguntas del asistente, las respuestas de Dulce Sur, el diagnóstico esperado, las fórmulas del simulador con números de prueba y las 2 o 3 preguntas propias que Dulce Sur haría en una entrevista.
- **Débora:** verifica las cifras del pitch y los programas estatales (enlace oficial, institución, para quién es, estado) y arma `sipi/fondos/programas.json`.

### Bloque 1: cada uno su módulo (en su rama)

Apenas la base esté en `main`, cada persona trae los cambios a su rama (ver comandos abajo) y construye lo suyo:

- **Carlos:** `computeMatch` con pruebas, el componente de swipe, la lógica de likes y match mutuo, y los estados del microproyecto. Incluye desde el inicio en `sipi/comun/modelos.py` los campos `preguntasPyme` y `queValora` en la oportunidad, para que Felipe y Abraham no tengan que esperar.
- **Abraham:** perfil y CV con IA (subir el CV una vez y generar un CV adaptado a cada cargo o proyecto), brechas, "marcar curso como completado" que recalcula el match, mazo del joven, "Mis matches" y entrega del microproyecto.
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
| Carlos | Agrega `preguntasPyme` y `queValora` a la oportunidad en `sipi/comun/modelos.py` y prepara en `sipi/comun/ia.py` la llamada de entrevista con su respaldo. |
| Felipe | Agrega al formulario de publicación los campos "Preguntas que te gustaría hacer" y "Qué valoras en quien postule". |
| Abraham | Construye la pantalla de entrevista (botón en la oferta, chat, retroalimentación, aviso en "Mis matches"). |
| Débora | Prueba la entrevista con al menos 2 ofertas distintas y verifica que las preguntas cambien según la pyme. |

Sigue siendo **P1**: se hace después de que el guion principal funcione.

## Git y Gradio

Reemplaza `TU-RAMA` por `carlos`, `abraham`, `felipe` o `debora`. Ejecuta los comandos de Git desde la raíz del repositorio. Quienes ya tienen una copia local pueden omitir la clonación.

```sh
git clone https://github.com/Krl-oz/Hackaton-Samsung.git
cd Hackaton-Samsung
git switch TU-RAMA
git status
git fetch origin
git merge origin/main
```

Una vez integrada la base, abre una segunda terminal dentro de `entregables/SIPI`. Crea y activa el entorno virtual con Python 3.12 según la [guía de la app](entregables/SIPI/README.md). Instala las dependencias al comenzar y cuando cambie `requirements.txt`.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python app.py
```

En la terminal de Git, guarda solo los archivos que correspondan a tu parte. Reemplaza `RUTA` por una ruta real, por ejemplo `entregables/SIPI/sipi/pyme` para Felipe.

```sh
git status --short
git add -- RUTA
git diff --cached --stat
git commit -m "Describe tu cambio"
git fetch origin
git merge origin/main
```

Después de integrar cambios, vuelve a ejecutar las pruebas y abre la app. Si todo funciona, ejecuta `git push origin TU-RAMA` y abre un pull request hacia `main` para que Carlos lo revise. Repite `git fetch origin` y `git merge origin/main` cada vez que se anuncie una integración.

Evita los envíos directos a `main`, los envíos forzados y las claves de API en Git. Si aparece un conflicto, revisa los cambios con Carlos y con quien mantiene el archivo.

## Cómo usar el prompt con tu agente de código

1. Abre el agente (Claude Code u otro) dentro del repo, **en tu rama**.
2. Pega el contenido del prompt definitivo.
3. Agrega al final: **"Soy [TU NOMBRE]. Trabaja solo en mis carpetas según `PLAN_DE_TRABAJO.md` y no modifiques archivos de otras personas."**
