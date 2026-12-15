// La ficha vive en la pestaña. El servidor recibe datos estructurados, nunca el historial.
const clavePyme = "sipi-pyme-v3";
let memoria = {};
try { memoria = JSON.parse(sessionStorage.getItem(clavePyme) || "{}") || {}; } catch {}
let ficha = memoria.ficha || null;
function guardarPyme() {
  memoria.ficha = ficha;
  try { sessionStorage.setItem(clavePyme, JSON.stringify(memoria)); return true; }
  catch { return false; }
}
function limpiarPyme() {
  memoria = {};
  ficha = null;
  try { sessionStorage.removeItem(clavePyme); } catch {}
}
// Las fichas guardadas antes de validar saludos pueden tener una prioridad falsa.
const revisarFichaAnterior = ficha?.respuestas?.problema
  ? sipi("pyme_asistente", {solo_validar:true, respuestas:{problema:ficha.respuestas.problema}}).then(r => {
      if (!r.aclaracion || !ficha) return;
      delete ficha.respuestas.problema;
      ficha.resultado = null;
      ficha.faltante = "problema";
      ficha.mensaje = r.aclaracion;
      ficha.opciones = [];
      ficha.aclaracionLocal = true;
      delete memoria.plan;
      guardarPyme();
    })
  : Promise.resolve();
let editar = null;
let solicitud = 0;
const pesos = new Intl.NumberFormat("es-CL", { style: "currency", currency: "CLP" });
const buscar = selector => panel.querySelector(selector);
const mostrarValor = (campo, valor) => {
  if (campo === "ventas" || campo === "presupuesto") return pesos.format(valor);
  if (campo === "equipo") return valor + (valor === 1 ? " persona" : " personas");
  return valor;
};

function crear(etiqueta, texto, clase) {
  const nodo = document.createElement(etiqueta);
  nodo.textContent = texto;
  if (clase) nodo.className = clase;
  return nodo;
}

function resumen(datos) {
  const lista = buscar(".pyme-resumen");
  const total = datos.campos.length;
  const cantidad = Object.keys(datos.respuestas).length;
  buscar(".pyme-contador").textContent = `${cantidad} de ${total}`;
  buscar(".pyme-ficha .track i").style.width = 100 * cantidad / total + "%";
  lista.replaceChildren();
  for (const campo of datos.campos) {
    const valor = datos.respuestas[campo.id];
    const fila = crear("button", "", "pyme-fila");
    fila.disabled = valor === undefined;
    fila.dataset.editar = campo.id;
    fila.append(crear("small", campo.nombre));
    if (valor === undefined) {
      fila.append(crear("span", "Por responder"));
    } else {
      fila.append(crear("strong", mostrarValor(campo.id, valor)), crear("span", "Editar"));
    }
    if ((editar || datos.faltante) === campo.id) fila.setAttribute("aria-current", "step");
    lista.append(fila);
  }
  buscar('[data-pyme="reiniciar"]').hidden = cantidad === 0;
  buscar(".pyme-aviso").hidden = true;
}

const modo = local => local ? "Formulario manual · Claude no disponible" : "Generado con Claude";

