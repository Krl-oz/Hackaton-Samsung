"""Asistente de pymes. Cada petición contiene únicamente la ficha de la pestaña actual."""

import re
import unicodedata

PREGUNTAS = (
    ("problema", "Prioridad", "¿Qué problema te gustaría resolver en tu negocio?",
     ["Ordenar pedidos", "Vender más", "No sé a quién contratar"]),
    ("rubro", "Rubro", "¿A qué se dedica tu negocio?",
     ["Pastelería artesanal", "Comercio", "Servicios"]),
    ("region", "Región", "¿En qué región de Chile trabajas?",
     ["Metropolitana", "Valparaíso", "Biobío"]),
    ("equipo", "Equipo", "¿Cuántas personas trabajan en tu negocio, incluyéndote?",
     ["1", "3", "5", "10"]),
    ("ventas", "Ventas al mes", "¿Cuánto vendes al mes aproximadamente, en pesos chilenos?",
     ["$0", "$1.000.000", "$3.000.000", "$5.000.000"]),
    ("digital", "Herramientas", "¿Qué herramientas usas para organizar el trabajo?",
     ["Papel y lápiz", "WhatsApp e Instagram", "Planillas", "Sistema de gestión"]),
    ("presupuesto", "Presupuesto mensual", "¿Cuántos pesos puedes destinar al mes a contratar apoyo?",
     ["$0", "$120.000", "$250.000", "$400.000"]),
)
CAMPOS = {clave for clave, *_ in PREGUNTAS}
DULCE_SUR = {
    "problema": "Ordenar pedidos",
    "rubro": "Pastelería artesanal",
    "region": "Metropolitana",
    "equipo": 3,
    "ventas": 3_000_000,
    "digital": "WhatsApp e Instagram",
    "presupuesto": 400_000,
}


def validar(clave, valor):
    if not isinstance(valor, (str, int)) or isinstance(valor, bool):
        raise ValueError("Escribe una respuesta o elige una opción.")
    texto = " ".join(str(valor).split())
    limite = 240 if clave == "problema" else 80
    if not texto or len(texto) > limite:
        raise ValueError(f"Escribe una respuesta de hasta {limite} caracteres.")
    if clave == "equipo":
        if not re.fullmatch(r"[1-9][0-9]{0,5}", texto):
            raise ValueError("Indica el número de personas con un entero mayor que cero.")
        return int(texto)
    if clave in ("ventas", "presupuesto"):
        if not re.fullmatch(r"\$? ?(?:[0-9]+|[0-9]{1,3}(?:\.[0-9]{3})+)(?: CLP)?", texto, re.I):
            raise ValueError("Usa pesos enteros, por ejemplo $400.000. También puedes ingresar 0.")
        monto = int(re.sub(r"[^0-9]", "", texto))
        if monto > 999_999_999_999:
            raise ValueError("Revisa el monto en pesos. Se aceptan hasta 12 dígitos.")
        return monto
    if sum(c.isalpha() for c in texto) < 2:
        raise ValueError("Cuéntame un poco más o elige una de las opciones.")
    return texto


def _normalizar(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower())
                   if not unicodedata.combining(c))


