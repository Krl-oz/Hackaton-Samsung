// Entrevista simulada: el joven dice «Me interesa» y practica la entrevista de esa pyme.
// Usa sipi_entrevistas_joven (lista), sipi_preguntas_entrevista (3 créditos) y sipi_retro_entrevista.
const enEntrevista = () => panel.dataset.vista === "entrevista";
const qe = selector => panel.querySelector(selector);
let entrevistaPendiente = null;  // Título de la oportunidad elegida desde el mazo.
const practica = {oportunidad: null, preguntas: [], indice: 0, puntajes: []};

// 1. Después de «Me interesa» en el mazo del joven, invitar a practicar.
function invitarEntrevista(mazo) {
  const carta = mazo.querySelector("[data-mazo-pila]")?.lastElementChild;
  const titulo = carta?.querySelector("h3")?.textContent;
  const pyme = carta?.querySelector("h3 + small")?.textContent || "la pyme";
  if (!titulo) return;
  mazo.parentElement.querySelector(".entrevistaInvita")?.remove();
  const caja = document.createElement("section");
  caja.className = "card box entrevistaInvita";
  const texto = document.createElement("p");
  texto.textContent = `Te interesa «${titulo}». Prepárate para tu entrevista con ${pyme}: SIPI te hace las preguntas de esa pyme y te da retroalimentación.`;
  const boton = document.createElement("button");
  boton.className = "button primary";
  boton.dataset.costo = "3";
  boton.textContent = "Practicar entrevista con SIPI";
  boton.addEventListener("click", () => { entrevistaPendiente = titulo; ir("entrevista"); });
  caja.append(texto, boton);
  mazo.after(caja);
}
panel.addEventListener("click", event => {
  const mazo = event.target.closest('[data-mazo="joven"]');
  if (mazo && event.target.closest('[data-mazo-decidir="si"]')) invitarEntrevista(mazo);
});
panel.addEventListener("keydown", event => {
  const mazo = event.target.closest?.('[data-mazo="joven"]');
  if (mazo && event.key === "ArrowRight") invitarEntrevista(mazo);
});

// 2. Elegir la oportunidad.
async function cargarEntrevistas() {
  const lista = qe("[data-entrevista-lista]");
  const r = await sipi("sipi_entrevistas_joven", {joven_id: "camila"});
  if (!enEntrevista()) return;
  lista.replaceChildren();
  if (!r.ok) { lista.textContent = r.error; return; }
  if (!r.oportunidades.length) { lista.textContent = "Aún no hay oportunidades publicadas."; return; }
  for (const o of r.oportunidades) {
    const card = document.createElement("article");
    card.className = "card entrevistaOpcion";
    const etiqueta = document.createElement("span");
    etiqueta.className = "pill";
    etiqueta.textContent = o.interesa ? "Te interesa" : (o.tipo === "microproyecto" ? "Microproyecto" : "Empleo");
    const titulo = document.createElement("h4");
    titulo.textContent = o.titulo;
    const pyme = document.createElement("small");
    pyme.textContent = `${o.pyme}${o.puntaje != null ? ` · ${o.puntaje} % de compatibilidad` : ""}`;
    const boton = document.createElement("button");
    boton.className = o.interesa ? "button primary" : "button ghost";
    boton.dataset.costo = "3";
    boton.textContent = "Practicar";
    boton.addEventListener("click", () => empezarEntrevista(o));
    card.append(etiqueta, titulo, pyme, boton);
    lista.append(card);
  }
  const elegida = entrevistaPendiente && r.oportunidades.find(o => o.titulo === entrevistaPendiente);
  entrevistaPendiente = null;
  if (elegida) empezarEntrevista(elegida);
}

// 3. Preguntas adaptadas a esa pyme y ese puesto.
async function empezarEntrevista(o) {
  qe("[data-entrevista-elegir]").hidden = true;
  const sala = qe("[data-entrevista-sala]");
  sala.hidden = false;
  qe("[data-entrevista-pyme]").textContent = o.pyme;
  qe("[data-entrevista-oferta]").textContent = o.titulo;
  qe("[data-entrevista-pregunta]").textContent = "SIPI está preparando tus preguntas…";
  qe("[data-entrevista-fin]").hidden = true;
  qe("[data-entrevista-retro]").hidden = true;
  const r = await sipi("sipi_preguntas_entrevista", {joven_id: "camila", oportunidad_id: o.id});
  if (!enEntrevista()) return;
  if (!r.ok) { qe("[data-entrevista-pregunta]").textContent = r.error; return; }
  Object.assign(practica, {oportunidad: o, preguntas: r.datos.preguntas || [], indice: 0, puntajes: []});
  qe("[data-entrevista-modo]").textContent = r.modo_demo
    ? "Modo demostración: preguntas armadas con plantillas a partir de esta oferta."
    : "Preguntas generadas con IA para esta pyme y este puesto.";
  mostrarPregunta();
}

