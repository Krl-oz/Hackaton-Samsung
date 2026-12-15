# Demo de SIPI (1 minuto)

Guion paso a paso para la demo en vivo, cómo restablecerla y qué hacer si algo falla. El texto que se dice en cada paso está en [`Presentacion/guion-pitch.md`](../Presentacion/guion-pitch.md#demo-en-vivo-1-minuto). Todos los datos son ficticios.

> **Estado al 15-12-2026:** los 4 pasos funcionan en la app. El paso 1 necesita la IA real: sin Claude no se genera el diagnóstico ni aparece "Publicar como microproyecto" (ver el plan B en "Si algo falla"). Hay un video de respaldo de 61 s grabado con la IA real; Carlos lo tiene fuera de Git.

## Antes de presentar

1. Abre una terminal en `entregables/SIPI` con el entorno virtual activo (Python 3.12):
   - **Con IA:** la clave va en `entregables/SIPI/.env` (copia de `.env.example`). Ejecuta `python app.py`.
   - **Sin IA (más seguro si la red es mala):** en PowerShell, `$env:SIPI_IA = "off"` y luego `python app.py`.
2. Abre `http://127.0.0.1:7860/?presentar` en el navegador, en pantalla completa. Usa una **pestaña nueva**: parte con los datos de ejemplo y su propio estado.
3. Pulsa **Mayús + 1** para cargar el estado inicial del paso 1. El contador de créditos debe decir 20 (pyme).
4. Deja abierta en otra pestaña la carpeta con capturas de cada paso (plan B).
5. Una persona habla y otra maneja la pantalla. Nada se escribe en vivo: todo son clics.

## Guion

La barra del modo presentación muestra los 4 pasos. **1 a 4** van a la pantalla del paso sin cambiar el estado, para seguir de corrido. **Mayús + número** carga el estado guardado de ese paso (respaldo). El paso 4 siempre carga el suyo.

| Paso | Tiempo | Pantalla | Clics | Qué se ve |
|---|---|---|---|---|
| 1 | 0:00 – 0:12 | Pyme · Diagnóstico empresarial (hecho antes con el Asistente SIPI y "Confirmar y ver diagnóstico") | "Publicar como microproyecto" → revisar el borrador → "Publicar oferta" | La oferta queda publicada y se abre "Talentos recomendados". Créditos de la pyme: 20 → 15. |
| 2 | 0:12 – 0:32 | Joven · Oportunidades (mazo) | "¿Por qué este %?" → "Marcar como completado" → "Me interesa" | Camila sube de 71 % a 100 % y gana 2 créditos (10 → 12). |
| 3 | 0:32 – 0:45 | Pyme · Talentos recomendados (mazo) | "Sí" → "¡Es un match!" → "Agendar entrevista" | La pyme ve a "Camila R." hasta el match; después, su nombre completo. Se crea la reunión de Zoom (−1 crédito). |
| 4 | 0:45 – 1:00 | Joven · Mi perfil | Abrir la evidencia aprobada | El microproyecto aparece como experiencia "revisado por Dulce Sur". |

Para cambiar de rol sin la barra, usa el selector **Pyme / Joven** de la barra superior.

**De corrido:** si el paso 1 se hizo en vivo, en los pasos 2 y 3 pulsa solo el número (sin Mayús) para no borrar lo que ya pasó. Usa Mayús + número solo si algo salió mal.

## Restablecer

- **En el modo presentación:** pulsa **R** dos veces. Vuelve al paso 1 con el estado inicial y borra el chat.
- **Desde el menú lateral:** "Restablecer demo" y confirma.
- **Todo desde cero:** abre una pestaña nueva. El estado de cada pestaña se guarda en `entregables/SIPI/.sesiones/` (se recupera al recargar); borrar esa carpeta con la app cerrada elimina todas las sesiones.

## Si algo falla

| Problema | Qué hacer |
|---|---|
| La IA tarda o falla | La app espera hasta 15 s y responde con su respaldo (aparece "modo demo"). La demo no se cae. Para no esperar, reinicia con `$env:SIPI_IA = "off"`. |
| Un paso queda en un estado raro | **Mayús + número** del paso carga su estado guardado. |
| Un botón no responde | Pasa al paso siguiente con su número; los estados ya están sembrados. |
| "Te faltan créditos" | Restablece (R dos veces) o carga el paso con Mayús + número. |
| La página se queda en blanco | Recarga (F5): el estado de la pestaña se recupera. |
| El servidor se cae | Vuelve a ejecutar `python app.py` y recarga. El estado se recupera de `.sesiones/`. |
| El diagnóstico no llega (paso 1 sin IA) | En "Mis ofertas", abre el borrador "Catálogo digital en Instagram + planilla de pedidos" con "Revisar borrador" y pulsa "Publicar oferta". Publica el mismo microproyecto y cobra lo mismo. |
| Nada funciona | Muestra el video de respaldo o las capturas de cada paso y sigue con el pitch. |

## Qué no decir

- No decir que la convocatoria de Talento Digital está abierta (cerró el 15-12).
- El "Subsidio al Empleo Joven" ya no existe: es el **SUE**.
- La reunión de Zoom y los créditos son una simulación en el prototipo: si el jurado pregunta, decirlo.
