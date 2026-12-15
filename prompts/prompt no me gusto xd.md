# Prototipo de Portal de Empleo Junior y Crecimiento para PyMEs

- **Autor:** Abraham Zapata (y equipo)
- **Fecha:** 2026-12-15
- **Herramienta / modelo:** Gemini (para ejecutar en v0, Bolt.new, Lovable o similares)
- **Objetivo:** Construir un prototipo web interactivo de alta fidelidad (frontend funcional con estado local y datos de prueba realistas) que conecte a talento con poca o nula experiencia con PyMEs, integrando herramientas de empleabilidad (CV, entrevistas, cursos), asesoría de capital y perfiles para PyMEs, y un motor de match explicable.

## Prompt

```text
Actúa como un Arquitecto de Software Frontend y Diseñador de Producto (UX/UI) Senior especializado en plataformas HRTech y SaaS B2B/B2C. 

Tu tarea es diseñar y programar un prototipo web interactivo y completamente navegable (usando React, Tailwind CSS e íconos de Lucide) para una plataforma que resuelve dos problemas a la vez: la barrera de entrada laboral para personas sin experiencia y la falta de orientación y capital de las PyMEs para contratar y crecer.

### ARQUITECTURA GENERAL Y NAVEGACIÓN
- **Selector de Rol Persistente:** Una barra superior limpia que permita alternar en cualquier momento entre la vista **"Talento (Busco Empleo)"** y **"PyME (Busco Crecer)"**, además de una pantalla de bienvenida (Landing) que explique la propuesta de valor y dirija a cada rol.
- **Estado Compartido (React State):** Las acciones que haga el usuario deben reflejarse en vivo en el prototipo (ej. si el candidato completa un curso recomendado, su porcentaje de Match con las PyMEs debe subir; si la PyME genera un perfil recomendado, debe poder publicarlo como vacante).

---

### MÓDULO 1: PORTAL PARA TALENTO JUNIOR (BUSCADOR DE EMPLEO)

1. **Buscador de Empleos con Filtros de Valor de Mercado:**
   - Panel lateral de filtros combinables en tiempo real:
     - *Años de experiencia:* Sin experiencia (0 años), Menos de 1 año, 1 a 2 años.
     - *Idiomas y nivel:* Inglés, Portugués, etc., con selector de nivel (Básico A1-A2, Intermedio B1-B2, Avanzado C1+).
     - *Modalidad:* Remoto, Híbrido, Presencial.
     - *Habilidades/Certificaciones clave:* Etiquetas seleccionables (ej. Excel avanzado, Python, Marketing Digital, Atención al cliente, Licencia de conducir).
   - Tarjetas de oferta que muestren claramente el % de compatibilidad, requisitos mínimos y una insignia de *"Apto Primer Empleo"*.

2. **Orientador y Revisor de CV (Simulador ATS):**
   - Interfaz para subir un archivo (simulado) o pegar el texto del CV / llenar un formulario rápido (educación, proyectos académicos, habilidades, idiomas).
   - Al presionar "Analizar CV", mostrar una breve animación de carga y devolver un **Panel de Diagnóstico**:
     - Puntaje general (0 a 100).
     - Fortalezas detectadas.
     - Alertas de mejora concretas (ej. *"No tienes experiencia formal, pero puedes destacar tu proyecto de título o trabajos universitarios"*, *"Faltan palabras clave para tu rubro"*).
     - Checklist interactivo de correcciones recomendadas.

3. **Simulador de Entrevistas Interactivo:**
   - Selector previo: elegir especialidad/área (ej. Tecnología, Administración, Ventas, Diseño) y tipo de entrevista (RRHH / Técnica básica).
   - Interfaz tipo chat o tarjetas secuenciales con 4 preguntas reales frecuentes para perfiles junior.
   - Al enviar cada respuesta, el sistema debe entregar **feedback estructurado**: evaluación de claridad, sugerencia usando el método STAR (Situación, Tarea, Acción, Resultado) y un tip práctico para entrevistas reales. Al final, mostrar un resumen de desempeño.

4. **Academia y Recomendador de Cursos (Cierre de Brechas):**
   - Sección dinámica según la especialidad del candidato.
   - Mostrar tarjetas de cursos cortos y certificaciones con: nombre, duración, nivel, plataforma/entidad (ej. SENCE, Coursera, Google Activate) y el **impacto estimado en el mercado** (ej. *"+15% de Match en vacantes de tu área"*).
   - Incluir un botón **"Marcar como completado"** que agregue la habilidad al perfil del candidato y actualice sus matches.

---

### MÓDULO 2: PORTAL PARA PYMES

1. **Guía de Capital y Financiamiento Estatal:**
   - Filtro rápido según la etapa de la PyME (*Idea/Emprendimiento*, *Inicio de actividades*, *En crecimiento*) y necesidad (*Capital de trabajo*, *Digitalización*, *Contratación*).
   - Catálogo de fondos concursables y subsidios reales referenciales (ej. *Capital Semilla Emprende*, *Fondo Crece de SERCOTEC*, *Programas CORFO*, *Subsidio al Empleo Joven*).
   - Cada tarjeta debe incluir: monto referencial, requisitos clave, estado de convocatoria (simulado) y un modal con una **guía paso a paso** y checklist de documentos para postular.

2. **Asesor de Perfiles Profesionales (Diagnóstico de Crecimiento):**
   - Un cuestionario corto de 3 a 4 pasos sobre la PyME: rubro, tamaño actual del equipo y principal cuello de botella (ej. *Pocas ventas digitales*, *Desorden en inventario/finanzas*, *Falta de página web o automatización*).
   - Como resultado, el sistema genera una **Recomendación Estratégica**: qué perfil profesional junior debería contratar primero (ej. *"Analista de Marketing Digital Junior"* o *"Desarrollador Web en Práctica"*), por qué ese perfil hará surgir el negocio, rango salarial referencial y un botón directo **"Crear vacante con este perfil"** que la añade al sistema de Match.

---

### MÓDULO 3: MOTOR DE "MATCH" INTELIGENTE (NÚCLEO)

- Vista dedicada (accesible desde ambos portales, adaptada a cada rol) que cruza las necesidades de las PyMEs con los perfiles de los candidatos.
- **Desglose transparente del Match:** Cada tarjeta de Match debe mostrar el porcentaje total (ej. *88% Match*) y una barra o tooltip explicando el porqué:
  - Habilidades y cursos (40%)
  - Nivel de experiencia requerido (25%)
  - Idiomas (20%)
  - Modalidad/Disponibilidad (15%)
- Acciones directas en la tarjeta: **"Ver detalle del perfil/PyME"**, **"Guardar"** y **"Iniciar contacto / Agendar entrevista"** (con un modal funcional para elegir fecha y hora).

---

### REQUISITOS DE DISEÑO, UX Y DATOS DE PRUEBA
- **Estética:** Diseño moderno, limpio, con buena jerarquía visual, paleta profesional (ej. tonos azul índigo/esmeralda sobre fondo gris muy claro o modo oscuro limpio) y completamente responsivo.
- **Feedback visual:** Usar notificaciones tipo *toast* al guardar ofertas, completar cursos o agendar entrevistas, y estados de carga breves en el revisor de CV y el asesor de PyMEs para dar sensación de producto real.
- **Mock Data realista (en español):** Poblar el prototipo desde el inicio con al menos 6 ofertas de empleo junior variadas, 5 perfiles de candidatos, 6 cursos recomendados y 4 fondos de financiamiento estatal para que cualquier persona pueda probar todos los flujos sin tener que crear datos desde cero.