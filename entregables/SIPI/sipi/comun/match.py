"""Motor de compatibilidad de SIPI: ``compute_match(perfil, oportunidad)``.

Función pura, sin IA, instantánea. El porcentaje mide compatibilidad con los criterios
publicados, no la probabilidad de contratación.

Equidad: solo lee habilidades, idiomas, experiencia, proyectos, evidencias, modalidad,
región y horas. Nunca lee nombre, edad, género, comuna, nacionalidad ni discapacidad.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

from .modelos import Evidencia, Joven, Oportunidad

PESOS = {
    "obligatorias": 40,
    "deseables": 10,
    "experiencia": 20,
    "idioma": 10,
    "modalidad": 10,
    "horario": 10,
}

NIVELES = {"basico": 1, "intermedio": 2, "avanzado": 3, "nativo": 4}

# Experiencia equivalente cuando la oportunidad la acepta.
VALOR_EVIDENCIA_REVISADA = 0.5
VALOR_PROYECTO = 0.25


def _normal(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return " ".join(sin_tildes.lower().split())


def separar(habilidad: str) -> tuple[str, int]:
    """'Excel intermedio' -> ('excel', 2). Sin nivel explícito, el nivel es 1."""
    palabras = _normal(habilidad).split()
    if len(palabras) > 1 and palabras[-1] in NIVELES:
        return " ".join(palabras[:-1]), NIVELES[palabras[-1]]
    return " ".join(palabras), 1


def _competencia(texto: str) -> tuple[str, int]:
    """Unifica nombres y niveles sin equiparar herramientas específicas entre sí."""
    original = _normal(texto)
    t = re.sub(r"[(),.;:]", " ", original)
    t = re.sub(r"\b(basic|intermedi|avanzad)[oa]s?\b", r"\1o", t)
    nivel = max((NIVELES.get(p, 1) for p in t.split()), default=1)
    t = re.sub(r"\b(basico|intermedio|avanzado|nivel)\b", "", t)
    t = " ".join(t.split())
    t = re.sub(r"^(?:conocimientos?|manejo|uso|dominio|experiencia|saber usar|saber manejar) "
               r"(?:(?:de|del|en|con) )?(?:(?:una?|las?) )?", "", t)
    if re.fullmatch(r"(?:planillas?|hojas?) (?:de )?calculo|planillas?|(?:excel (?:o|/) (?:google )?sheets|(?:google )?sheets (?:o|/) excel)", t):
        return "planilla", nivel
    alias = {"microsoft excel":"excel", "ms excel":"excel", "fotografia de producto":"fotografia de productos",
             "fotos de productos":"fotografia de productos", "servicio al cliente":"atencion al cliente",
             "atencion de clientes":"atencion al cliente", "atencion a clientes":"atencion al cliente",
             "edicion de videos":"edicion de video", "analisis de datos":"analisis de datos"}
    return alias.get(t, t or original), nivel


def tiene(habilidades, requisito: str) -> bool:
    nombre, nivel = _competencia(requisito)
    permitidas = {"excel", "google sheets", "planilla", "libreoffice calc"} if nombre == "planilla" else {nombre}
    return any(n in permitidas and v >= nivel for n, v in map(_competencia, habilidades))


@dataclass
class Resultado:
    puntaje: int | None  # None = información insuficiente. Nunca 100 por defecto.
    dimensiones: dict[str, dict] = field(default_factory=dict)
    cumplidos: list[str] = field(default_factory=list)
    faltantes: list[str] = field(default_factory=list)
    desconocidos: list[str] = field(default_factory=list)

    @property
    def suficiente(self) -> bool:
        return self.puntaje is not None

    @property
    def brecha_principal(self) -> str | None:
        return self.faltantes[0] if self.faltantes else None

    @property
    def resumen(self) -> str:
        if not self.suficiente:
            return "Información insuficiente para calcular la compatibilidad."
        total = len(self.cumplidos) + len(self.faltantes)
        texto = f"Cumples {len(self.cumplidos)} de {total} requisitos"
        if self.faltantes:
            texto += f"; te falta {self.faltantes[0]}"
        return texto + "."

    def a_dict(self) -> dict:
        return {
            "puntaje": self.puntaje, "suficiente": self.suficiente, "resumen": self.resumen,
            "brecha_principal": self.brecha_principal, "dimensiones": self.dimensiones,
            "cumplidos": self.cumplidos, "faltantes": self.faltantes,
            "desconocidos": self.desconocidos,
        }


def compute_match(perfil: Joven, oportunidad: Oportunidad,
                  evidencias: list[Evidencia] | None = None,
                  pesos: dict[str, float] | None = None) -> Resultado:
    """Calcula la compatibilidad. ``evidencias`` son las del portafolio del joven."""
    pesos = pesos or PESOS
    r = Resultado(puntaje=None)
    valores: dict[str, float] = {}
    habilidades = list(perfil.habilidades)

    def habilidades_en(nombre_dim: str, requisitos: list[str]):
        if not requisitos:
            return
        ok = [h for h in requisitos if tiene(habilidades, h)]
        valores[nombre_dim] = len(ok) / len(requisitos)
        r.cumplidos += ok
        r.faltantes += [h for h in requisitos if h not in ok]

    # Las obligatorias van primero para que la brecha principal sea una obligatoria.
    habilidades_en("obligatorias", oportunidad.obligatorias)

    # Experiencia o evidencia equivalente.
    if oportunidad.experiencia_meses > 0:
        etiqueta = f"{oportunidad.experiencia_meses} meses de experiencia"
        if perfil.experiencia_meses is None and not oportunidad.acepta_equivalente:
            r.desconocidos.append(etiqueta)
        else:
            valor = min(1.0, (perfil.experiencia_meses or 0) / oportunidad.experiencia_meses)
            if oportunidad.acepta_equivalente:
                pertinentes = {separar(h)[0] for h in oportunidad.obligatorias + oportunidad.deseables}
                equivalente = sum(
                    VALOR_EVIDENCIA_REVISADA for e in (evidencias or [])
                    if e.joven_id == perfil.id and pertinentes & {separar(h)[0] for h in e.habilidades}
                ) + VALOR_PROYECTO * min(2, len(perfil.proyectos))
                valor = max(valor, min(1.0, equivalente))
            valores["experiencia"] = valor
            (r.cumplidos if valor >= 1 else r.faltantes).append(etiqueta)

    # Idiomas: sin requisito no penaliza.
    if oportunidad.idiomas:
        cumplidos_idioma = 0
        for idioma, minimo in oportunidad.idiomas.items():
            etiqueta = f"{idioma} {minimo}"
            nivel = {_normal(k): v for k, v in perfil.idiomas.items()}.get(_normal(idioma))
            if nivel is None and not perfil.idiomas:
                r.desconocidos.append(etiqueta)
                continue
            if nivel and NIVELES.get(_normal(nivel), 0) >= NIVELES.get(_normal(minimo), 1):
                cumplidos_idioma += 1
                r.cumplidos.append(etiqueta)
            else:
                r.faltantes.append(etiqueta)
        evaluados = len(oportunidad.idiomas) - sum(
            1 for i, m in oportunidad.idiomas.items() if f"{i} {m}" in r.desconocidos)
        if evaluados:
            valores["idioma"] = cumplidos_idioma / evaluados

    # Modalidad y ubicación (región, nunca comuna).
    if oportunidad.modalidad:
        etiqueta = {"presencial": "Modalidad presencial", "hibrido": "Modalidad híbrida",
                    "remoto": "Modalidad remota"}[oportunidad.modalidad]
        if not perfil.modalidades:
            r.desconocidos.append(etiqueta)
        else:
            acepta = oportunidad.modalidad in perfil.modalidades
            misma_region = (oportunidad.modalidad == "remoto" or not oportunidad.region
                            or perfil.region is None or perfil.region == oportunidad.region)
            valores["modalidad"] = 0.0 if not acepta else 1.0 if misma_region else 0.5
            if acepta and not misma_region:
                etiqueta += f" en {oportunidad.region}"
            (r.cumplidos if valores["modalidad"] >= 1 else r.faltantes).append(etiqueta)

    # Disponibilidad horaria.
    if oportunidad.horas_semana:
        etiqueta = f"{oportunidad.horas_semana} horas a la semana"
        if perfil.horas_semana is None:
            r.desconocidos.append(etiqueta)
        else:
            valores["horario"] = min(1.0, perfil.horas_semana / oportunidad.horas_semana)
            (r.cumplidos if valores["horario"] >= 1 else r.faltantes).append(etiqueta)

    # Las deseables al final: suman, pero no son la brecha principal.
    habilidades_en("deseables", oportunidad.deseables)

    total = sum(pesos[d] for d in valores)
    if not total:
        return r
    for d, v in valores.items():
        r.dimensiones[d] = {"peso": pesos[d], "valor": round(v, 3),
                            "aporte": round(100 * pesos[d] * v / total, 1)}
    r.puntaje = round(100 * sum(pesos[d] * v for d, v in valores.items()) / total)
    return r


computeMatch = compute_match  # Alias con el nombre del plan de trabajo.
