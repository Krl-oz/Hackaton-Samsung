"""Contrato de datos compartido de SIPI.

Todo el equipo importa estas clases. Si necesitas un campo nuevo, pídeselo a Carlos
en vez de editar este archivo. Los datos de ejemplo están en ``sipi/datos/semilla.json``.

Convenciones:
- Habilidades como texto: "Canva", "Excel intermedio". El nivel opcional va al final
  (básico, intermedio o avanzado). Ver ``sipi/comun/match.py``.
- Idiomas como ``{"inglés": "intermedio"}``.
- Montos en CLP como enteros.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields
from typing import Any, Literal

TipoOportunidad = Literal["empleo", "practica", "microproyecto"]
Modalidad = Literal["presencial", "hibrido", "remoto"]
FuenteHabilidad = Literal["declarada", "evidencia", "revisada"]
EstadoMicro = Literal["publicado", "match", "en_curso", "entregado", "ajustes", "aprobado"]


class Modelo:
    """Conversión a dict y desde dict, ignorando claves desconocidas."""

    def a_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def desde_dict(cls, datos: dict[str, Any]):
        validos = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in datos.items() if k in validos})


def nombre_publico(nombre: str) -> str:
    partes = nombre.split()
    if not partes:
        return "Perfil anónimo"
    return partes[0] if len(partes) == 1 else f"{partes[0]} {partes[-1][0]}."


@dataclass
class Joven(Modelo):
    id: str
    nombre: str
    area: str = ""
    # Habilidad -> de dónde viene: declarada, con evidencia o revisada por una pyme.
    habilidades: dict[str, FuenteHabilidad] = field(default_factory=dict)
    idiomas: dict[str, str] = field(default_factory=dict)
    experiencia_meses: int | None = None
    proyectos: list[str] = field(default_factory=list)
    modalidades: list[Modalidad] = field(default_factory=list)
    region: str | None = None
    horas_semana: int | None = None
    evidencias: list[str] = field(default_factory=list)  # ids de Evidencia
    visible: bool = False  # El perfil es invisible para las pymes hasta que el joven acepta.
    # Perfil estructurado que la IA sacó de su CV (formación, habilidades, proyectos...).
    # Se guarda el perfil, NUNCA el texto original del CV. match.py no lo lee.
    perfil_cv: dict | None = None
    acepta_recomendaciones: bool = False  # Permiso adicional para aparecer antes de postular.
    # Datos protegidos: se guardan solo para la vista del propio joven.
    # match.py NUNCA los lee.
    edad: int | None = None
    genero: str | None = None
    comuna: str | None = None
    nacionalidad: str | None = None
    discapacidad: str | None = None

    @property
    def nombre_anonimo(self) -> str:
        """Nombre de pila e inicial, para la pyme antes del match."""
        return nombre_publico(self.nombre)


@dataclass
class Pyme(Modelo):
    id: str
    nombre: str
    rubro: str
    region: str
    trabajadores: int | None = None
    ventas_mensuales: int | None = None
    margen: float | None = None  # 0.5 = 50 %
    presupuesto_mensual: int | None = None
    problemas: list[str] = field(default_factory=list)
    digitalizacion: str | None = None


@dataclass
class Oportunidad(Modelo):
    id: str
    pyme_id: str
    tipo: TipoOportunidad
    titulo: str
    descripcion: str = ""
    obligatorias: list[str] = field(default_factory=list)
    deseables: list[str] = field(default_factory=list)
    experiencia_meses: int = 0
    acepta_equivalente: bool = True  # Proyectos y evidencias cuentan como experiencia.
    idiomas: dict[str, str] = field(default_factory=dict)
    modalidad: Modalidad | None = None
    region: str | None = None
    horas_semana: int | None = None
    pago_clp: int | None = None  # Sueldo mensual o pago total del microproyecto.
    plazo_semanas: int | None = None
    entregable: str = ""
    criterios: list[str] = field(default_factory=list)
    # Para la entrevista simulada adaptada (P1). Los llena la pyme al publicar.
    preguntas_pyme: list[str] = field(default_factory=list)  # Hasta 3.
    que_valora: str = ""
    activa: bool = True


@dataclass
class Like(Modelo):
    """Un "sí" o un "paso". ``de`` indica quién decide: "joven" o "pyme"."""
    joven_id: str
    oportunidad_id: str
    de: Literal["joven", "pyme"]
    si: bool


@dataclass
class Match(Modelo):
    id: str
    joven_id: str
    oportunidad_id: str
    entrevista: str | None = None  # Fecha y hora ISO, simulada.
    reunion: dict | None = None  # Videollamada de Zoom SIMULADA: muestra el flujo, no crea nada real.


@dataclass
class Microproyecto(Modelo):
    """Seguimiento de un microproyecto después del match."""
    oportunidad_id: str
    joven_id: str
    estado: EstadoMicro = "match"
    entrega: str = ""
    comentarios: list[str] = field(default_factory=list)
    pago: str = "acordado"  # Nunca "pagado": la demo no procesa pagos.


@dataclass
class Evidencia(Modelo):
    id: str
    joven_id: str
    titulo: str
    habilidades: list[str]
    revisado_por: str  # Nombre de la pyme. No es una certificación oficial.
    oportunidad_id: str | None = None


@dataclass
class Recurso(Modelo):
    id: str
    habilidad: str
    titulo: str
    institucion: str
    enlace: str
    horas: int
    costo: str = "Gratis"
    tarea: str = ""
    revisado: str = ""  # Fecha en que se verificó el enlace.


@dataclass
class Programa(Modelo):
    """Ficha de fondo o subsidio. El catálogo lo mantiene Débora en sipi/fondos/."""
    id: str
    nombre: str
    institucion: str
    tipo: Literal["fondo", "subsidio", "capacitacion", "asesoria"]
    para_quien: str
    enlace: str
    revisado: str  # Fecha de revisión de la ficha.
    estado: Literal["verificado abierto", "cerrado", "consulta condiciones vigentes"] = (
        "consulta condiciones vigentes"
    )
    pasos: list[str] = field(default_factory=list)
    documentos: list[str] = field(default_factory=list)