function conversar(datos, enfocar = false, aclaracion = null) {
  const hilo = buscar(".pyme-hilo");
  const opciones = buscar(".pyme-opciones");
  const entrada = buscar("#pyme-texto");
  const actual = datos.campos.find(c => c.id === (editar || datos.faltante));
  resumen(datos);
  buscar("[data-modo]").textContent = modo(datos.modo_demo);
  buscar("[data-modo]").title = datos.motivo || "";
  hilo.replaceChildren();
  opciones.replaceChildren();
  buscar("#pyme-error").textContent = "";
  buscar('[data-pyme="reintentar"]').hidden = true;
  buscar('[data-pyme="cancelar"]').hidden = !editar;
  buscar(".pyme-formulario").hidden = !actual;
  buscar('[data-pyme="confirmar"]').hidden = Boolean(actual);
  for (const campo of datos.campos) {
    if (!(campo.id in datos.respuestas) || campo.id === editar) continue;
    hilo.append(crear("p", campo.pregunta, "bubble"));
    hilo.append(crear("p", mostrarValor(campo.id, datos.respuestas[campo.id]), "bubble answer"));
  }
  for (const m of memoria.dudas || []) hilo.append(crear("p",m.texto,m.de === "usuario" ? "bubble answer" : "bubble"));
  if (actual) {
    if (aclaracion?.texto) hilo.append(crear("p", aclaracion.texto, "bubble answer"));
    hilo.append(crear("p", aclaracion?.mensaje || (editar ? actual.pregunta : datos.mensaje || actual.pregunta), "bubble"));
    if (aclaracion || datos.aclaracionLocal) buscar("[data-modo]").textContent = "SIPI · Te ayudo a completar la ficha";
    for (const texto of (aclaracion || editar || !datos.opciones?.length ? actual.opciones : datos.opciones)) {
      const opcion = crear("button", texto);
      opcion.dataset.respuesta = texto;
      opciones.append(opcion);
    }
    const esNumero = ["equipo", "ventas", "presupuesto"].includes(actual.id);
    entrada.inputMode = esNumero ? "numeric" : "text";
    entrada.placeholder = actual.id === "problema" ? "Por ejemplo, me cuesta atraer clientes…" :
      esNumero ? "Ingresa un número…" : "Escribe tu respuesta…";
    entrada.maxLength = actual.id === "problema" ? 240 : 80;
    entrada.setAttribute("aria-label", actual.pregunta);
    entrada.value = editar ? datos.respuestas[editar] : "";
    if (enfocar) {
      entrada.focus();
      entrada.select();
    }
  } else {
    hilo.append(crear("p", datos.mensaje || "Revisa la ficha del negocio. Puedes editar cualquier respuesta antes de confirmar.", "bubble"));
    if (enfocar) buscar('[data-pyme="confirmar"]').focus();
  }
  hilo.scrollTop = hilo.scrollHeight;
}

function mostrarDiagnostico(datos) {
  const resultado = datos?.resultado;
  if (!resultado) return;
  accionesDiagnostico(resultado);
  const valores = datos.respuestas;
  buscar(".pyme-inicio").hidden = true;
  panel.querySelectorAll(".pyme-resultado").forEach(n => n.hidden = false);
  buscar("[data-prioridad]").textContent = resultado.diagnostico;
  buscar("[data-contexto]").textContent = [valores.rubro, valores.region,
    mostrarValor("equipo", valores.equipo), valores.problema].join(" · ");
  buscar("[data-modo]").textContent = modo(resultado.modo_demo);
  const primera = resultado.acciones[0];
  const oferta = primera?.oferta;
  if (oferta) recomendarPersonas({borrador:oferta});
  buscar("[data-proyecto]").textContent = oferta?.titulo || "Sin propuesta";
  const detalle = buscar("[data-condiciones]");
  detalle.hidden = !oferta;
  if (oferta) {
    detalle.querySelector("span").textContent = [
      primera.tipo, oferta.plazo_semanas + " sem.", pesos.format(oferta.pago_clp) + " CLP"
    ].join(" · ");
  }
  buscar("[data-siguiente]").textContent = oferta?.entregable || "";
  buscar("[data-advertencias]").textContent = resultado.advertencias.join(" ");
  buscar("[data-ventas]").textContent = pesos.format(valores.ventas);
  buscar("[data-presupuesto]").textContent = pesos.format(valores.presupuesto);
  const lista = buscar("[data-acciones]");
  lista.replaceChildren();
  for (const accion of resultado.acciones) {
    const item = buscar("[data-plantilla-accion] .pyme-recomendacion").cloneNode(true);
    item.querySelector("strong").textContent = accion.accion;
    item.querySelector("p").textContent = accion.oferta.descripcion;
    item.querySelector("span").textContent = accion.perfil_joven;
    item.append(botonPyme("Revisar oferta", () => prepararOferta({...accion.oferta, tipo:accion.tipo}), "ghost"));
    lista.append(item);
  }
}