function mostrarPregunta() {
  const total = practica.preguntas.length;
  const p = practica.preguntas[practica.indice];
  qe("[data-entrevista-paso]").textContent = `Pregunta ${practica.indice + 1} de ${total}`;
  qe("[data-entrevista-barra]").style.width = `${(practica.indice / total) * 100}%`;
  qe("[data-entrevista-pregunta]").textContent = p.texto;
  const respuesta = qe("[data-entrevista-respuesta]");
  respuesta.value = "";
  respuesta.disabled = false;
  qe("[data-entrevista-enviar]").hidden = false;
  qe("[data-entrevista-enviar]").disabled = false;
  qe("[data-entrevista-retro]").hidden = true;
  respuesta.focus({preventScroll: true});
}

// 4. Retroalimentación por respuesta.
async function enviarRespuesta() {
  const respuesta = qe("[data-entrevista-respuesta]");
  if (!respuesta.value.trim()) { aviso("Escribe tu respuesta antes de enviarla.", "error"); return; }
  const boton = qe("[data-entrevista-enviar]");
  boton.disabled = true;
  const r = await sipi("sipi_retro_entrevista", {
    joven_id: "camila", oportunidad_id: practica.oportunidad.id,
    pregunta: practica.preguntas[practica.indice].texto, respuesta: respuesta.value,
  });
  if (!enEntrevista()) return;
  if (!r.ok) { boton.disabled = false; aviso(r.error, "error"); return; }
  const d = r.datos;
  respuesta.disabled = true;
  boton.hidden = true;
  practica.puntajes.push(Number(d.puntaje) || 0);
  qe("[data-entrevista-puntaje]").textContent = `${d.puntaje} / 100`;
  qe("[data-entrevista-bien]").textContent = d.bien;
  qe("[data-entrevista-mejorar]").textContent = d.mejorar;
  qe("[data-entrevista-modelo]").textContent = d.respuesta_modelo;
  const ultima = practica.indice === practica.preguntas.length - 1;
  qe("[data-entrevista-siguiente]").textContent = ultima ? "Ver resumen" : "Siguiente pregunta";
  qe("[data-entrevista-retro]").hidden = false;
}

function siguientePregunta() {
  if (practica.indice < practica.preguntas.length - 1) {
    practica.indice += 1;
    mostrarPregunta();
    return;
  }
  const promedio = Math.round(practica.puntajes.reduce((a, b) => a + b, 0) / Math.max(practica.puntajes.length, 1));
  qe("[data-entrevista-barra]").style.width = "100%";
  qe("[data-entrevista-paso]").textContent = "Práctica completa";
  qe("[data-entrevista-pregunta]").textContent = "";
  qe(".entrevistaRespuesta").hidden = true;
  qe("[data-entrevista-retro]").hidden = true;
  qe("[data-entrevista-fin]").hidden = false;
  qe("[data-entrevista-resumen]").textContent =
    `Respondiste ${practica.puntajes.length} preguntas de ${practica.oportunidad.pyme} con un promedio de ${promedio} / 100. ` +
    "Repasa las respuestas modelo antes de la entrevista real.";
}

panel.addEventListener("click", event => {
  if (!enEntrevista()) return;
  if (event.target.closest("[data-entrevista-enviar]")) enviarRespuesta();
  else if (event.target.closest("[data-entrevista-siguiente]")) siguientePregunta();
  else if (event.target.closest("[data-entrevista-repetir]")) {
    qe(".entrevistaRespuesta").hidden = false;
    empezarEntrevista(practica.oportunidad);
  } else if (event.target.closest("[data-entrevista-salir]")) {
    qe("[data-entrevista-sala]").hidden = true;
    qe(".entrevistaRespuesta").hidden = false;
    qe("[data-entrevista-elegir]").hidden = false;
  }
});

new MutationObserver(() => {
  if (enEntrevista() && qe("[data-entrevista-lista]") && !qe("[data-entrevista-lista]").dataset.cargada) {
    qe("[data-entrevista-lista]").dataset.cargada = "1";
    cargarEntrevistas();
  }
}).observe(panel, {childList: true});
