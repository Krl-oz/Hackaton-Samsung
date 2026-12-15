// La ficha vive en la pestaña. El servidor recibe datos estructurados, nunca el historial.
let ficha = null;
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
  buscar('[data-pyme="ejemplo"]').hidden = !datos.faltante || editar !== null;
  buscar('[data-pyme="reiniciar"]').hidden = cantidad === 0;
  buscar(".pyme-aviso").hidden = true;
}

const modo = demo => demo ? "Modo demo · Respuesta de ejemplo" : "Generado con Claude";

function conversar(datos, enfocar = false) {
  const hilo = buscar(".pyme-hilo");
  const opciones = buscar(".pyme-opciones");
  const entrada = buscar("#pyme-texto");
  const actual = datos.campos.find(c => c.id === (editar || datos.faltante));
  resumen(datos);
  buscar("[data-modo]").textContent = modo(datos.modo_demo);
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
  if (actual) {
    hilo.append(crear("p", editar ? actual.pregunta : datos.mensaje || actual.pregunta, "bubble"));
    for (const texto of (editar || !datos.opciones?.length ? actual.opciones : datos.opciones)) {
      const opcion = crear("button", texto);
      opcion.dataset.respuesta = texto;
      opciones.append(opcion);
    }
    const esNumero = ["equipo", "ventas", "presupuesto"].includes(actual.id);
    entrada.inputMode = esNumero ? "numeric" : "text";
    entrada.placeholder = esNumero ? "Ingresa un número…" : "Escribe tu respuesta…";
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
  const valores = datos.respuestas;
  buscar(".pyme-inicio").hidden = true;
  panel.querySelectorAll(".pyme-resultado").forEach(n => n.hidden = false);
  buscar("[data-prioridad]").textContent = resultado.diagnostico;
  buscar("[data-contexto]").textContent = [valores.rubro, valores.region,
    mostrarValor("equipo", valores.equipo), valores.problema].join(" · ");
  buscar("[data-modo]").textContent = modo(resultado.modo_demo);
  const primera = resultado.acciones[0];
  const oferta = primera?.oferta;
  buscar("[data-proyecto]").textContent = oferta?.titulo || "Sin propuesta";
  const detalle = buscar("[data-ejemplo]");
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
    lista.append(item);
  }
}

async function consultar(peticion, enfocar = false) {
  const turno = ++solicitud;
  const chat = buscar(".pyme-ayuda");
  if (!chat || chat.getAttribute("aria-busy") === "true") return;
  chat.setAttribute("aria-busy", "true");
  buscar("#pyme-error").textContent = "";
  let espera;
  try {
    const datos = await Promise.race([
      sipi("pyme_asistente", peticion),
      new Promise((_, error) => { espera = setTimeout(error, 25000); }),
    ]);
    if (turno !== solicitud || !chat.isConnected) return;
    if (datos.error) {
      buscar("#pyme-error").textContent = datos.error;
      buscar("#pyme-texto").focus();
      return;
    }
    editar = null;
    ficha = datos;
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
  const campo = editar || ficha.faltante;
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
  if (pyme === "ejemplo") consultar({ejemplo: true, respuestas: ficha.respuestas});
  if (pyme === "confirmar") consultar({respuestas: ficha.respuestas, confirmar: true});
  if (pyme === "reintentar") consultar({});
  if (pyme === "reiniciar" || pyme === "conservar") {
    buscar(".pyme-aviso").hidden = pyme === "conservar";
    buscar('[data-pyme="reiniciar"]').hidden = pyme === "reiniciar";
  }
  if (pyme === "borrar") {
    editar = null;
    ficha = null;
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
  if (vista === "pyme" && ficha?.resultado && tour.hidden) {
    buscar("[data-pyme-resumen]").textContent = ficha.resultado.diagnostico;
  }
  if (vista === "chat") {
    if (ficha) conversar(ficha);
    else consultar({});
  }
  if (vista === "diagnosis") {
    if (tour.hidden) return mostrarDiagnostico(ficha);
    try {
      const ejemplo = await sipi("pyme_asistente", {ejemplo:true, confirmar:true, presentacion:true});
      if (turno === solicitud) mostrarDiagnostico(ejemplo);
    } catch {
      // El acceso al asistente sigue disponible si Gradio no responde.
    }
  }
}).observe(panel, {childList:true});