async function consultar(peticion, enfocar = false) {
  const chat = buscar(".pyme-ayuda");
  if (!chat || chat.getAttribute("aria-busy") === "true") return;
  const turno = ++solicitud;
  chat.setAttribute("aria-busy", "true");
  buscar("#pyme-error").textContent = "";
  let espera;
  try {
    const datos = await Promise.race([
      sipi("pyme_asistente", peticion),
      new Promise((_, error) => { espera = setTimeout(error, peticion.confirmar ? 55000 : 25000); }),
    ]);
    if (turno !== solicitud || !chat.isConnected) return;
    if (datos.aclaracion && ficha) {
      const campo = datos.campo;
      const enviado = peticion.duda || peticion.respuestas?.[campo];
      if (peticion.confirmar || (campo !== ficha.faltante && campo !== editar)) {
        // Corregir una ficha antigua sin perder las demás respuestas.
        delete ficha.respuestas[campo];
        ficha.resultado = null;
        ficha.faltante = campo;
        delete memoria.plan;
        guardarPyme();
        editar = null;
      }
      conversar(ficha, true, {texto:enviado, mensaje:datos.aclaracion});
      return;
    }
    if (datos.error) {
      if (peticion.confirmar) buscar('[data-pyme="confirmar"]').hidden = false;
      buscar("#pyme-error").textContent = datos.error;
      if (!ficha) buscar('[data-pyme="reintentar"]').hidden = false;
      buscar("#pyme-texto").focus();
      return;
    }
    editar = null;
    if (peticion.duda) {
      editar = peticion.editar === ficha.faltante ? null : peticion.editar;
      memoria.dudas = [...(memoria.dudas || []), {de:"usuario",texto:peticion.duda},
        {de:"asistente",texto:datos.mensaje}].slice(-8);
      guardarPyme();
      conversar(ficha, true);
      return;
    }
    if (peticion.reiniciar) limpiarPyme();
    if (peticion.confirmar || JSON.stringify(ficha?.respuestas) !== JSON.stringify(datos.respuestas)) {
      delete memoria.plan;
      delete memoria.simulador;
    }
    ficha = datos;
    guardarPyme();
    if (datos.resultado) ir("diagnosis");
    else conversar(datos, enfocar);
  } catch {
    if (turno !== solicitud || !chat.isConnected) return;
    buscar("#pyme-error").textContent = "No se pudo conectar con Gradio. Revisa la conexión y vuelve a intentar.";
    buscar('[data-pyme="reintentar"]').hidden = ficha !== null;
  } finally {
    clearTimeout(espera);
    chat.removeAttribute("aria-busy");
  }
}

function responder(texto, enfocar = false) {
  if (!ficha) return;
  const campo = editar || ficha.faltante;
  if (texto.trim().endsWith("?")) {
    consultar({respuestas:ficha.respuestas, duda:texto, historial:memoria.dudas || [], editar:campo}, enfocar);
    return;
  }
  if (campo) consultar({respuestas: {...ficha.respuestas, [campo]: texto}}, enfocar);
}

panel.addEventListener("submit", evento => {
  if (!evento.target.matches(".pyme-formulario")) return;
  evento.preventDefault();
  if (!buscar(".pyme-ayuda[aria-busy]")) responder(buscar("#pyme-texto").value, true);
});

panel.addEventListener("click", evento => {
  const boton = evento.target.closest(".pyme-ayuda button");
  if (!boton || buscar(".pyme-ayuda[aria-busy]")) return;
  const {respuesta, pyme, editar: campo} = boton.dataset;
  if (respuesta) return responder(respuesta);
  if (campo || pyme === "cancelar") {
    editar = campo || null;
    return conversar(ficha, true);
  }
  if (pyme === "confirmar") consultar({respuestas: ficha.respuestas, confirmar: true});
  if (pyme === "reintentar") consultar({});
  if (pyme === "reiniciar" || pyme === "conservar") {
    buscar(".pyme-aviso").hidden = pyme === "conservar";
    buscar('[data-pyme="reiniciar"]').hidden = pyme === "reiniciar";
  }
  if (pyme === "borrar") {
    const campos = ficha.campos;
    limpiarPyme();
    editar = null;
    ficha = {respuestas:{}, campos, faltante:campos[0].id, modo_demo:true};
    conversar(ficha);
    consultar({reiniciar: true});
  }
});

