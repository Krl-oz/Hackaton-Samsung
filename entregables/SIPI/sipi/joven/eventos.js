// Portal del joven: plantilla editable de CV, serialización limpia y revisión con IA.
// Usa delegación sobre el panel persistente y solo actúa en la vista "cv".
const enCv = () => panel.dataset.vista === "cv";
const q = selector => panel.querySelector(selector);
let mejorasActuales = [];

function serializarCV() {
  const campos = [...panel.querySelectorAll("[data-cv-campo]")];
  const bloques = [];
  for (const campo of campos) {
    const valor = campo.value.trim();
    if (valor) bloques.push(`${campo.dataset.cvCampo}\n${valor}`);
  }
  const texto = bloques.join("\n\n");
  const oculto = q("[data-cv-texto]");
  if (oculto) oculto.value = texto;
  const largo = q("[data-cv-largo]");
  if (largo) largo.textContent = `${texto.length} / 6000 caracteres`;
  return texto;
}

function crearElemento(tag, clase, texto) {
  const el = document.createElement(tag);
  if (clase) el.className = clase;
  if (texto !== undefined) el.textContent = texto;
  return el;
}

function actualizarAnillo(puntaje) {
  const cont = q("[data-cv-anillo]");
  if (!cont) return;
  const n = Math.max(0, Math.min(100, Number(puntaje) || 0));
  const color = n >= 90 ? "#46efcd" : n >= 80 ? "#70b6ff" : "#b6a3ff";
  const ring = cont.querySelector(".ring");
  if (ring) {
    ring.style.setProperty("--accent", color);
    const circulo = ring.querySelector("circle:last-child");
    if (circulo) circulo.setAttribute("stroke-dasharray", `${n} 100`);
    const b = ring.querySelector("b");
    if (b) b.innerHTML = `${n}<small>%</small>`;
  }
}

function renderizarResultado(revision, modoDemo) {
  const caja = q("[data-cv-resultado]");
  if (!caja) return;
  caja.hidden = false;
  actualizarAnillo(revision.puntaje);

  const rubrica = q("[data-cv-rubrica]");
  rubrica.replaceChildren();
  const etiquetasRubrica = [
    ["claridad", "Claridad"],
    ["logros", "Logros"],
    ["palabras_clave", "Palabras clave"],
    ["formato", "Formato"],
  ];
  for (const [clave, nombre] of etiquetasRubrica) {
    const item = crearElemento("div", "cvRubricaItem");
    item.append(
      crearElemento("dt", "", nombre),
      crearElemento("dd", "", `${revision.rubrica?.[clave] ?? 0} / 25`),
    );
    rubrica.append(item);
  }

  mejorasActuales = revision.mejoras || [];
  const lista = q("[data-cv-mejoras]");
  lista.replaceChildren();
  mejorasActuales.forEach((m, idx) => {
    const li = crearElemento("li", "cvMejora");
    li.dataset.cvMejoraIdx = String(idx);
    const pie = crearElemento("div", "row split");
    const btn = crearElemento("button", "button ghost", "Aplicar mejora");
    btn.type = "button";
    btn.dataset.cvAplicar = String(idx);
    pie.append(crearElemento("span", "cvMotivo", m.motivo), btn);
    li.append(
      crearElemento("p", "cvAntes", m.antes),
      crearElemento("p", "cvDespues", m.despues),
      pie,
    );
    lista.append(li);
  });
  actualizarConteoAplicadas();

  const perfil = q("[data-cv-perfil]");
  perfil.replaceChildren();
  const p = revision.perfil || {};
  const filas = [
    ["Educación", p.educacion || "—"],
    ["Habilidades", (p.habilidades || []).join(" · ") || "—"],
    ["Idiomas", (p.idiomas || []).join(" · ") || "—"],
    ["Proyectos", (p.proyectos || []).join(" · ") || "—"],
    ["Disponibilidad", p.disponibilidad || "—"],
    ["Modalidad", p.modalidad || "—"],
  ];
  for (const [k, v] of filas) {
    const div = document.createElement("div");
    div.append(crearElemento("dt", "", k), crearElemento("dd", "", v));
    perfil.append(div);
  }

  const modo = q("[data-cv-modo]");
  if (modo) {
    modo.textContent = modoDemo
      ? "Modo demo (sin clave de IA): revisión de ejemplo para Camila."
      : "Revisado con IA. Recuerda: el texto original no se guarda.";
  }
  caja.scrollIntoView({behavior: "smooth", block: "start"});
}

function actualizarConteoAplicadas() {
  const cont = q("[data-cv-aplicadas]");
  if (!cont) return;
  const total = mejorasActuales.length;
  const aplicadas = panel.querySelectorAll(".cvMejora.aplicada").length;
  cont.textContent = total ? `${aplicadas} de ${total} aplicadas` : "";
}

function aplicarMejora(idx) {
  const mejora = mejorasActuales[idx];
  if (!mejora) return;
  const campos = [...panel.querySelectorAll("[data-cv-campo]")];
  let reemplazada = false;
  for (const campo of campos) {
    if (campo.value.includes(mejora.antes)) {
      campo.value = campo.value.replace(mejora.antes, mejora.despues);
      reemplazada = true;
      break;
    }
  }
  if (!reemplazada) {
    const exp = q("#cvExperiencia");
    if (exp) {
      exp.value = exp.value.trim() ? `${exp.value.trim()}\n${mejora.despues}` : mejora.despues;
    }
  }
  serializarCV();
  const li = panel.querySelector(`.cvMejora[data-cv-mejora-idx="${idx}"]`);
  if (li) {
    li.classList.add("aplicada");
    const btn = li.querySelector("[data-cv-aplicar]");
    if (btn) {
      btn.textContent = "Aplicada";
      btn.disabled = true;
    }
  }
  actualizarConteoAplicadas();
  const estado = q("[data-cv-estado]");
  if (estado) estado.textContent = "Mejora aplicada en tu plantilla. Puedes seguir editándola.";
}

