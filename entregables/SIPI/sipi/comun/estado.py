"""Estado de la demo: likes, match mutuo, microproyectos y portafolio.

Uso con Gradio: guarda un ``Estado`` en ``gr.State(nuevo_estado())``. Gradio entrega una
copia por sesión, así que lo que hace la pyme se ve en el joven dentro de la misma
pestaña, sin mezclar sesiones. Los ejemplos iniciales (``semilla.json``) nunca se
modifican: cada sesión trabaja sobre su copia.

Reglas de privacidad: la pyme ve candidatos anonimizados hasta el match mutuo, solo ve
a jóvenes que dijeron "Me interesa" y que tienen el perfil visible. El chatbot nunca
llama a ``decidir``: el "sí" siempre lo da una persona.
"""

from __future__ import annotations

import hashlib
import json
import logging
from datetime import datetime
from dataclasses import dataclass, field
from pathlib import Path

from .match import Resultado, compute_match, separar
from .modelos import (Evidencia, Joven, Like, Match, Microproyecto, Oportunidad, Pyme,
                      Recurso)

SEMILLA = Path(__file__).resolve().parent.parent / "datos" / "semilla.json"
VERSION = 1
log = logging.getLogger(__name__)

# ---------- Modelo de créditos (guion del pitch, "Modelo de créditos") ----------
# Sin cobros reales: el prototipo solo muestra el contador. Valores de referencia del piloto.
CREDITOS_INICIALES = {"joven": 10, "pyme": 20}  # Joven: gratis. Pyme: paquete Inicio.
GANA_CURSO = 2
GANA_MICROPROYECTO = 5
# concepto: (rol que paga, créditos, cómo se nombra en los mensajes)
COSTOS = {
    "revisar_cv": ("joven", 1, "El análisis de CV con IA"),
    "cv_para_oferta": ("joven", 2, "El CV adaptado a un cargo"),
    "entrevista": ("joven", 3, "La entrevista simulada"),
    "diagnostico": ("pyme", 3, "El diagnóstico con IA"),
    "publicar": ("pyme", 5, "Publicar un proyecto"),
    "borrador_fondos": ("pyme", 3, "El borrador de postulación a fondos"),
    "reunion": ("pyme", 1, "La reunión por Zoom"),
}

# Transiciones permitidas del microproyecto. "publicado" vive en la oportunidad.
TRANSICIONES = {
    "match": {"en_curso"},
    "en_curso": {"entregado"},
    "entregado": {"ajustes", "aprobado"},
    "ajustes": {"entregado"},
    "aprobado": set(),
}


class ErrorDemo(ValueError):
    """Acción no permitida. El mensaje se puede mostrar al usuario en un toast."""