// Cada cambio de vista sustituye los hijos directos de panel. El recorrido de
// presentación usa su propia ficha y no modifica las respuestas del usuario.
new MutationObserver(async () => {
  const turno = ++solicitud;
  editar = null;
  const vista = panel.dataset.vista;
  if (shell.hidden) return;
  await revisarFichaAnterior;
  if (turno !== solicitud) return;
  if (vista === "pyme") actualizarPanel();
  if (vista === "plan") verPlan();
  if (vista === "chat") {
    if (ficha) conversar(ficha);
    else consultar({});
  }
  if (vista === "offers") cargarOfertas();
  if (vista === "applications") revisiones();
  if (vista === "budget") simulador();
  if (vista === "matches") {
    const id = buscar("[data-mazo]").dataset.oportunidad;
    recomendarPersonas({oportunidad_id:id});
    buscar("[data-ver-como-joven]").onclick = () => {
      ofertaEnRevision = id;
      ir("jobs");
    };
    buscar("[data-actualizar-mazo]").onclick = () => ir("matches");
  }
  if (vista === "diagnosis") mostrarDiagnostico(ficha);
  if (vista === "settings") {
    const estado = buscar("[data-estado-ia]");
    sipi("sipi_modo_ia").then(r => {
      estado.textContent = !r.ok ? r.error : r.ia ? "Clave configurada. Comprueba la conexión con una consulta." : "Claude desactivado o sin clave en el servidor.";
    });
    buscar("[data-probar-ia]").onclick = async event => {
      const boton = event.currentTarget;
      boton.disabled = true;
      estado.textContent = "Verificando la respuesta de Claude…";
      const r = await sipi("pyme_asistente", {respuestas:{}});
      estado.textContent = !r.ok ? r.error : r.modo_demo ? r.motivo : "Claude respondió y SIPI validó el formato.";
      boton.disabled = false;
    };
    const lista = buscar("[data-ficha-actual]");
    if (ficha?.campos) {
      lista.replaceChildren();
      for (const c of ficha.campos) {
        const v = ficha.respuestas[c.id];
        lista.append(crear("dt",c.nombre),crear("dd",v == null ? "Pendiente" : mostrarValor(c.id,v)));
      }
    }
  }
}).observe(panel, {childList:true});
function avisarPyme(mensaje, tipo) {
  if (typeof aviso === "function") return aviso(mensaje, tipo);
  let nota = buscar("[data-aviso-pyme]");
  if (!nota) {
    nota = crear("p", "", "callout");
    nota.dataset.avisoPyme = "";
    nota.setAttribute("role", "status");
    const contenedor = buscar(".pyme-propuesta") || buscar(".fp") || buscar("h1")?.parentElement;
    contenedor?.append(nota);
  }
  nota.textContent = mensaje;
}
let propuesta = null;

