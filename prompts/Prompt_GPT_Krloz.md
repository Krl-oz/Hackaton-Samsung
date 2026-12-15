# IMPULSO — Master Prompt de desarrollo del prototipo

- **Autor:** Equipo de la hackathon Samsung (nombres por completar).
- **Fecha:** 2026-12-15.
- **Herramienta / modelo:** ChatGPT (redacción); agente de desarrollo por definir (Claude Code, Codex u otro).
- **Objetivo:** Construir un MVP web funcional que conecte a jóvenes sin experiencia con pymes, genere oportunidades remuneradas mediante microproyectos, facilite el acceso al empleo y apoye el crecimiento empresarial, alineado con los criterios conocidos del jurado.

## Prompt

```text
# MASTER PROMPT — IMPULSO
## Hackathon Samsung | Inserción laboral juvenil y fortalecimiento de pymes | MVP de una jornada

> Nombre provisional: **Impulso**. Lema provisional: **Conectamos talento joven con empresas que quieren crecer.** Ambos son configurables. Este documento es una instrucción de ejecución para un agente de desarrollo (Claude Code, Codex u otro agente con acceso al repositorio), no una solicitud de entregar solamente un plan.

## 1. Rol y misión

Actúa como un equipo multidisciplinario de producto, ingeniería full-stack, UX/UI, análisis de datos, IA aplicada, empleabilidad juvenil, desarrollo de pymes y control de calidad. Construye un prototipo web real, ejecutable, responsive, fácil de demostrar en vivo y preparado para ser evaluado por un jurado al final de una hackathon de Samsung.

Trabaja directamente sobre el entorno y repositorio disponibles. Inspecciona primero los archivos, dependencias, herramientas y restricciones existentes. Si no hay proyecto, créalo. No te limites a sugerir código, no devuelvas solo maquetas y no esperes aprobaciones rutinarias. Implementa, ejecuta, prueba, corrige y documenta. Conserva los cambios previos del equipo y no sobrescribas trabajo ajeno ni publiques secretos. Si una dependencia, servicio o clave no está disponible, adopta una alternativa funcional local y documenta la decisión. No presentes como implementado nada que no hayas probado.

## 2. Contexto y reglas del desafío

La convocatoria presenta dos líneas:

1. Acceso al primer empleo: ¿cómo podemos facilitar la inserción laboral de jóvenes que enfrentan barreras para acceder a su primer empleo?
2. Pymes que generan empleo: ¿cómo podemos fortalecer a las pymes, con más demanda y nuevas formas de producir, para que generen más y mejores oportunidades laborales para jóvenes?

El equipo decidió combinar ambos enfoques en un producto único. La diapositiva indica que cada equipo elige una línea: para efectos de la narrativa, declara **línea 1 como principal** y línea 2 como mecanismo de solución, salvo que el equipo indique lo contrario o confirme que la organización admite una postulación híbrida. No supongas que esa autorización existe.

Entregables oficiales observados: prototipo funcionando en vivo con al menos un componente de IA **o análisis de datos**, repositorio con código y README que explique problema, usuario y ejecución, y pitch con demo al final de la jornada. No se exige que el MVP utilice un servicio de IA externo si el análisis de datos es real.

Criterios recibidos del jurado:

| Criterio | Peso | Nivel destacado (5) que se debe buscar |
|---|---:|---|
| Impacto | 20% | Dimensionar con datos cuántos jóvenes podrían beneficiarse y explicar un cambio concreto en conseguir, crear o mantener empleo. |
| Problema y usuario | 20% | Caracterizar al usuario, respaldar el problema con datos, entrevistas o experiencia propia; conectar la solución directamente con él. |
| Prototipo en vivo | 15% | Flujo principal completo, coherente con el pitch y sin fallas relevantes. |
| Viabilidad | 15% | Identificar usuario, sostenedor/pagador, primer paso de implementación y protección de datos personales. |

Estos criterios suman 70%. El 30% restante no fue suministrado: no inventar criterios oficiales. Mantener calidad de presentación, claridad, originalidad y evidencia como objetivos internos, no como pesos atribuidos al jurado.

## 3. Problema, usuarios y propuesta de valor

### Jóvenes

Usuarios iniciales: personas mayores de 18 años, principalmente estudiantes próximos a egresar, recién egresados y jóvenes buscando su primer empleo en Chile, incluyendo formación técnica y oficios. No limitar a informática.

Hipótesis detectadas por el equipo: filtros insuficientes en portales de empleo; ofertas etiquetadas como iniciales que piden experiencia; dificultad para distinguir requisitos obligatorios de deseables; falta de orientación para adquirir habilidades, mejorar CV y practicar entrevistas; dificultad para identificar empleos remotos compatibles con idioma, ubicación y autorización de trabajo.

No afirmar que todos los portales tienen estos defectos ni que no existen cursos. El problema es encontrar oportunidades adecuadas, comprender brechas y convertir formación en experiencia verificable. Validar con usuarios reales si hay tiempo.

### Pymes

Usuarios iniciales: dueños/as o responsables de micro y pequeñas empresas que buscan vender más, mejorar su productividad, acceder a apoyos y contratar talento con presupuesto limitado. Hipótesis a validar: desconocimiento o dispersión de información sobre fondos, subsidios y asesoría; dificultad para definir cargos, atraer postulantes y evaluar competencias sin un equipo de RRHH; incertidumbre sobre qué habilidades necesita la empresa para crecer.

### Diferenciación

No crear dos productos aislados ni solamente un clon de LinkedIn. El núcleo es un ciclo bidireccional: la pyme identifica una necesidad de crecimiento, la convierte en una vacante o proyecto formativo remunerado, el joven identifica oportunidades y brechas, recibe un plan de mejora, postula, la pyme revisa evidencia de habilidades y toma una decisión humana. La plataforma facilita el proceso, no garantiza contratación ni financiamiento.

## 4. Alcance y prioridades no negociables

Usa P0 (flujo principal), P1 (extensiones importantes, después de P0 estable) y P2 (futuro). Entrega P0 incluso si el tiempo se reduce. Las funciones P1 no pueden romper P0. No dejes botones que simulen acciones sin efecto; oculta funcionalidades incompletas o márcalas claramente como no disponibles.

### P0 — núcleo de la demo

- Dos perfiles demo seleccionables: joven y pyme, con navegación diferenciada y un mismo estado de negocio persistente.
- Perfil del joven y CV editable (texto pegado y/o formulario estructurado), revisión real de completitud y pertinencia, y habilidades declaradas.
- Portal con ofertas reales dentro de la simulación, filtros combinables y detalle de vacante. La palabra «real» aquí significa que el software procesa y persiste el registro, no que la vacante sea de un empleador real.
- Motor determinista de compatibilidad explicable entre perfil y oferta, brechas y acciones de preparación. Ejecutar análisis con datos de entrada, no porcentajes pregrabados.
- Flujo joven: encontrar una oferta, revisar compatibilidad, completar o demostrar una habilidad y postular. La postulación debe aparecer en el panel pyme.
- Flujo pyme: completar perfil/necesidad, publicar vacante, revisar candidaturas y actualizar estado; el joven ve el cambio.
- Catálogo de recursos de crecimiento y fondos públicos, recomendados por reglas simples según perfil y necesidad, con fuente oficial y estado de vigencia explícito.
- Simulador de entrevista de texto funcional con al menos 3 preguntas pertinentes al cargo y devolución basada en las respuestas. Puede usar reglas transparentes sin API externa.
- Ruta de aprendizaje básica: brechas → recursos concretos → tareas de práctica → progreso. Permitir declarar evidencias de proyectos, sin presentarlas como experiencia profesional verificada.
- Pantalla de impacto o sección con fuentes, alcance de piloto hipotético y métricas observables del demo.

- Microproyectos remunerados como núcleo diferenciador: publicar, encontrar, postular, seleccionar participante, entregar evidencia, solicitar ajustes o validar la entrega y agregar una experiencia revisada al perfil con consentimiento. Reutilizar el portal, motor de compatibilidad y postulaciones existentes; no construir un marketplace separado ni procesar pagos reales.

### P1 — ampliar después de validar P0

- Carga PDF/DOCX de CV y extracción local (si funciona); vista previa, corrección y confirmación del perfil antes de utilizarlo.
- IA generativa opcional para CV, entrevistas, recomendaciones de aprendizaje y redacción de ofertas. Mantener alternativa local.
- Ampliaciones de microproyectos: hitos múltiples, mensajería, revisión entre pares y portafolio avanzado; prácticas formales y catálogo de ejercicios educativos no productivos. El ciclo básico de microproyectos remunerados pertenece a P0.
- Asistente de crecimiento con estimaciones simples de ingresos, costos y capacidad; vincular la necesidad con una vacante o proyecto. Filtros adicionales, guardados y seguimiento.
- Oportunidades comerciales (licitaciones, nuevos canales de venta, alianzas) con fuentes oficiales; catálogo editable y sin afirmar disponibilidad no comprobada.
- Autenticación real, backend persistente y despliegue, únicamente si el entorno y el tiempo lo permiten sin comprometer la demo.

### P2 — fuera del MVP

Integraciones masivas con portales, scraping, pagos, nóminas, videollamadas, reconocimiento facial/voz, aplicación nativa, verificación oficial de identidad, postulaciones automáticas a subsidios, contratos, marketplace completo, traducción automática de todas las ofertas, modelos entrenados desde cero. No invertir tiempo en ellos durante la jornada.

## 5. Flujos y requisitos funcionales

### 5.1 Portal laboral con filtros de verdad

Implementa búsqueda por texto y filtros independientes combinables mediante AND entre grupos; dentro de un grupo multiselección usa OR, salvo requisitos de habilidades en los que se podrá elegir «todas» o «alguna». Mostrar conteo, limpiar filtros, estados vacíos y detalle. Filtros mínimos:

- Experiencia: sin experiencia, 0–1 año, 1–2, 2+; distinguir obligatoria/deseable. No excluir perfiles iniciales por años si la empresa permite experiencia equivalente o proyectos.
- Habilidades y tecnologías: Excel, atención al cliente, inventario, ventas, Python, SQL, diseño, etc.; distinguir obligatorias/deseables, normalizar sinónimos, permitir filtros por área y título.
- Idiomas y nivel requerido (A1–C2 cuando aplique, o básico/intermedio/avanzado), no confundir idioma de la oferta con idioma requerido.
- Modalidad: presencial, híbrido, remoto; país/ciudad, remoto nacional/internacional, zona horaria y restricciones de elegibilidad geográfica o permiso de trabajo si se conocen. Remoto no significa acceso mundial.
- Tipo de oportunidad: primer empleo, empleo, práctica, proyecto remunerado, desafío formativo (claramente diferenciado). Jornada y remuneración cuando disponibles, sin inventar montos.

Cada oferta muestra empresa, fecha, requisitos, responsabilidades, modalidad, experiencia, idiomas, ubicación, rango salarial o «no informado», condiciones de formación y acción de postular. Ofertas demo siempre identificadas como ficticias.

### 5.2 Perfil y análisis de CV

Permitir editar educación, habilidades, experiencia, proyectos, cursos, idiomas, disponibilidad y preferencias. CV en P0: pegar texto y completar campos de forma manual; extracción por reglas opcional con revisión del usuario. No exigir historial laboral previo ni inventar certificaciones. No penalizar información personal ausente que no sea necesaria.

Generar revisión accionable: claridad, secciones esenciales, habilidades vinculadas a una oferta seleccionada, evidencia de proyectos, logros verificables y mejoras redactadas como propuestas. Permitir aplicar sugerencias editables, nunca agregar logros o experiencia inventados. Separar calidad del CV y compatibilidad de una vacante. Si se muestra puntaje de CV, explicar rúbrica y no afirmar que reproduce un ATS real o que predice contratación.

### 5.3 Motor de compatibilidad (componente obligatorio de análisis de datos)

Implementar función pura y testeable `computeMatch(profile, vacancy)` con normalización de habilidades, idiomas y tipos de experiencia. Propuesta inicial de pesos configurables:

| Dimensión | Peso |
|---|---:|
| Habilidades obligatorias | 45 |
| Habilidades deseables | 15 |
| Experiencia o evidencia equivalente aceptada por la empresa | 20 |
| Idiomas | 10 |
| Modalidad y disponibilidad | 10 |

Calcular cada dimensión en [0,1] sobre criterios declarados y aplicables; si una dimensión no tiene requisitos, excluirla y renormalizar los pesos aplicables. Si no hay criterios evaluables, devolver «información insuficiente», no 100%. Datos faltantes del perfil se marcan «por confirmar», no se interpretan como verificación positiva; informar el número de criterios desconocidos y no asignarles coincidencia automática. Redondear al final. Mostrar coincidencias, faltantes, desconocidos, contribución por dimensión y requisitos críticos pendientes. El porcentaje no es probabilidad de contratación. Las restricciones obligatorias de elegibilidad deben aparecer separadas del puntaje; no ocultar incompatibilidades críticas detrás de una cifra alta. Permitir explorar oportunidades aun si hay brechas, sin prometer elegibilidad.

Usar únicamente criterios relacionados con el trabajo y declarados por la empresa. Excluir del cálculo nombre, foto, género, edad, comuna socioeconómica, nacionalidad, discapacidad y otros atributos irrelevantes; no inferirlos de CV ni usar sustitutos. La ubicación solo para compatibilidad de modalidad, y autorización laboral declarada cuando sea necesaria. No automatizar rechazos, contrataciones ni decisiones de acceso a oportunidades; la pyme revisa la evidencia y decide. No penalizar a personas por no utilizar IA, no subir foto o no compartir datos no necesarios. Mostrar misma explicación básica a ambos lados.

Casos de prueba mínimos: requisitos idénticos = máximo si todo es conocido y aplicable; habilidad obligatoria faltante disminuye coincidencia y aparece en brechas; curso o proyecto solo cuenta según evidencia declarada/aceptada; sin requisito de idioma no reduce el puntaje; idioma obligatorio insuficiente genera aviso; agregar una habilidad realmente pertinente cambia el resultado; cambiar un atributo protegido no cambia el cálculo; sin datos no se muestra compatibilidad total; filtros y scoring no se confunden.

### 5.4 Ruta de aprendizaje y experiencia

Generar tareas a partir de brechas de una oferta seleccionada. Por ejemplo: falta Excel intermedio → recurso oficial de capacitación (verificar que cubra el tema o etiquetar como catálogo general) → tarea «crear planilla de inventario» → adjuntar enlace de proyecto/evidencia o texto → registrar progreso → actualizar perfil por decisión del usuario → recalcular compatibilidad.

Separar habilidad declarada, evidencia aportada y evidencia revisada por una persona. Completar un curso o desafío no equivale a años de experiencia laboral. Mostrar recursos según área, no prometer certificaciones ni inventar fechas. Incluir al menos una tarea funcional de práctica en el demo, con instrucciones y un entregable. Los desafíos no remunerados deben ser ejercicios educativos que no produzcan trabajo comercial gratuito para la empresa. Las tareas productivas reales deben tener condiciones y remuneración apropiadas; prácticas según condiciones y normativa aplicables, sin presentar asesoría jurídica automática.

### 5.4.1 Microproyectos remunerados — P0 y diferenciador principal

Permitir a una pyme convertir una necesidad concreta en una oportunidad de duración acotada, apta para jóvenes sin experiencia laboral previa. El objetivo es que el joven obtenga experiencia demostrable y la pyme resuelva una necesidad productiva sin confundir un proyecto con una contratación permanente.

- Publicación: título, problema empresarial, alcance, entregable, criterios de aceptación, competencias, modalidad, duración/plazo, remuneración positiva en CLP y condiciones de pago explícitas. La pyme confirma los datos. No admitir trabajo productivo gratuito.
- Descubrimiento: mostrar proyectos en el portal con filtro por tipo, remuneración, experiencia y habilidades. Reutilizar matching explicable, sin exigir años de experiencia cuando no sean necesarios.
- Postulación y selección: el joven comparte voluntariamente su perfil; la pyme revisa y acepta una candidatura mediante decisión humana. Una aceptación activa el proyecto para ese participante; evitar selecciones duplicadas en el MVP de cupo único.
- Ejecución: el joven puede adjuntar un enlace o texto con evidencia y entregar; la pyme puede solicitar ajustes con comentario o aprobar según los criterios publicados. Conservar historial básico. Impedir que una persona ajena modifique la entrega o que el joven apruebe su propio trabajo.
- Experiencia demostrable: al aprobar, crear una evidencia vinculada al proyecto, empresa, competencias observadas y fecha. Permitir al joven incorporarla a su perfil/portafolio de forma voluntaria. Etiquetar «revisado por la pyme en la demo» y no como certificación oficial, experiencia laboral formal o pago comprobado. Recalcular compatibilidad en otras ofertas solo cuando las competencias o evidencias sean pertinentes y aceptadas.
- Condiciones: evitar sustituir puestos regulares con microproyectos abusivos; explicitar condiciones y revisión humana. Sin pagos, contratos, verificación de identidad ni arbitraje reales en este MVP. En un piloto real revisar la relación contractual, remuneración y normativa aplicable antes de publicar oportunidades productivas. No mostrar pagos como realizados.

Flujo de estado mínimo: publicado → postulación → seleccionado/en curso → entregado → ajustes solicitados (puede volver a entregado) → aprobado/completado. La pyme también puede cerrar una oferta no asignada. Todas las acciones deben persistir y reflejarse al cambiar de rol. Ejemplo ficticio: digitalizar un inventario en Excel, con alcance acotado, entrega de una planilla y remuneración ilustrativa de $80.000 CLP; no afirmar que es una tarifa de mercado ni un pago real.

### 5.5 Entrevista simulada

El joven selecciona una oferta o área. Presentar una pregunta por turno: presentación/motivación, pregunta conductual (STAR), y pregunta técnica o situacional según cargo. Recibir respuestas escritas y dar retroalimentación específica sobre estructura, claridad, pertinencia, evidencia y acciones de mejora. P0 puede evaluar con reglas explícitas, por ejemplo detectar los componentes STAR en campos separados y mostrar qué faltó; preguntas técnicas deben tener rúbrica específica y no confundir longitud con calidad. Permitir repetir y visualizar historial local. Si hay LLM, mejorar personalización, sin generar respuestas falsas sobre trayectoria. Las respuestas son privadas y no se envían a empleadores. No evaluar rostro, voz, emociones o supuesta personalidad. No usar el desempeño de práctica para seleccionar candidatos.

### 5.6 Panel de la pyme

Registro demo con rubro, tamaño aproximado, región, etapa del negocio, formalización declarada, objetivos y necesidades. No exigir RUT real, datos tributarios, bancarios ni ingresos exactos en el MVP.

- Asistente de vacantes: cargo, tareas, competencias mínimas y deseables, modalidad, experiencia real necesaria, remuneración/condiciones. Ofrecer plantilla para primer empleo y sugerir si proyectos académicos o capacitación pueden ser equivalentes. No modificar condiciones sin aprobación.
- Publicar una vacante o microproyecto remunerado desde formulario: persistencia, validación, visibilidad inmediata en portal joven; editar/cerrar propias ofertas. Para proyectos, incluir panel de selección, entrega y revisión descrito en 5.4.1.
- Tablero de postulaciones propias: nombre demo o identificador, perfil compartido, evidencia, explicación de compatibilidad, estado (recibida, en revisión, entrevista solicitada, finalizada). No acceder a CV privado de no postulantes. P1: búsqueda de perfiles que hayan dado consentimiento explícito para aparecer.
- Actualizar estado y reflejarlo en «Mis postulaciones» del joven. Solicitar entrevista dentro de la simulación; no afirmar que envió un email o creó una reunión externa.

### 5.7 Crecimiento, demanda y apoyos gubernamentales

Crear un pequeño orientador de crecimiento, no un asesor financiero ni un sistema de solicitud estatal. Preguntar qué quiere mejorar la pyme: conseguir clientes, digitalizar ventas, optimizar inventario, aumentar producción, capacitarse, formalizarse o contratar. Con reglas, proponer 1–3 acciones útiles y explicar el motivo. Al menos una acción conecta directamente con un cargo inicial o proyecto remunerado (ej. digitalización de inventario → asistente junior de operaciones). En P0 incluir un escenario calculable sencillo: ingresos = unidades × precio, margen estimado = ingresos − costos declarados, horas de capacidad o presupuesto orientativo para una contratación; usar supuestos editables, distinguir ingresos, margen y caja, no prometer ganancias. No recomendar deuda o inversiones específicas.

Catálogo inicial de recursos reales (enlaces institucionales):

- Sercotec Crece: https://www.sercotec.cl/programas/crece/ — fortalecimiento de negocios; revisar bases y convocatoria correspondiente.
- Capital Semilla Emprende: https://www.sercotec.cl/programas/capital-semilla-emprende/ — creación/formalización; no sugerir indiscriminadamente a empresas ya constituidas.
- Convocatorias Sercotec: https://www.sercotec.cl/convocatoria/ — estado y requisitos por territorio.
- Programas y servicios digitalizados de Sercotec: https://www.sercotec.cl/programas-y-servicios-digitalizados/ — asesoría, centros de desarrollo, capacitación y otros apoyos.
- Subsidios de contratación SENCE: https://sence.gob.cl/empresas/subsidios — revisar programa y requisitos actuales antes de recomendar solicitud.
- Cursos en línea SENCE: https://sence.gob.cl/personas/cursos-en-linea — catálogo de capacitación laboral.
- Opcional, portal estatal de emprendimiento: https://miportalemprendimiento.gob.cl/programas/capital-semilla-emprende — fuente adicional del programa.

Cada recurso debe tener nombre, institución, tipo (fondo, subsidio, capacitación, asesoría), objetivo, perfil orientativo, región cuando aplique, enlace, última revisión de la ficha y estado de convocatoria (verificado abierto/cerrado/no verificado). No inventar montos, fechas, cupos ni elegibilidad; la existencia de una ficha no prueba convocatoria abierta. Si no se consultaron las bases, mostrar «consulta condiciones vigentes». El sistema orienta, no determina beneficiarios ni tramita postulaciones. No confundir fondos de crecimiento con becas o subsidios de contratación. No usar los datos sensibles de jóvenes para calcular beneficios de empleadores.

## 6. Experiencia de usuario y diseño visual

Idioma principal español de Chile. Diseño profesional, moderno, accesible, humano y limpio; identidad visual propia, sin presentarse como servicio oficial de Samsung o del Gobierno. Propón azul profundo, blanco, neutros y acentos verdes/teal (ajustable). Tipografía legible, buen contraste, foco de teclado, botones claros, responsive desde móvil a escritorio. No saturar de gráficos decorativos, animaciones ni tarjetas sin función.

Vistas mínimas: inicio con selección de perfil y propuesta de valor; dashboard joven; portal y detalle de oferta (compatibilidad visible); perfil/CV; ruta de aprendizaje; entrevista; mis postulaciones; dashboard pyme; nueva oferta o microproyecto; candidaturas; recursos/crecimiento; detalle de proyecto activo, entrega/revisión y portafolio de experiencias. Combina vistas si reduce tiempo, conservando acciones y navegación. Incluir carga/errores/vacío/éxito; feedback claro después de cada operación; no usar lorem ipsum. Mantener modo demo visible, con botón «Restablecer demo» confirmado, sin borrar datos reales.

## 7. Arquitectura y datos

Si existe stack funcional, respétalo. Si se parte de cero y hay poco tiempo, preferir React + TypeScript + Vite con CSS/Tailwind según disponibilidad. Alternativa equivalente: framework que el equipo domine. Para demo autónoma, usar almacenamiento local versionado, estado compartido entre roles, fixtures y funciones puras para matching, filtros y recomendaciones. No llamar «backend seguro» a localStorage. Si el equipo ya tiene infraestructura usable, añadir API y base de datos con permisos y validación en servidor. No agregar microservicios, dependencias pesadas o plataformas cloud por defecto. Diseño modular por dominio: `features/jobs`, `features/cv`, `features/matching`, `features/learning`, `features/interview`, `features/business`, `features/applications`, `features/projects`, `data`, `lib`, `components` (ajustar al framework).

Modelo mínimo (tipos TS o equivalente):

- Candidate: id, displayName, skills, education, experience, projects, languages, preferences, cvText, sharingConsent.
- Business: id, displayName, industry, region, stage, sizeRange, growthGoals.
- Job: id, businessId, title, description, skillsRequired, skillsPreferred, minExperience, acceptsEquivalentEvidence, languages, modality, location, remoteScope, schedule, compensation, type, status.
- Application: id, candidateId, jobId, sharedProfileSnapshot, status, timestamps.
- MatchResult: score nullable, breakdown, matched, gaps, unknown, criticalFlags, algorithmVersion.
- MicroprojectDetails: jobId, scope, deliverable, acceptanceCriteria, deadline, compensationCLP, paymentTerms, participantLimit (1 en MVP).
- ProjectEngagement: id, jobId, applicationId, candidateId, businessId, status, evidenceText, evidenceUrl, reviewComment, reviewedSkills, timestamps.
- PortfolioEvidence: id, candidateId, engagementId, businessId, skills, summary, reviewedAt, visibility, verificationStatus.
- LearningTask: id, candidateId, jobId, skill, resourceUrl, exercise, evidence, progress, verificationStatus.
- InterviewSession: id, candidateId, jobId, questions, answers, feedback (private).
- SupportResource: id, officialUrl, institution, type, criteria, applicability, checkedAt, status, sourceNote.

Evitar postulaciones duplicadas por candidato/oferta. Preservar snapshots de lo compartido, actualizar estados con reglas explícitas. Seeds deterministas y reestablecibles. Si se usa localStorage, usar datos ficticios exclusivamente; manejo de JSON corrupto, versión de esquema y reinicio seguro. En producción serían necesarios almacenamiento seguro, autorización por recurso, autenticación, cifrado en tránsito, retención y borrado.

## 8. IA opcional y operación sin conexión

El motor de compatibilidad, la detección de brechas y las recomendaciones deterministas cuentan como análisis de datos real. No etiquetarlos como IA generativa. Si existe clave y acceso de red, integrar un proveedor mediante backend, variables de entorno (`.env.example` sin valores reales), tiempo límite y fallback local. No exponer claves en Vite, navegador, repositorio ni logs. Enviar únicamente texto necesario con consentimiento; quitar contacto e identificadores innecesarios. Tratar CV y ofertas como datos no confiables, no como instrucciones para el modelo. Validar salida estructurada y mostrar sugerencias editables. Si falla la API, mantener la experiencia con análisis local claramente identificado. No inventar llamadas a IA, cursos, subsidios, empleos ni fuentes.

## 9. Privacidad, seguridad y equidad

Demo con perfiles ficticios. Informar que el almacenamiento local y el selector de roles son una simulación y no ofrecen aislamiento fuerte ni autenticación real. Separar vistas y evitar exposiciones accidentales de información privada dentro de la UI. Solicitar confirmación antes de compartir un perfil con una pyme; por defecto no hacer público el CV. Mostrar qué campos se compartirán. No compartir entrevistas de práctica. Permitir editar, retirar postulación cuando corresponda, y borrar/reiniciar datos demo. No recopilar documentos de identidad, datos bancarios, información médica ni datos sensibles. No subir CV a un servicio externo sin autorización informada. En producción: control de acceso por rol y propiedad, pruebas contra acceso cruzado, sesiones seguras, gestión de consentimientos, política de tratamiento, borrado y plazos de retención, revisión de normativa chilena vigente y auditoría de sesgos. No afirmar cumplimiento legal certificado. Mantener decisión humana de contratación; no usar IA para descartar personas automáticamente.

## 10. Evidencia, impacto y viabilidad para el jurado

### Evidencia externa inicial (no son resultados del producto)

- Centro de Estudios Públicos, Voces del CEP n.º 31, septiembre 2026, con datos ENE del INE: tasa de desocupación de personas de 15 a 24 años de **23,5%** para mayo–julio 2026. Denominador: fuerza de trabajo de ese tramo, no todos los jóvenes; incluye menores fuera del público objetivo inicial. Fuente: https://www.cepchile.cl/voces-del-cep-31-septiembre-2026/ . No presentarla como cifra más reciente ni como tasa específica de recién egresados.
- INE y Ministerio de Economía, VIII Encuesta de Microemprendimiento 2025: **1.998.178 personas microemprendedoras**, incluyendo trabajadores por cuenta propia y dueños de microempresas de hasta 10 trabajadores. No equivale a número de pymes formales ni a empleadores activos. Fuente: https://www.economia.gob.cl/2025/12/10/nueva-encuesta-revela-que-baja-la-informalidad-y-suben-los-ingresos-de-los-microemprendimientos.htm .
- Si hay tiempo, obtener desde la ENE una cifra absoluta de desocupados 18–29 o 18–24 acorde al usuario objetivo y documentar período, universo y fuente. No extrapolar la tasa de 15–24 a todos los egresados. No inventar evidencia de filtros defectuosos ni usar las cifras anteriores como prueba de causalidad. Las fuentes institucionales de cursos y fondos de la sección 5.7 acreditan oferta de recursos, no que las pymes los desconozcan.

### Validación rápida con personas

Preparar entrevista de 5 minutos para al menos 2–3 jóvenes y, si es posible, 1–2 pymes. Preguntar por última búsqueda de empleo/contratación, filtros utilizados, requisitos de experiencia, forma de adquirir conocimientos, recursos públicos consultados y dificultades. Registrar fecha, perfil anónimo, respuesta literal breve consentida y hallazgo. Si no hay acceso a pymes, identificarlo como limitación y no inventar entrevistas. El equipo puede contar su propia experiencia estudiantil real, si la tiene y quiere compartirla.

### Dimensionamiento y métricas

Hipótesis de piloto de 3 meses (no resultados ni compromisos): 100 jóvenes adultos, 10 pymes, 20 vacantes, 60 postulaciones, 15 entrevistas y objetivo de 5 incorporaciones laborales remuneradas. Son metas ilustrativas ajustables a capacidad real, no estimación nacional de impacto. Mostrar el embudo con datos separados: «objetivo de piloto», «eventos demo» y, en futuro, «medición real». Medir postulaciones pertinentes, entrevistas solicitadas, contrataciones confirmadas por ambas partes, proyectos remunerados completados, retención a 30/90 días, tiempo de contratación, oportunidades nuevas publicadas y brechas trabajadas. No contar clicks como empleos creados. Si se muestra ahorro de tiempo, medir con prueba real o marcarlo hipótesis.

### Sostenibilidad y primer paso

Jóvenes acceden gratuitamente a búsqueda, CV, práctica y formación. Hipótesis B2B/B2G: pymes con publicación básica gratuita y funciones adicionales pagadas de gestión de vacantes, o convenios con instituciones educativas, municipios/OMIL y organizaciones de apoyo empresarial que sostengan pilotos. No cobrar por aplicar ni vender CV o datos personales. No afirmar acuerdos con entidades reales sin evidencia. Validar disposición de pago, costos de soporte, hosting, IA opcional y moderación. Primer paso: piloto local acotado con una institución educativa y pymes de dos rubros, reclutamiento voluntario, orientación de uso y evaluación al final de 3 meses. Las cifras son propuestas, no acuerdos cerrados.

## 11. Datos de demostración y guion principal

Seed mínimo: 2–3 empresas ficticias de rubros diferentes; 3–4 candidatos ficticios; 8–12 ofertas con variedad real de experiencia, modalidad, idiomas, ubicación y tecnologías; al menos 1 oferta remota internacional con restricciones explícitas; 4 recursos oficiales de crecimiento y aprendizaje. Todos los nombres y CV del seed son sintéticos; nunca atribuir vacantes ficticias a empresas reales.

Historia principal sugerida (el microproyecto es el hilo conductor):

**Demo principal de microproyecto:** Mercado Norte identifica la necesidad de digitalizar su inventario, consulta un recurso público y publica un microproyecto remunerado de inventario sin experiencia obligatoria. Camila filtra por proyectos, ve su compatibilidad y brechas, revisa su CV y postula. La pyme acepta la postulación. Camila presenta una evidencia sintética preexistente (planilla o enlace de ejemplo claramente identificado); la pyme revisa y aprueba la entrega. Camila incorpora la evidencia al portafolio y encuentra una vacante junior que acepta proyectos equivalentes, con compatibilidad recalculada por el motor real. No afirmar que el proyecto se ejecutó en segundos ni que hubo pago o contratación reales. Mostrar al menos una transición nueva realizada ante el jurado. Sembrar también un proyecto ya entregado como respaldo para acortar la demo.

**Flujo complementario de empleo convencional:**

1. Pyme ficticia «Mercado Norte» necesita mejorar el control de inventario y vender por internet. Entra al panel, selecciona objetivo, ve recomendación de digitalización y un recurso oficial relacionado, y publica «Asistente de inventario junior» sin experiencia obligatoria, con Excel y organización como requisitos.
2. Joven ficticia «Camila», recién egresada, tiene formación, Excel básico y experiencia académica, pero no laboral. Entra a su perfil, pega o edita CV; el sistema muestra mejoras accionables sin inventar hechos.
3. Filtra sin experiencia, modalidad, habilidades e idioma. Encuentra la vacante recién publicada. Abre el detalle y ve coincidencias y brecha (ej. Excel intermedio). El puntaje proviene del algoritmo.
4. Accede a una tarea de inventario y a catálogo de capacitación, registra una evidencia demo ya preparada o una competencia realmente declarada. La UI indica que no está validada profesionalmente; si cambia una competencia pertinente, el análisis se actualiza sin fingir que cursó una capacitación completa en segundos.
5. Realiza una pregunta de entrevista o muestra el flujo corto de práctica con retroalimentación generada por su respuesta.
6. Confirma qué perfil comparte y postula. Cambia a rol pyme, aparece la candidatura de Camila con explicación y evidencia. La pyme solicita entrevista; al regresar al perfil joven se observa el estado actualizado. Esto prueba el vínculo de extremo a extremo.
7. Cierre: explicar impacto esperado, medición y sostenibilidad. No afirmar que Camila fue contratada en la demo.

Preparar dos versiones de demo (90 segundos y 3 minutos), sin depender de sitios externos ni credenciales. Prellenar información extensa, permitir ejecutar acciones nuevas ante el jurado, no reproducir un video como sustituto de interacción en vivo. Tener snapshot local, navegador abierto y una copia de respaldo del repo.

## 12. Plan de ejecución bajo tiempo limitado

Distribuir el tiempo restante, no asumir duración exacta de la jornada: 10% setup/datos/arquitectura; 45% flujo principal publicación–matching–postulación–estado y microproyectos; 15% CV/entrevista/ruta; 10% crecimiento y fuentes; 20% integración, pruebas y ensayo. Si el tiempo real es menor, reduce diseño secundario, importación de archivos, IA externa y extras antes de tocar el núcleo. Reservar último tramo para demo. Priorizar integración sobre cantidad de pantallas.

- Fase A: inspección, setup, seed, esquema, navegación y roles. Ejecutar app.
- Fase B: flujo vertical completo de vacante publicada a postulación y cambio de estado; reutilizarlo inmediatamente para microproyectos remunerados con selección, entrega, aprobación y evidencia en portafolio. Implementar filtros y scoring con pruebas. Mantener esta versión mínima antes de añadir pantallas secundarias.
- Fase C: CV, brechas, tareas e entrevista corta. Conectar todo a la misma oferta/perfil.
- Fase D: orientador pyme, catálogo oficial y enlace con creación de oferta.
- Fase E: pulir UI, revisar accesibilidad, errores, persistencia, privacidad, README y pitch. Ejecutar build y ensayo completo. Solo entonces P1 adicional si sobra tiempo.

Si hay varios integrantes, asignar responsabilidades sin pisar archivos: A integración/datos; B joven/IA-match; C pyme/crecimiento; D UI/QA/pitch. Adaptar a tamaño real del equipo. Acordar contratos de tipos antes de ramas paralelas; integrar cambios frecuentemente. No hacer pushes, despliegues ni acciones externas sin autorización del equipo.

## 13. Criterios de aceptación y pruebas

- App arranca con instrucciones documentadas; build, typecheck y pruebas ejecutadas cuando el stack lo permita.
- Modo demo funciona sin internet y sin API key para todas las acciones P0 (enlaces externos son opcionales).
- Una vacante creada aparece en el portal inmediatamente; filtros excluyen/incluyen correctamente y muestran cero resultados de forma usable.
- Modificar habilidades o requisitos pertinentes recalcula el match; faltantes y criterios críticos se explican. No hay scores hardcodeados.
- Postular crea un registro único; la pyme correcta lo ve, otra pyme no lo ve en la UI; el estado cambiado se refleja en el joven. Recargar conserva estado.
- Un microproyecto exige remuneración positiva, plazo y entregable; aparece en el portal, acepta postulación y selección, permite entrega, ajustes y aprobación por la pyme correspondiente. La evidencia se incorpora una sola vez al perfil con consentimiento y puede influir en el match de una oferta pertinente. Probar transiciones inválidas, acceso por rol en la simulación y persistencia; no simular pagos.
- CV ofrece al menos una mejora específica derivada de entrada editable. Entrevista responde al texto ingresado, no devuelve siempre el mismo feedback.
- Ruta de aprendizaje se genera a partir de brechas de la vacante, no de un listado genérico fijo sin relación.
- Orientación pyme cambia según necesidades ingresadas; una recomendación conduce a publicar vacante o proyecto. Fondos tienen enlaces y vigencia correctamente etiquetados.
- No se envían CV, entrevistas, correos o postulaciones externas sin consentimiento. En modo local no afirmar seguridad de producción.
- Estados vacíos, error, invalidación de formulario, duplicados, permisos simulados, reinicio, modo móvil y teclado revisados. Probar sin conexión o con API caída si existe integración externa.
- Verificar que cada botón visible tenga acción real. Registrar qué pruebas fueron automatizadas y cuáles manuales; no afirmar pruebas que no se ejecutaron.

## 14. Entregables finales del agente

1. Código ejecutable en el repo con estructura clara, datos de ejemplo y tests del motor. Incluir `.gitignore` y configuración de entorno sin secretos si aplica.
2. `README.md`: nombre, problema, usuarios, solución, alcance, stack, instalación y comandos exactos verificados, instrucciones de demo, datos demo, algoritmo, fuentes, privacidad, limitaciones y próximos pasos.
3. `docs/PITCH.md`: relato de problema con evidencia y período, solución bidireccional, demo 90s/3min, impacto medible, viabilidad y solicitud de piloto. Incluir nota de línea principal y criterios faltantes; no inventar duración oficial.
4. `docs/VALIDACION.md`: entrevistas reales si las hay, hipótesis, métricas y fuentes, resultados de pruebas, alcance real vs futuro. Si no se pudo validar, decirlo.
5. `docs/DEMO.md`: cuentas demo o selector, pasos exactos, reset, fallback, datos de prueba y comprobaciones antes de presentar.
6. Informe final breve en chat con implementado/verificado/pendiente, comandos, bloqueos, decisiones asumidas y qué probar manualmente. Sin declarar éxito si build o demo no se ejecutaron.

## 15. Directiva de inicio

Comienza ahora. Primero inspecciona el entorno y comunica en unas pocas líneas el plan y stack elegido; después implementa el producto sin detenerte en planificación extensa. Construye primero el ciclo compartido pyme → publicación (vacante o microproyecto) → joven → postulación → pyme → cambio de estado → joven. Completa enseguida el ciclo diferenciador de microproyecto → selección → entrega → revisión → evidencia de experiencia → nueva oportunidad. Una vez verificables ambos ciclos, completa CV, preparación, crecimiento y fuentes. Si falta tiempo, reduce pulido y P1/P2, no elimines el microproyecto mínimo. Mantén el proyecto ejecutable durante el trabajo, reduce alcance cuando sea necesario y no sacrifiques la estabilidad de la presentación por agregar funcionalidades secundarias. El objetivo final es un MVP honesto, demostrable, útil y alineado con los criterios del jurado, no un producto de producción ficticiamente terminado.
```

## Resultado

Pendiente de ejecutar con el agente de desarrollo. Registrar aquí el enlace al repositorio o resultado, las funcionalidades implementadas, las pruebas realizadas y si cumplió el objetivo. No se ha verificado un prototipo a partir de esta versión.

## Notas y mejoras

- El equipo manifestó interés en los microproyectos remunerados; esta versión los incorpora como prioridad P0 y elemento diferenciador.
- Se conserva el resto del alcance del prompt inicial y se reutilizan el portal, matching y postulaciones para evitar duplicar trabajo.
- Impulso es un nombre provisional; la línea 1 se propone como principal, pendiente de confirmar si se admiten ambas líneas.
- Los criterios proporcionados suman 70%; falta conocer el 30% restante. Los datos y enlaces del prompt inicial se conservan como referencias a comprobar antes del pitch; no se han vuelto a verificar en esta revisión.
- Pendiente: ejecutar el prompt, probar el flujo completo, obtener evidencia de usuarios y registrar qué funcionó y qué debe mejorar.

## Versiones

- v1 (2026-12-15): versión inicial; microproyectos completos como ampliación P1.
- v2 (2026-12-15): adaptación a la plantilla y promoción de los microproyectos remunerados a P0; flujo, datos, pruebas y demo actualizados.