@dataclass
class Estado:
    pymes: dict[str, Pyme] = field(default_factory=dict)
    oportunidades: dict[str, Oportunidad] = field(default_factory=dict)
    jovenes: dict[str, Joven] = field(default_factory=dict)
    recursos: list[Recurso] = field(default_factory=list)
    likes: list[Like] = field(default_factory=list)
    matches: dict[str, Match] = field(default_factory=dict)
    microproyectos: dict[str, Microproyecto] = field(default_factory=dict)  # clave: match id
    evidencias: dict[str, Evidencia] = field(default_factory=dict)
    creditos: dict[str, int] = field(default_factory=lambda: dict(CREDITOS_INICIALES))

    # ---------- Persistencia ----------

    def a_dict(self) -> dict:
        def lista(d):
            return [x.a_dict() for x in (d.values() if isinstance(d, dict) else d)]
        return {
            "version": VERSION, "pymes": lista(self.pymes),
            "oportunidades": lista(self.oportunidades), "jovenes": lista(self.jovenes),
            "recursos": lista(self.recursos), "likes": lista(self.likes),
            "matches": lista(self.matches), "microproyectos": lista(self.microproyectos),
            "evidencias": lista(self.evidencias), "creditos": dict(self.creditos),
        }

    @classmethod
    def desde_dict(cls, datos: dict) -> "Estado":
        if datos.get("version") != VERSION:
            raise ValueError(f"Versión de datos no compatible: {datos.get('version')}")
        e = cls()
        e.pymes = {p["id"]: Pyme.desde_dict(p) for p in datos.get("pymes", [])}
        e.oportunidades = {o["id"]: Oportunidad.desde_dict(o) for o in datos.get("oportunidades", [])}
        e.jovenes = {j["id"]: Joven.desde_dict(j) for j in datos.get("jovenes", [])}
        e.recursos = [Recurso.desde_dict(r) for r in datos.get("recursos", [])]
        e.likes = [Like.desde_dict(x) for x in datos.get("likes", [])]
        e.matches = {m["id"]: Match.desde_dict(m) for m in datos.get("matches", [])}
        e.microproyectos = {
            f"{m['joven_id']}:{m['oportunidad_id']}": Microproyecto.desde_dict(m)
            for m in datos.get("microproyectos", [])
        }
        e.evidencias = {x["id"]: Evidencia.desde_dict(x) for x in datos.get("evidencias", [])}
        e.creditos = {**CREDITOS_INICIALES, **{k: int(v) for k, v in datos.get("creditos", {}).items()
                                               if k in CREDITOS_INICIALES}}
        return e

    # ---------- Créditos ----------

    def puede_gastar(self, concepto: str) -> None:
        """Lanza ErrorDemo si no alcanza. Nunca pide datos de pago."""
        rol, costo, nombre = COSTOS[concepto]
        saldo = self.creditos[rol]
        if saldo >= costo:
            return
        como = (f"Ganas {GANA_CURSO} por cada curso completado y {GANA_MICROPROYECTO} por cada "
                "microproyecto aprobado." if rol == "joven"
                else "Los paquetes para pymes parten en $9.990 (20 créditos).")
        raise ErrorDemo(f"Te faltan créditos: {nombre.lower()} usa {costo} y te quedan {saldo}. {como}")

    def gastar(self, concepto: str) -> dict:
        self.puede_gastar(concepto)
        rol, costo, _ = COSTOS[concepto]
        self.creditos[rol] -= costo
        return {"rol": rol, "creditos": costo, "concepto": concepto}

    def ganar(self, rol: str, cantidad: int) -> None:
        self.creditos[rol] += cantidad

    def guardar(self, ruta: Path) -> None:
        """Escritura atómica: primero a un temporal y luego se reemplaza."""
        ruta = Path(ruta)
        tmp = ruta.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.a_dict(), ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(ruta)

    # ---------- Match ----------

    def evidencias_de(self, joven_id: str) -> list[Evidencia]:
        return [e for e in self.evidencias.values() if e.joven_id == joven_id]

    def match_de(self, joven_id: str, oportunidad_id: str) -> Resultado:
        return compute_match(self.jovenes[joven_id], self.oportunidades[oportunidad_id],
                             self.evidencias_de(joven_id))

    def _like(self, joven_id: str, oportunidad_id: str, de: str) -> Like | None:
        for like in reversed(self.likes):
            if (like.joven_id, like.oportunidad_id, like.de) == (joven_id, oportunidad_id, de):
                return like
        return None

    def mazo_joven(self, joven_id: str) -> list[dict]:
        """Oportunidades activas sin decidir, de mayor a menor compatibilidad."""
        tarjetas = []
        for o in self.oportunidades.values():
            if not o.activa or self._like(joven_id, o.id, "joven"):
                continue
            r = self.match_de(joven_id, o.id)
            tarjetas.append({
                "oportunidad": o.a_dict(), "pyme": self.pymes[o.pyme_id].nombre,
                "match": r.a_dict(), "razones": r.cumplidos[:3],
                "brecha": r.brecha_principal,
            })
        return sorted(tarjetas, key=lambda t: -(t["match"]["puntaje"] or -1))

    def mazo_pyme(self, oportunidad_id: str) -> list[dict]:
        """Candidatos que dijeron "Me interesa", anonimizados hasta el match."""
        if not self.oportunidades[oportunidad_id].activa:
            return []
        tarjetas = []
        for like in self.likes:
            if like.oportunidad_id != oportunidad_id or like.de != "joven" or not like.si:
                continue
            j = self.jovenes[like.joven_id]
            if not j.visible or self._like(j.id, oportunidad_id, "pyme"):
                continue
            r = self.match_de(j.id, oportunidad_id)
            tarjetas.append({
                "joven_id": j.id, "nombre": j.nombre_anonimo, "area": j.area,
                "match": r.a_dict(), "brechas": r.faltantes,
                "habilidades": j.habilidades, "proyectos": j.proyectos,
                "evidencias": [e.a_dict() for e in self.evidencias_de(j.id)],
            })
        return sorted(tarjetas, key=lambda t: -(t["match"]["puntaje"] or -1))

    def decidir(self, joven_id: str, oportunidad_id: str, de: str, si: bool) -> Match | None:
        """Registra "Me interesa"/"Paso" (joven) o "Sí"/"No" (pyme).

        Devuelve el ``Match`` si con esta decisión ambos dijeron que sí.
        """
        if joven_id not in self.jovenes or oportunidad_id not in self.oportunidades:
            raise ErrorDemo("La persona o la oportunidad no existe.")
        if de not in ("joven", "pyme"):
            raise ErrorDemo("Solo deciden el joven o la pyme.")
        if not self.oportunidades[oportunidad_id].activa:
            raise ErrorDemo("Esta oportunidad aún no está publicada.")
        if de == "pyme":
            self.validar_candidato(joven_id, oportunidad_id)
        self.likes = [x for x in self.likes
                      if (x.joven_id, x.oportunidad_id, x.de) != (joven_id, oportunidad_id, de)]
        self.likes.append(Like(joven_id, oportunidad_id, de, si))
        otro = self._like(joven_id, oportunidad_id, "pyme" if de == "joven" else "joven")
        if not (si and otro and otro.si):
            return None
        mid = f"{joven_id}:{oportunidad_id}"
        if mid not in self.matches:
            self.matches[mid] = Match(mid, joven_id, oportunidad_id)
            if self.oportunidades[oportunidad_id].tipo == "microproyecto":
                self.microproyectos[mid] = Microproyecto(oportunidad_id, joven_id)
        return self.matches[mid]

    def validar_candidato(self, joven_id: str, oportunidad_id: str) -> None:
        interes = self._like(joven_id, oportunidad_id, "joven")
        if not (interes and interes.si and self.jovenes[joven_id].visible
                and self.oportunidades[oportunidad_id].activa):
            raise ErrorDemo("La pyme solo puede responder a quien mostró interés y tiene el perfil visible.")

    def ficha_match(self, match_id: str) -> dict:
        """Datos desbloqueados después del match: nombre completo incluido."""
        m = self.matches[match_id]
        o = self.oportunidades[m.oportunidad_id]
        return {"match": m.a_dict(), "nombre": self.jovenes[m.joven_id].nombre,
                "oportunidad": o.titulo, "pyme": self.pymes[o.pyme_id].nombre,
                "microproyecto": (self.microproyectos[match_id].a_dict()
                                  if match_id in self.microproyectos else None)}

    def matches_de_joven(self, joven_id: str) -> list[dict]:
        return [self.ficha_match(m.id) for m in self.matches.values() if m.joven_id == joven_id]

    def agendar_entrevista(self, match_id: str, fecha_hora: str) -> Match:
        """Agenda la entrevista y "crea" su reunión de Zoom.

        Todo es SIMULADO, como pide el prompt: no se llama a Zoom, no se crea ninguna
        reunión real y no se envían correos. Sirve para mostrar el flujo en la demo.
        """
        if match_id not in self.matches:
            raise ErrorDemo("Solo se puede agendar una entrevista después del match.")
        try:
            if not isinstance(fecha_hora, str) or ":" not in fecha_hora:
                raise ValueError
            datetime.fromisoformat(str(fecha_hora))
        except ValueError:
            raise ErrorDemo("Elige una fecha y hora válidas para la entrevista.") from None
        m = self.matches[match_id]
        pyme = self.pymes[self.oportunidades[m.oportunidad_id].pyme_id]
        # Id con formato de Zoom, siempre el mismo para un match (ficticio).
        numero = str(int(hashlib.sha256(match_id.encode()).hexdigest(), 16))[:11]
        m.entrevista = fecha_hora
        # Título sin el nombre del joven: solo la pyme (mínimo de datos).
        m.reunion = {"plataforma": "Zoom", "simulada": True, "titulo": f"Entrevista SIPI · {pyme.nombre}",
                     "id": f"{numero[:3]} {numero[3:7]} {numero[7:]}", "inicio": fecha_hora,
                     "duracion_min": 30}
        return m

    # ---------- Microproyectos ----------

    def publicar(self, oportunidad: Oportunidad) -> Oportunidad:
        if oportunidad.pyme_id not in self.pymes:
            raise ErrorDemo("La pyme no existe.")
        if oportunidad.tipo not in ("empleo", "practica", "microproyecto") or not oportunidad.titulo.strip():
            raise ErrorDemo("Indica el tipo y título de la oportunidad.")
        if oportunidad.modalidad not in (None, "presencial", "hibrido", "remoto"):
            raise ErrorDemo("Elige una modalidad válida.")
        if (oportunidad.horas_semana is not None and oportunidad.horas_semana <= 0
                or oportunidad.experiencia_meses < 0):
            raise ErrorDemo("Revisa las horas semanales y los meses de experiencia.")
        for lista in (oportunidad.obligatorias, oportunidad.deseables, oportunidad.criterios,
                      oportunidad.preguntas_pyme):
            if not isinstance(lista, list) or any(not isinstance(h, str) or not h.strip() for h in lista):
                raise ErrorDemo("Envía los requisitos, criterios y preguntas como listas de texto.")
        if not isinstance(oportunidad.idiomas, dict) or not all(
                isinstance(nivel, str) for nivel in oportunidad.idiomas.values()):
            raise ErrorDemo("Indica el nivel de cada idioma.")
        previa = self.oportunidades.get(oportunidad.id)
        # Un borrador (activa=False) de la misma pyme se puede publicar con su mismo id.
        if previa and (previa.activa or previa.pyme_id != oportunidad.pyme_id):
            raise ErrorDemo("Ya existe una oportunidad con ese identificador.")
        if oportunidad.tipo == "microproyecto":
            if not oportunidad.pago_clp or oportunidad.pago_clp <= 0:
                raise ErrorDemo("Un microproyecto debe tener un pago mayor a cero.")
            if not 1 <= (oportunidad.plazo_semanas or 0) <= 4:
                raise ErrorDemo("Un microproyecto dura entre 1 y 4 semanas.")
            if not oportunidad.entregable.strip():
                raise ErrorDemo("Describe el entregable del microproyecto.")
        if len(oportunidad.preguntas_pyme) > 3:
            raise ErrorDemo("Puedes agregar hasta 3 preguntas propias.")
        self.oportunidades[oportunidad.id] = oportunidad
        return oportunidad

    def _mover(self, match_id: str, nuevo: str) -> Microproyecto:
        mp = self.microproyectos.get(match_id)
        if not mp:
            raise ErrorDemo("Este match no tiene un microproyecto.")
        if nuevo not in TRANSICIONES[mp.estado]:
            raise ErrorDemo(f"No se puede pasar de «{mp.estado}» a «{nuevo}».")
        mp.estado = nuevo
        return mp

    def iniciar(self, match_id: str) -> Microproyecto:
        return self._mover(match_id, "en_curso")

    def entregar(self, match_id: str, entrega: str) -> Microproyecto:
        if not entrega.strip():
            raise ErrorDemo("Agrega un enlace o un texto con tu entrega.")
        mp = self._mover(match_id, "entregado")
        mp.entrega = entrega.strip()
        return mp

    def pedir_ajustes(self, match_id: str, comentario: str) -> Microproyecto:
        if not comentario.strip():
            raise ErrorDemo("Explica qué ajustes necesitas.")
        mp = self._mover(match_id, "ajustes")
        mp.comentarios.append(comentario.strip())
        return mp

    def aprobar(self, match_id: str) -> Evidencia:
        """Aprueba y crea la evidencia "revisado por [pyme]" en el portafolio."""
        mp = self._mover(match_id, "aprobado")
        self.ganar("joven", GANA_MICROPROYECTO)
        o = self.oportunidades[mp.oportunidad_id]
        joven = self.jovenes[mp.joven_id]
        habilidades = o.obligatorias + o.deseables
        ev = Evidencia(id=f"ev-{match_id}", joven_id=joven.id, titulo=o.titulo,
                       habilidades=habilidades, revisado_por=self.pymes[o.pyme_id].nombre,
                       oportunidad_id=o.id)
        self.evidencias[ev.id] = ev
        if ev.id not in joven.evidencias:
            joven.evidencias.append(ev.id)
        for h in habilidades:
            if h in joven.habilidades:
                joven.habilidades[h] = "revisada"
        return ev

    # ---------- Joven ----------

    def recursos_para(self, habilidad: str) -> list[Recurso]:
        nombre = separar(habilidad)[0]
        return [r for r in self.recursos if separar(r.habilidad)[0] == nombre]

    def completar_curso(self, joven_id: str, habilidad: str) -> Joven:
        """Agrega la habilidad como "declarada". El match se recalcula al consultarlo."""
        joven = self.jovenes[joven_id]
        curso = next((r for r in self.recursos if separar(r.habilidad) == separar(habilidad)), None)
        if curso is None:
            raise ErrorDemo("Elige un curso del catálogo de SIPI.")
        if not any(separar(h) == separar(curso.habilidad) for h in joven.habilidades):
            joven.habilidades[curso.habilidad] = "declarada"
            self.ganar("joven", GANA_CURSO)
        return joven

    def cambiar_visibilidad(self, joven_id: str, visible: bool, consentimiento: bool = False) -> None:
        """El perfil es invisible por defecto. Hacerlo visible exige consentimiento explícito;
        ocultarlo no. Las pymes solo ven perfiles visibles, y anonimizados hasta el match."""
        joven = self.jovenes[joven_id]
        if visible and not consentimiento:
            raise ErrorDemo("Para mostrar tu perfil a las pymes necesitamos tu autorización.")
        joven.visible = bool(visible)

    def eliminar_datos(self, joven_id: str) -> None:
        """Botón "Eliminar mis datos": borra el perfil, sus likes, matches y evidencias."""
        self.jovenes.pop(joven_id, None)
        self.likes = [x for x in self.likes if x.joven_id != joven_id]
        for mid in [m for m, x in self.matches.items() if x.joven_id == joven_id]:
            self.matches.pop(mid)
            self.microproyectos.pop(mid, None)
        self.evidencias = {k: v for k, v in self.evidencias.items() if v.joven_id != joven_id}