function botonPyme(texto, ejecutar, estilo = "primary") {
  const b = crear("button", texto, "button " + estilo);
  b.type = "button";
  b.addEventListener("click", async () => {
    b.disabled = true;
    try { await ejecutar(); }
    finally { b.disabled = false; }
  });
  return b;
}
function verTalentos(id) {
  root.getElementById("matches").content.querySelector("[data-mazo]").dataset.oportunidad = id;
  ir("matches");
}
function prepararOferta(datos) {
  const problema = ficha?.respuestas.problema;
  if (problema && datos.entregable && !datos.id && !datos.descripcion?.includes(problema)) {
    datos.descripcion = [problema, datos.descripcion].filter(Boolean).join("\n");
  }
  propuesta = datos;
  ir("offers");
}
function accionesDiagnostico(resultado) {
  const zona = buscar(".pyme-propuesta");
  const accion = resultado.acciones[0];
  if (!accion) return;
  zona.append(botonPyme("Ver personas recomendadas", () => {
    const carga = recomendarPersonas({borrador:accion.oferta});
    buscar("[data-recomendaciones]").scrollIntoView({block:"start"});
    return carga;
  }, "ghost"));
  for (const tipo of ["microproyecto", "empleo"]) {
      zona.append(botonPyme("Publicar como " + tipo, () =>
        prepararOferta({...accion.oferta, tipo, region:ficha?.respuestas.region}), tipo === accion.tipo ? "primary" : "ghost"));
    }
    zona.append(botonPyme("Plan de crecimiento", () => ir("plan"), "ghost"), botonPyme("Simular contratación", () => ir("budget"), "ghost"),
                botonPyme("Explorar fondos", () => ir("fondos"), "ghost"));
}
function tipoEditor(form) {
  const micro = form.elements.tipo.value === "microproyecto";
  form.querySelector("[data-pago]").textContent = micro ? "Pago total (CLP)" : "Sueldo mensual bruto (CLP)";
  for (const label of form.querySelectorAll("[data-micro]")) {
    label.hidden = !micro;
    label.querySelector("input,textarea").disabled = !micro;
  }
}
function abrirEditor(datos = {}) {
  const form = buscar("[data-editor]");
  form.reset();
  buscar("[data-guardado]").textContent = "";
  buscar("[data-sugerencia]").hidden = true;
  form.hidden = false;
  form.dataset.id = datos.id || "";
  const valores = {tipo:"microproyecto", plazo_semanas:2, horas_semana:15, region:"RM", ...datos};
  for (const campo of form.elements) {
    if (!campo.name) continue;
    const v = valores[campo.name];
    campo.value = Array.isArray(v) ? v.join(campo.tagName === "TEXTAREA" ? "\n" : ", ") : v ?? campo.value;
  }
  tipoEditor(form);
  form.querySelector("[role=alert]").textContent = "";
  form.elements.titulo.focus();
}
async function cargarOfertas() {
  const lista = buscar("[data-ofertas]");
  const form = buscar("[data-editor]");
  herramientasOferta(form);
  buscar("[data-nueva]").onclick = () => abrirEditor();
  buscar("[data-cancelar]").onclick = () => { form.hidden = true; };
  form.elements.tipo.onchange = () => tipoEditor(form);
  if (propuesta) { abrirEditor(propuesta); propuesta = null; }
  form.onsubmit = async event => {
    event.preventDefault();
    const b = form.querySelector("[type=submit]");
    if (b.disabled) return;
    const error = form.querySelector("[role=alert]");
    const d = Object.fromEntries(new FormData(form));
    for (const k of Object.keys(d)) d[k] = d[k].trim();
    for (const campo of form.querySelectorAll("[required]:enabled")) {
      if (!d[campo.name]) { campo.focus(); error.textContent = "Completa los campos obligatorios."; return; }
    }
    for (const k of ["preguntas_pyme","criterios","obligatorias","deseables"]) {
      d[k] = (d[k] || "").split(["criterios","preguntas_pyme"].includes(k) ? "\n" : ",").map(x=>x.trim()).filter(Boolean);
    }
    if (d.preguntas_pyme.length > 3) { error.textContent = "Agrega hasta tres preguntas."; return; }
    if (form.dataset.id) d.id = form.dataset.id;
    b.disabled = true;
    const r = await sipi("sipi_publicar", d);
    b.disabled = false;
    if (!r.ok) { error.textContent = r.error; return; }
    delete memoria.borrador;
    guardarPyme();
    if (form.isConnected) {
      avisarPyme("Oferta publicada", "exito");
      verTalentos(r.oportunidad.id);
    }
  };
  const r = await sipi("sipi_ofertas_pyme");
  lista.replaceChildren();
  if (!r.ok) { lista.textContent = r.error; return; }
  for (const o of r.ofertas.reverse()) {
    const card = crear("article", "", "card");
    card.append(crear("small", (o.activa ? "Publicada" : "Borrador") + " · " + o.tipo),
      crear("h3", o.titulo), crear("p", o.descripcion || o.entregable),
      crear("strong", pesos.format(o.pago_clp) + (o.tipo === "empleo" ? " al mes" : " · " + o.plazo_semanas + " sem.")),
      o.activa ? botonPyme("Ver talentos y postulantes", () => verTalentos(o.id), "ghost") : botonPyme("Revisar borrador", () => abrirEditor(o)));
    lista.append(card);
  }
}
async function revisiones() {
  const lista = buscar("[data-revisiones]");
  const r = await sipi("pyme_revisiones");
  lista.textContent = !r.ok ? r.error : r.fichas.length ? "" : "Todavía no hay matches para revisar.";
  if (!r.ok) return;
  for (const f of r.fichas) {
    const m = f.microproyecto;
    const card = crear("article", "", "card");
    lista.append(card);
    card.append(crear("h3", f.nombre), crear("p", f.oportunidad),
      crear("small", f.match.entrevista ? "Entrevista · " + f.match.entrevista.replace("T"," ") : "Sin entrevista agendada"));
    if (!m) continue;
    const estados = {match:"Por iniciar", en_curso:"En curso", entregado:"Por revisar", ajustes:"Ajustes solicitados", aprobado:"Aprobado · Evidencia creada"};
    card.append(crear("strong", estados[m.estado]));
    if (m.entrega) card.append(crear("p", m.entrega));
    for (const texto of m.comentarios) card.append(crear("p", "Comentario · " + texto));
    if (!["match","entregado"].includes(m.estado)) continue;
    const comentario = crear("textarea");
    comentario.placeholder = "Explica qué se debe corregir";
    comentario.setAttribute("aria-label", "Ajustes solicitados");
    const ejecutar = async paso => {
      if (paso === "ajustes" && !comentario.value.trim()) { comentario.focus(); return avisarPyme("Describe los ajustes.", "error"); }
      const res = await sipi("sipi_microproyecto", {paso, match_id:f.match.id, texto:comentario.value.trim()});
      if (!res.ok) return avisarPyme(res.error,"error");
      if (lista.isConnected) revisiones();
    };
    if (m.estado === "match") card.append(botonPyme("Iniciar microproyecto", () => ejecutar("iniciar")));
    else {
      for (const c of f.criterios) card.append(crear("p","• " + c));
      card.append(comentario, botonPyme("Solicitar ajustes", () => ejecutar("ajustes"), "ghost"),
        botonPyme("Aprobar y crear evidencia", () => ejecutar("aprobar")));
    }
  }
}
panel.addEventListener("sipi-reset", () => {
  solicitud++;
  limpiarPyme();
  propuesta = editar = null;

  root.getElementById("matches").content.querySelector("[data-mazo]").dataset.oportunidad = "ds-catalogo";
});
function simulador() {
  const form = buscar("[data-calculo]");
  const total = buscar("[data-total]");
  const lista = buscar("[data-escenarios]");
  const empleo = buscar("[data-empleo]");
  for (const k of ["ventas","presupuesto"]) {
    if (ficha?.respuestas[k] != null) form.elements[k].value = ficha.respuestas[k];
  }
  for (const campo of form.elements) {
    if (memoria.simulador?.[campo.name] != null) campo.value = memoria.simulador[campo.name];
  }
  function calcular() {
    total.replaceChildren();
    lista.replaceChildren();
    empleo.disabled = !form.checkValidity();
    if (empleo.disabled) { total.textContent = "Revisa los montos, horas y porcentaje de margen."; return; }
    const datos = Object.fromEntries(new FormData(form));
    memoria.simulador = datos;
    guardarPyme();
    const {ventas,margen,presupuesto,bruto,extras,inicio,horas} = Object.fromEntries(
      Object.entries(datos).map(([k,v]) => [k,Number(v)]));
    const costo = bruto + extras;
    const saldo = presupuesto - costo;
    const fila = (k,v) => {
      const row = crear("div","","row split");
      row.append(crear("span",k),crear("strong",v));
      total.append(row);
    };
    fila("Jornada", datos.jornada + " · " + horas + " h/sem");
    fila("Costo mensual",pesos.format(costo));
    fila("Primer mes",pesos.format(costo+inicio));
    fila("Primer año",pesos.format(12*costo+inicio));
    fila(saldo < 0 ? "Faltan al mes" : "Presupuesto restante",pesos.format(Math.abs(saldo)));
    for (const [titulo,m] of [["Conservador",Math.max(0,margen-5)],["Base",margen],["Optimista",Math.min(100,margen+5)]]) {
      const adicionales = m ? Math.ceil(costo*100/m) : null;
      const crecimiento = ventas && m ? (100*adicionales/ventas).toLocaleString("es-CL",{maximumFractionDigits:2})+" %" : "No calculable";
      const monto = m ? pesos.format(adicionales) : "Sin equilibrio con margen cero";
      const card = crear("section","","card");
      card.append(crear("h3",titulo),crear("small","Margen " + m + " %"),crear("strong",monto),
        crear("p","Ventas adicionales al mes · Crecimiento " + crecimiento));
      lista.append(card);
      if (titulo === "Base") {
        fila("Ventas adicionales al mes",monto);
        fila("Crecimiento requerido",crecimiento);
      }
    }
    empleo.onclick = () => prepararOferta({tipo:"empleo",pago_clp:bruto,horas_semana:horas,descripcion:"Jornada " + datos.jornada.toLowerCase()});
  }
  form.oninput = calcular;
  form.onsubmit = e => e.preventDefault();
  calcular();
}
async function actualizarPanel() {
  const tarjeta = buscar("[data-panel-pyme]");
  const r = await sipi("pyme_panel");
  if (!tarjeta.isConnected) return;
  if (!r.ok) { tarjeta.textContent = r.error; return; }
  buscar("[data-negocio]").textContent = r.nombre;
  if (ficha?.resultado) buscar("[data-pyme-resumen]").textContent = ficha.resultado.diagnostico;
  if (memoria.plan) buscar("[data-meta]").textContent = "Primer mes · " + memoria.plan.datos["30"].meta;
  for (const nodo of tarjeta.querySelectorAll("[data-indicador]")) {
    const k = nodo.dataset.indicador;
    nodo.textContent = k === "presupuesto" ? pesos.format(ficha?.respuestas.presupuesto ?? r.presupuesto ?? 0) : r[k];
  }
  const pendientes = buscar("[data-pendientes]");
  if (!r.pendientes.length) pendientes.textContent = "No hay perfiles pendientes de revisión.";
  for (const o of r.pendientes) pendientes.append(botonPyme(o.titulo + " · " + o.cantidad, () => verTalentos(o.id), "ghost"));
  buscar("[data-fechas]").textContent = r.entrevistas.map(f => f.replace("T"," ")).join(" · ") || "Sin entrevistas agendadas.";
}

