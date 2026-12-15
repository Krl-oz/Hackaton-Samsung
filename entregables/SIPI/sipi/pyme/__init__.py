"""Panel de la pyme. Cada clave corresponde a una plantilla HTML de esta carpeta."""

from .asistente import pyme_asistente, pyme_revisiones

from .crecimiento import pyme_panel, pyme_plan, pyme_mejorar

rol = "pyme"
menu = {
    "pyme": ("Inicio", "Home"),
    "chat": ("Asistente SIPI", "MessageCircle"),
    "diagnosis": ("Diagnóstico empresarial", "BarChart3"),
    "plan": ("Plan de crecimiento", "ChartNoAxesCombined"),
    "budget": ("Simulador de contratación", "Wallet"),
    "matches": ("Talentos recomendados", "UsersRound"),
    "offers": ("Mis ofertas", "BriefcaseBusiness"),
    "applications": ("Postulaciones", "CalendarClock"),
    "settings": ("Configuración", "Settings"),
}
acciones = [pyme_asistente, pyme_revisiones, pyme_panel, pyme_plan, pyme_mejorar]