def nuevo_estado(ruta: Path | None = None) -> Estado:
    """Estado inicial. Si ``ruta`` existe y es válida se recupera; si falla, semilla."""
    if ruta and Path(ruta).is_file():
        try:
            return Estado.desde_dict(json.loads(Path(ruta).read_text(encoding="utf-8")))
        except (ValueError, KeyError, TypeError, AttributeError, OSError) as error:
            log.warning("No se pudo recuperar %s (%s). Se usa la semilla.", ruta, error)
    return Estado.desde_dict(json.loads(SEMILLA.read_text(encoding="utf-8")))


def estado_avanzado() -> Estado:
    """Respaldo del paso 7 del guion: Camila ya entregó el microproyecto de Dulce Sur."""
    e = nuevo_estado()
    e.completar_curso("camila", "Excel intermedio")
    e.decidir("camila", "ds-catalogo", "joven", True)
    m = e.decidir("camila", "ds-catalogo", "pyme", True)
    e.agendar_entrevista(m.id, "2026-12-18T10:30")
    e.iniciar(m.id)
    e.entregar(m.id, "Catálogo en Instagram y planilla de pedidos compartida (ejemplo ficticio).")
    # La pyme ya usó el diagnóstico, publicó y agendó la reunión.
    e.creditos["pyme"] -= sum(COSTOS[c][1] for c in ("diagnostico", "publicar", "reunion"))
    return e