function verPlan() {
  const estado = buscar("[data-plan-estado]");
  const lista = buscar("[data-etapas]");
  const generar = buscar("[data-generar]");
  if (!ficha?.resultado) {
    estado.textContent = "Completa el diagnóstico para generar un plan con tus datos.";
    generar.hidden = true;
    lista.append(botonPyme("Completar diagnóstico", () => ir("chat")));
    return;
  }
  const fuente = "Tu diagnóstico";
  function pintar(plan) {
    lista.replaceChildren();
    estado.textContent = fuente + " · " + modo(plan.modo_demo) + " · Costos estimados";
    generar.textContent = "Regenerar plan";
    for (const dias of ["30","60","90"]) {
      const t = plan.datos[dias];
      const card = crear("article","","card");
      const dl = crear("dl");
      for (const [k,v] of [["Motivo",t.motivo],["Recursos",t.recursos],["Habilidades",t.habilidades.join(", ")],
          ["Perfil",t.perfil],["Costo estimado",pesos.format(t.costo)],["Meta",t.meta]]) {
        dl.append(crear("dt",k),crear("dd",v));
      }
      card.append(crear("small","Día " + dias), crear("h3",t.accion), dl,
        botonPyme("Encontrar talento para este plan", () => prepararOferta({
          tipo:"microproyecto", titulo:t.accion.slice(0,120), descripcion:t.motivo + " · " + t.recursos,
          entregable:t.meta, criterios:[t.meta], obligatorias:t.habilidades, pago_clp:t.costo || "",
          region:ficha?.respuestas.region || "RM", que_valora:t.perfil
        })));
      lista.append(card);
    }
  }
  generar.onclick = async () => {
    generar.disabled = true;
    estado.textContent = "Preparando las tres etapas…";
    const r = await sipi("pyme_plan", {respuestas:ficha?.resultado ? ficha.respuestas : null,
      diagnostico:ficha?.resultado?.diagnostico});
    if (!lista.isConnected) return;
    generar.disabled = false;
    if (!r.ok) { estado.textContent = r.error; return; }
    memoria.plan = r;
    guardarPyme();
    pintar(r);
  };
  if (memoria.plan) pintar(memoria.plan);
  else {
    estado.textContent = fuente + " · Genera un plan con acciones, costos y metas medibles.";

  }
}