async function revisarCV() {
  const consentimiento = q("[data-cv-consentimiento]")?.checked;
  const estado = q("[data-cv-estado]");
  const boton = q("[data-cv-revisar]");
  const texto = serializarCV();
  if (!consentimiento) {
    if (estado) estado.textContent = "Marca la casilla de consentimiento antes de revisar tu CV.";
    return;
  }
  if (boton) boton.disabled = true;
  if (estado) estado.textContent = "Analizando tu CV…";
  const r = await sipi("sipi_revisar_cv", {texto, consentimiento: true});
  if (boton) boton.disabled = !q("[data-cv-consentimiento]")?.checked;
  if (!r.ok) {
    if (estado) estado.textContent = r.error || "No pudimos revisar tu CV. Inténtalo de nuevo.";
    return;
  }
  if (estado) estado.textContent = "Revisión lista. Revisa las mejoras sugeridas abajo.";
  renderizarResultado(r.datos, r.modo_demo);
}

function copiarCV() {
  const texto = serializarCV();
  const estado = q("[data-cv-estado]");
  const oculto = q("[data-cv-texto]");
  if (navigator.clipboard?.writeText) {
    navigator.clipboard.writeText(texto).then(
      () => { if (estado) estado.textContent = "Texto del CV copiado al portapapeles."; },
      () => {
        if (oculto) { oculto.hidden = false; oculto.select(); }
        if (estado) estado.textContent = "No pudimos copiar automáticamente. Usa Ctrl+C.";
      },
    );
  } else if (estado) {
    estado.textContent = "Copia el texto directamente desde las secciones de tu plantilla.";
  }
}

panel.addEventListener("input", event => {
  if (enCv() && event.target.matches("[data-cv-campo]")) serializarCV();
});

panel.addEventListener("change", event => {
  if (!enCv()) return;
  if (event.target.matches("[data-cv-consentimiento]")) {
    const marcado = event.target.checked;
    const btn = q("[data-cv-revisar]");
    if (btn) btn.disabled = !marcado;
    const estado = q("[data-cv-estado]");
    if (estado) {
      estado.textContent = marcado
        ? "Listo para revisar. Haz clic en «Revisar mi CV»."
        : "Marca la casilla de consentimiento para revisar tu CV.";
    }
  }
});

panel.addEventListener("click", event => {
  if (!enCv()) return;
  const boton = event.target.closest("button");
  if (!boton) return;
  if ("cvRevisar" in boton.dataset) revisarCV();
  if ("cvCopiar" in boton.dataset) copiarCV();
  if (boton.dataset.cvAplicar !== undefined) aplicarMejora(Number(boton.dataset.cvAplicar));
});

new MutationObserver(() => {
  if (enCv() && q("[data-cv-campo]")) serializarCV();
}).observe(panel, {childList: true});

// ---------------- Mi perfil: portafolio con la experiencia aprobada ----------------
async function mostrarPortafolio() {
  const lista = q("[data-portafolio-lista]");
  if (!lista) return;
  const r = await sipi("sipi_mis_matches");
  if (!r.ok || panel.dataset.vista !== "yprofile" || !lista.isConnected) return;
  if (!r.portafolio.length) return;
  const entregas = Object.fromEntries(r.matches.filter(m => m.microproyecto)
    .map(m => [m.microproyecto.oportunidad_id, m.microproyecto.entrega]));
  lista.replaceChildren();
  for (const ev of r.portafolio) {
    const item = crearElemento("details", "portafolioItem");
    const resumen = crearElemento("summary");
    resumen.append(crearElemento("strong", "", ev.titulo),
      crearElemento("span", "portafolioSello", `Revisado por ${ev.revisado_por}`));
    const tags = crearElemento("div", "tags");
    for (const h of ev.habilidades) tags.append(crearElemento("span", "", h));
    item.append(resumen, crearElemento("p", "", "Microproyecto pagado. La pyme revisó la entrega y la aprobó."));
    if (entregas[ev.oportunidad_id]) item.append(crearElemento("p", "portafolioEntrega", `Entrega: ${entregas[ev.oportunidad_id]}`));
    item.append(tags, crearElemento("small", "", "Es experiencia revisada por la pyme, no una certificación oficial."));
    lista.append(item);
  }
  const impacto = q("[data-portafolio-impacto]");
  const mejor = r.impacto[0];
  if (impacto && mejor) {
    impacto.replaceChildren(
      crearElemento("small", "", "Tu compatibilidad subió"),
      crearElemento("strong", "", `${mejor.titulo} · ${mejor.pyme}`),
      crearElemento("span", "portafolioAlza", `${mejor.antes} % → ${mejor.ahora} %`));
    impacto.hidden = false;
  }
}

new MutationObserver(() => {
  if (panel.dataset.vista === "yprofile" && q("[data-portafolio]") && !q("[data-portafolio]").dataset.cargado) {
    q("[data-portafolio]").dataset.cargado = "1";
    mostrarPortafolio();
  }
}).observe(panel, {childList: true});
