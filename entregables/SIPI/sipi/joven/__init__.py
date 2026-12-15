"""Portal del joven. Cada clave corresponde a una plantilla de esta carpeta."""

rol = "joven"
menu = {
    "young": ("Mi inicio", "Home"),
    "yprofile": ("Mi perfil", "UserRound"),
    "cv": ("Mi currículum", "FileText"),
    "jobs": ("Oportunidades", "BriefcaseBusiness"),
    "ymatch": ("Mis matches", "Sparkles"),
    "status": ("Mis postulaciones", "CalendarClock"),
    "learn": ("Mejorar habilidades", "GraduationCap"),
    "ychat": ("Asistente SIPI", "MessagesSquare"),
}
from .orientacion import joven_orientacion

acciones = [joven_orientacion]