function herramientasOferta(form) {
  const recuperar = buscar("[data-recuperar]");
  const etiqueta = buscar("[data-guardado]");
  const mejorar = buscar("[data-mejorar]");
  const vista = buscar("[data-sugerencia]");
  recuperar.hidden = !memoria.borrador;
  recuperar.onclick = () => abrirEditor(memoria.borrador);
  function guardar() {
    memoria.borrador = {...Object.fromEntries(new FormData(form)), id:form.dataset.id};
    recuperar.hidden = false;
    etiqueta.textContent = guardarPyme() ? "Guardado en esta pestaña" : "Solo en memoria";
  }
  buscar("[data-guardar]").onclick = guardar;
  form.addEventListener("input", () => { vista.hidden = true; guardar(); });
  mejorar.onclick = async () => {
    const oferta = Object.fromEntries(new FormData(form));
    mejorar.disabled = true;
    vista.hidden = false;
    vista.textContent = "Preparando una propuesta editable…";
    const r = await sipi("pyme_mejorar", {oferta, respuestas:ficha?.resultado ? ficha.respuestas : null});
    mejorar.disabled = false;
    if (!form.isConnected || vista.hidden) return;
    if (!r.ok) { vista.textContent = r.error; return; }
    const d = r.datos;
    const texto = [d.objetivo, "Responsabilidades · " + d.responsabilidades, "Habilidades interpersonales · " + d.blandas,
      "Herramientas · " + d.herramientas, "Aprendizaje · " + d.aprendizaje, "Indicador · " + d.indicador,
      "Incorporación · " + d.incorporacion].join("\n");
    const preguntas = oferta.preguntas_pyme.trim() || d.preguntas.slice(0,3).join("\n");
    const habilidades = d.habilidades.join(", ");
    vista.replaceChildren(crear("small",modo(r.modo_demo)), crear("h3",d.titulo), crear("p",texto),
      crear("p","Competencias · " + habilidades), crear("p",preguntas),
      botonPyme("Aplicar propuesta", () => {
        const campos = form.elements;
        campos.titulo.value = d.titulo.slice(0,120);
        campos.descripcion.value = texto.slice(0,1500);
        campos.obligatorias.value = habilidades;
        campos.preguntas_pyme.value = preguntas;
        vista.hidden = true;
        guardar();
      }));
  };
}