def diagnosticar(ficha):
    """Respaldo local para la demo. Los resultados son propuestas, nunca publicaciones."""
    problema = _normalizar(ficha["problema"])
    herramientas = _normalizar(ficha["digital"])
    if re.search(r"pedido|reserva|encargo|despacho|catalogo", problema):
        prioridad = "Digitalizar pedidos y catálogo"
        canal = "Instagram" if "instagram" in herramientas else "un enlace compartido"
        registro = ("Unifica los campos y revisa los pedidos repetidos."
                    if "planilla" in herramientas or "sistema" in herramientas
                    else "Registra cada pedido con fecha de retiro, monto y estado en una planilla.")
        acciones = [
            ("Organizar los pedidos", registro, "Técnico/a en administración con Excel"),
            ("Preparar el catálogo", f"Reúne precios y fotos para compartir por {canal}.",
             "Asistente de marketing digital con Canva"),
        ]
        proyecto = f"Catálogo digital en {canal} + planilla de pedidos"
    elif re.search(r"venta|vender|cliente|redes|publicidad|promocion|marketing", problema):
        prioridad = "Convertir consultas en ventas"
        acciones = [
            ("Preparar una vitrina digital", "Elige tres productos o servicios y muestra cómo pedirlos.",
             "Asistente de contenido digital"),
            ("Medir consultas", "Registra la fuente de cada consulta y cuáles terminan en venta.",
             "Asistente comercial con manejo de planillas"),
        ]
        proyecto = "Vitrina digital y registro de consultas"
    elif re.search(r"contrat|personal|equipo|trabajador|ayudante", problema):
        prioridad = "Definir a quién sumar al equipo"
        acciones = [
            ("Identificar tareas delegables", "Anota las tareas repetitivas y el tiempo semanal que ocupan.",
             "Técnico/a en administración"),
            ("Acotar el primer encargo", "Elige una tarea y define un resultado concreto que puedas revisar.",
             "Asistente de operaciones"),
        ]
        proyecto = "Mapa de tareas y propuesta de apoyo semanal"
    elif re.search(r"inventario|stock|bodega|insumo", problema):
        prioridad = "Mejorar el control de inventario"
        acciones = [
            ("Registrar entradas y salidas", "Crea una ficha por producto y marca los que necesitan reposición.",
             "Asistente de logística con Excel"),
        ]
        proyecto = "Planilla de inventario con alertas de reposición"
    else:
        prioridad = "Delimitar un primer proyecto"
        acciones = [
            ("Documentar el problema", "Describe un caso reciente, los pasos y dónde se perdió tiempo.",
             "Asistente de procesos"),
            ("Probar una mejora", "Elige un cambio pequeño y compara el tiempo antes y después.",
             "Técnico/a en administración"),
        ]
        proyecto = "Registro del proceso y prueba de una mejora"

    presupuesto = ficha["presupuesto"]
    if presupuesto == 0:
        siguiente = "Antes de ofrecer trabajo, define cómo financiar un encargo pagado."
    elif presupuesto < 120_000:
        siguiente = "Acota el entregable y acuerda un pago positivo que puedas financiar."
    else:
        siguiente = "Revisa el alcance y acuerda el pago con la persona antes de comenzar."
    return {
        "prioridad": prioridad,
        "acciones": [
            {"titulo": titulo, "detalle": detalle, "perfil": perfil}
            for titulo, detalle, perfil in acciones
        ],
        "proyecto": proyecto,
        "siguiente": siguiente,
        "ejemplo": ficha == DULCE_SUR,
    }


def pyme_asistente(solicitud):
    """Valida la ficha y genera el diagnóstico solo después de la confirmación."""
    if not isinstance(solicitud, dict):
        return {"error": "No se pudo leer la solicitud."}
    recibidas = solicitud.get("respuestas", {})
    if not isinstance(recibidas, dict) or not recibidas.keys() <= CAMPOS:
        return {"error": "La ficha contiene datos desconocidos."}
    ficha = DULCE_SUR.copy() if solicitud.get("ejemplo") is True else {}
    for clave, valor in recibidas.items():
        try:
            ficha[clave] = validar(clave, valor)
        except ValueError as error:
            return {"error": str(error), "campo": clave}

    faltante = next((k for k, *_ in PREGUNTAS if k not in ficha), None)
    confirmar = solicitud.get("confirmar") is True
    if confirmar and faltante:
        return {"error": "Completa la ficha antes de confirmar.", "campo": faltante}
    return {
        "campos": [
            {"id": k, "nombre": nombre, "pregunta": pregunta, "opciones": opciones}
            for k, nombre, pregunta, opciones in PREGUNTAS
        ],
        "respuestas": ficha,
        "faltante": faltante,
        "resultado": diagnosticar(ficha) if confirmar else None,
    }