PASOS_DEMO = 4


def estado_paso(paso: int) -> Estado:
    """Estado sembrado al inicio de cada paso de la demo de 1 minuto (modo presentación).

    1. Dulce Sur con el microproyecto en borrador, listo para «Publicar como microproyecto».
    2. Publicado: Camila lo ve con 71 % y la brecha «Excel intermedio».
    3. Camila completó el curso y dijo «Me interesa»: Dulce Sur la ve en su mazo.
    4. Dos semanas después: la pyme aprobó la entrega y la evidencia está en el portafolio.
    """
    # Desde el paso 2 la pyme ya usó el diagnóstico y publicó: sus créditos lo reflejan.
    if paso == 1:
        e = nuevo_estado()
        e.oportunidades["ds-catalogo"].activa = False
        return e
    if paso == 2:
        e = nuevo_estado()
    elif paso == 3:
        e = nuevo_estado()
        e.completar_curso("camila", "Excel intermedio")
        e.decidir("camila", "ds-catalogo", "joven", True)
    elif paso == 4:
        e = estado_avanzado()
        e.aprobar("camila:ds-catalogo")
    else:
        raise ErrorDemo(f"La demo tiene {PASOS_DEMO} pasos.")
    if paso != 4:  # estado_avanzado ya descuenta lo de la pyme.
        e.creditos["pyme"] -= COSTOS["diagnostico"][1] + COSTOS["publicar"][1]
    return e