async function recomendarPersonas(datos) {
  const zona = buscar("[data-recomendaciones]");
  zona.hidden = false;
  const lista = zona.querySelector("[data-perfiles]");
  lista.textContent = "Comparando habilidades…";
  const intento = String(Number(zona.dataset.intento || 0) + 1);
  zona.dataset.intento = intento;
  let limite, r;
  try {
    r = await Promise.race([
      sipi("pyme_talentos", datos),
      new Promise(resolve => { limite = setTimeout(() => resolve(null), 10000); })
    ]);
  } catch {
    r = null;
  } finally {
    clearTimeout(limite);
  }
  if (!zona.isConnected || intento !== zona.dataset.intento) return;
  if (!r?.ok || !Array.isArray(r.perfiles)) {
    lista.replaceChildren(crear("p", r?.error || "La búsqueda tardó demasiado. Comprueba la conexión con SIPI."),
      botonPyme("Volver a buscar", () => recomendarPersonas(datos), "ghost"));
    return;
  }
  zona.querySelector("[data-contexto-talentos]").textContent = r.preliminar
    ? "Para «" + r.titulo + "» · Comparación inicial por habilidades, antes de publicar."
    : "Primero se consideran los requisitos obligatorios y luego el porcentaje de compatibilidad.";
  lista.replaceChildren();
  if (!r.perfiles.length) {
    const motivo = r.requisitos.length
      ? "No hay perfiles disponibles con estas habilidades: " + r.requisitos.join(", ") + "."
      : "Añade habilidades a la oferta para poder recomendar personas.";
    lista.append(crear("p",motivo), botonPyme("Volver a buscar", () => recomendarPersonas(datos), "ghost"));
    if (datos.borrador) lista.append(botonPyme("Revisar requisitos", () => prepararOferta({...datos.borrador})));
    return;
  }
  for (const perfil of r.perfiles) {
    const card = crear("article","","card perfil-sugerido");
    const cabecera = crear("div","","row split");
    const afin = perfil.puntaje === null;
    cabecera.append(crear("h3",perfil.nombre),crear("strong",afin ? "Perfil afín" : perfil.puntaje+" %","pill"));
    const critica = perfil.pendientes.length > 0;
    card.append(cabecera,crear("small",perfil.area),
      crear("strong",afin ? "Habilidades relacionadas" : critica ? "Coincidencia parcial" : "Habilidades compatibles", afin || critica ? "parcial" : "cumple"),
      crear("p","Puede aportar en " + perfil.coinciden.join(", ") + "."));
    if (critica) card.append(crear("p","Falta acreditar · " + perfil.pendientes.join(", ")));
    if (perfil.verificar.length) card.append(crear("p","Por confirmar · " + perfil.verificar.join(", ")));
    const detalle = crear("details");
    const tarea = perfil.coinciden[0];
    detalle.append(crear("summary","Qué preguntar en una entrevista"),
      crear("p","¿Puedes mostrarme un trabajo en el que usaste " + tarea + " y contarme qué resultado obtuviste?"));
    card.append(detalle);
    lista.append(card);
  }
}
