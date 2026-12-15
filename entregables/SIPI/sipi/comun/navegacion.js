// Gradio entrega aquí el HTML ya renderizado y las imágenes locales de la maqueta.
const host = element.querySelector("#sipi-root");
const root = host.shadowRoot ?? host.attachShadow({ mode: "open" });
const font = new FontFace("Inter SIPI", `url(data:font/woff2;base64,${props.fuente})`, { weight: "100 900" });
document.fonts.add(font);
void font.load();
root.innerHTML = props.contenido;
const style = document.createElement("style");
style.textContent = props.estilos;
root.prepend(style);

const find = selector => root.querySelector(selector);

// Aviso tipo toast compartido: aviso("Oferta publicada", "exito"). Tipos: info, exito, error.
// Se cierra solo (los errores duran más) o con su botón. Muestra hasta 3 a la vez.
function aviso(mensaje, tipo = "info") {
  const zona = find(".avisos");
  const item = document.createElement("div");
  item.className = `aviso ${tipo}`;
  const texto = document.createElement("span");
  texto.textContent = mensaje;
  const cerrar = document.createElement("button");
  cerrar.type = "button";
  cerrar.setAttribute("aria-label", "Cerrar aviso");
  cerrar.textContent = "×";
  cerrar.addEventListener("click", () => item.remove());
  item.append(texto, cerrar);
  zona.append(item);
  while (zona.children.length > 3) zona.firstElementChild.remove();
  setTimeout(() => item.remove(), tipo === "error" ? 7000 : 4000);
}

// Llama a una acción de Python (sipi/comun/acciones.py) con el id de esta pestaña.
// Siempre resuelve con {ok, ...}: si falla la conexión devuelve {ok: false, error}.
// El id se conserva al recargar la pestaña (sessionStorage, solo este id aleatorio) para
// recuperar su estado guardado. Cada pestaña nueva parte de los datos de ejemplo.
const SESION = (() => {
  try {
    const guardada = sessionStorage.getItem("sipi-sesion");
    if (guardada) return guardada;
    const nueva = crypto.randomUUID?.() ?? String(Math.random()).slice(2);
    sessionStorage.setItem("sipi-sesion", nueva);
    return nueva;
  } catch {
    return crypto.randomUUID?.() ?? String(Math.random()).slice(2);
  }
})();
const sipi = (nombre, datos = {}) => server[nombre]({...datos, sesion: SESION})
  .then(r => { if (r?.creditos) mostrarCreditos(r); return r; })
  .catch(() => ({ok: false, error: "No pudimos conectar con SIPI. Inténtalo de nuevo."}));

// ---------- Créditos (modelo de créditos del pitch; sin cobros reales) ----------
// Toda respuesta de una acción trae el saldo por rol. La barra muestra el del rol actual.
let creditos = null;
function mostrarCreditos(respuesta) {
  if (respuesta) creditos = respuesta.creditos;
  const caja = find("[data-creditos]");
  if (!caja || !creditos) return;
  const rol = rolActual;  // Se declara más abajo; las respuestas llegan después de cargar.
  const n = creditos[rol];
  const numero = caja.querySelector("[data-creditos-n]");
  caja.hidden = false;
  caja.title = rol === "joven"
    ? "Créditos de Camila. Ganas 2 por curso completado y 5 por microproyecto aprobado."
    : "Créditos de Dulce Sur (paquete Inicio).";
  if (numero.textContent !== String(n)) {
    numero.textContent = n;
    caja.classList.remove("cambio");
    void caja.offsetWidth;
    caja.classList.add("cambio");
  }
  const ganados = respuesta?.ganancia?.[rol];
  if (ganados) aviso(`Ganaste ${ganados} créditos.`, "exito");
}
sipi("sipi_creditos");
const landing = find(".landing");
const shell = find(".shell");
const dialog = find('dialog[aria-labelledby="pick"]');
const tour = find(".tour");
const select = find(".tour select");
const panel = find(".screens");
let ofertaEnRevision = null;

function menu(abierto) {
  shell.classList.toggle("drawer", abierto);
  find(".scrim").hidden = !abierto;
  find(".bar .menu").setAttribute("aria-expanded", String(abierto));
}

function menuPortada(abierto) {
  find("header nav").classList.toggle("open", abierto);
  find("header .menu").setAttribute("aria-expanded", String(abierto));
}

function ir(clave, guiado = false) {
  menu(false);
  menuPortada(false);
  dialog.close();
  tour.hidden = !guiado;
  shell.hidden = clave === "home";
  landing.hidden = !shell.hidden;
  window.scrollTo({top: 0, behavior: "instant"});
  if (shell.hidden) {
    panel.replaceChildren();
    find("header .brand").focus({preventScroll: true});
    return;
  }

  if (clave !== "jobs") ofertaEnRevision = null;
  const plantilla = root.getElementById(clave);
  const rol = plantilla.dataset.panel;
  const activa = clave.startsWith("profile-") ? "matches" : clave;
  panel.dataset.vista = clave;
  alCambiarRol(rol);
  for (const item of root.querySelectorAll("[data-rol]")) {
    item.hidden = item.dataset.rol !== rol;
    if (item.dataset.go === activa) item.setAttribute("aria-current", "page");
    else item.removeAttribute("aria-current");
  }
  for (const boton of root.querySelectorAll("[data-selector]")) {
    const actual = boton.dataset.selector === rol;
    boton.classList.toggle("selected", actual);
    boton.setAttribute("aria-pressed", String(actual));
  }
  panel.replaceChildren(plantilla.content.cloneNode(true));
  panel.focus({preventScroll: true});
}

function paso(i) {
  const total = select.options.length;
  if (i >= total) return ir("home");
  select.selectedIndex = i;
  find(".tour small").textContent = `Recorrido visual · ${i + 1} de ${total}`;
  find(".tour label .row span").textContent = select.options[i].text.split(" · ").slice(1).join(" · ");
  find("[data-accion=anterior]").disabled = i === 0;
  find(".tour .next span").textContent = i === total - 1 ? "Terminar" : "Siguiente";
  find(".tour i").style.width = 100 * (i + 1) / total + "%";
  ir(select.value, true);
}

const acciones = {
  elegir: () => dialog.showModal(),
  cerrar: () => dialog.close(),
  "abrir-menu": () => menu(true),
  "cerrar-menu": () => menu(false),
  "menu-portada": () => menuPortada(!find("header nav").classList.contains("open")),
  siguiente: () => paso(select.selectedIndex + 1),
  anterior: () => paso(select.selectedIndex - 1),
  salir: () => { tour.hidden = true; panel.focus(); },
};

select.addEventListener("change", () => paso(select.selectedIndex));
find(".app").addEventListener("keydown", event => {
  if (event.key === "Escape") { menu(false); menuPortada(false); }
});
find(".app").addEventListener("click", event => {
  const boton = event.target.closest("button");
  if (!boton) return;
  const data = boton.dataset;
  if (data.go) ir(data.go);
  if (data.paso) paso(Number(data.paso));
  if (data.accion) acciones[data.accion]();
  if ("asistente" in data) abrirAsistente();
  if ("reiniciar" in data) { menu(false); confirmar.showModal(); }
  if (data.scroll) {
    menuPortada(false);
    const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
    root.getElementById(data.scroll).scrollIntoView({behavior: reduce ? "instant" : "smooth"});
  }
});

// ---------- Modo presentación: la demo de 1 minuto en 4 pasos ----------
// P abre o cierra la barra (también ?presentar en la dirección). 1 a 4 van al paso y
// mantienen lo que se hizo en vivo; Mayús + número carga el estado sembrado del paso.
// El paso 4 siempre se siembra (ocurre "dos semanas después"). R dos veces restablece.
const barra = find(".presentar");
const pasosDemo = [...barra.querySelectorAll("[data-presentar]")];
let pasoDemo = 0;
let confirmarHasta = 0;
let cambioPaso = 0;

function avisoBarra(texto) {
  barra.querySelector(".presentarEstado").textContent = texto;
}

function presentar(abierta) {
  barra.hidden = !abierta;
  // Desde la portada se parte limpio: paso 1 sembrado, con el microproyecto en borrador.
  if (abierta && shell.hidden) irPaso(1, true);
}

async function irPaso(n, sembrar = false) {
  const boton = pasosDemo[n - 1];
  if (!boton) return;
  const cambio = ++cambioPaso;
  barra.hidden = false;
  for (const b of pasosDemo) {
    if (b === boton) b.setAttribute("aria-current", "step");
    else b.removeAttribute("aria-current");
  }
  if (sembrar || "siembra" in boton.dataset) {
    avisoBarra("Cargando respaldo…");
    const r = await sipi("sipi_preparar_paso", {paso: n});
    if (cambio !== cambioPaso) return;
    if (!r.ok) return avisoBarra(r.error);
    estadoReiniciado();
    avisoBarra(`Paso ${n} · estado sembrado`);
  } else {
    avisoBarra(`Paso ${n} · ${boton.title.split(" · ")[0]}`);
  }
  pasoDemo = n;
  ir(boton.dataset.destino);
  return true;
}

async function reiniciarDemo() {
  const boton = barra.querySelector("[data-presentar-reiniciar]");
  if (Date.now() > confirmarHasta) {
    confirmarHasta = Date.now() + 4000;
    boton.querySelector("span").textContent = "¿Confirmar?";
    avisoBarra("Pulsa de nuevo para volver al inicio de la demo.");
    setTimeout(() => { boton.querySelector("span").textContent = "Restablecer"; }, 4000);
    return;
  }
  confirmarHasta = 0;
  boton.querySelector("span").textContent = "Restablecer";
  if (await irPaso(1, true)) avisoBarra("Demo restablecida en el paso 1.");
}

barra.addEventListener("click", event => {
  const boton = event.target.closest("button");
  if (!boton) return;
  if (boton.dataset.presentar) irPaso(Number(boton.dataset.presentar));
  if ("presentarRespaldo" in boton.dataset) irPaso(pasoDemo || 1, true);
  if ("presentarReiniciar" in boton.dataset) reiniciarDemo();
  if ("presentarSalir" in boton.dataset) presentar(false);
});

document.addEventListener("keydown", event => {
  const origen = event.composedPath()[0];
  if (event.ctrlKey || event.metaKey || event.altKey || event.repeat) return;
  if (origen?.closest?.("input, textarea, select, [contenteditable], dialog[open]")) return;
  const numero = /^Digit([1-9])$/.exec(event.code)?.[1];
  if (event.code === "KeyP") { event.preventDefault(); presentar(barra.hidden); return; }
  if (barra.hidden) return;
  if (numero && Number(numero) <= pasosDemo.length) {
    event.preventDefault();
    irPaso(Number(numero), event.shiftKey);
  } else if (event.code === "KeyR") {
    event.preventDefault();
    reiniciarDemo();
  }
});

// ---------- Asistente SIPI: botón en ambos roles (prompt, funcionalidad 1) ----------
// Una conversación por rol, solo en memoria de la pestaña: al cambiar de rol se oculta la
// otra y no se envía a la IA. Se borra al restablecer. Cualquier botón con
// data-asistente lo abre. Lo que sugiere es un botón que la persona decide usar.
const asis = find(".asistente");
const asisLog = asis.querySelector(".asisLog");
const asisOpciones = asis.querySelector(".asisOpciones");
const asisTexto = asis.querySelector("input");
const historiales = {pyme: [], joven: []};
let rolActual = "pyme";
const pendientes = new Set();

const nombreVista = clave => find(`nav [data-go="${clave}"]`)?.textContent.trim();
const elemento = (etiqueta, clase, texto) => {
  const nodo = document.createElement(etiqueta);
  nodo.className = clase;
  if (texto !== undefined) nodo.textContent = texto;
  return nodo;
};

function alCambiarRol(rol) {
  if (rol === rolActual) return;
  asisTexto.value = "";
  rolActual = rol;
  mostrarCreditos();
  if (!asis.hidden && !historiales[rol].length && !pendientes.has(rol)) responder(rol);
  else dibujarChat();
}

function dibujarChat() {
  asis.querySelector("[data-asis-rol]").textContent =
    rolActual === "pyme" ? "Conversación como pyme · Dulce Sur" : "Conversación como joven · Camila";
  const mensajes = historiales[rolActual];
  const pensando = pendientes.has(rolActual);
  asisLog.replaceChildren(...mensajes.map(m => elemento("p", `asisMsg de-${m.de}`, m.texto)));
  if (pensando) asisLog.append(elemento("p", "asisMsg de-asistente pensando", "SIPI está escribiendo…"));
  asisOpciones.replaceChildren();
  const ultimo = mensajes.at(-1);
  if (ultimo?.de === "asistente" && !pensando) {
    for (const texto of ultimo.opciones ?? []) {
      const b = elemento("button", "asisOpcion", texto);
      b.addEventListener("click", () => enviar(texto));
      asisOpciones.append(b);
    }
    const destino = nombreVista(ultimo.accion);
    if (destino) {
      const b = elemento("button", "asisOpcion asisIr", `Ir a ${destino}`);
      b.addEventListener("click", () => { ir(ultimo.accion); cerrarAsistente(); });
      asisOpciones.append(b);
    }
    if (ultimo.modoDemo) asisOpciones.append(elemento("small", "asisDemo", "modo demo"));
  }
  asisLog.scrollTop = asisLog.scrollHeight;
}

async function responder(rol) {
  const mensajes = historiales[rol];
  pendientes.add(rol);
  dibujarChat();
  const historial = mensajes.map(({de, texto}) => ({de, texto}));
  const pantallas = Object.fromEntries([...shell.querySelectorAll(`nav [data-rol="${rol}"][data-go]`)]
    .map(b => [b.dataset.go, b.textContent.trim()]));
  const r = await sipi("sipi_chat", {rol, historial, pantalla: panel.dataset.vista, pantallas});
  if (mensajes !== historiales[rol]) return;
  pendientes.delete(rol);
  if (r.ok) {
    historiales[rol].push({de: "asistente", texto: r.datos.mensaje, opciones: r.datos.opciones,
                           accion: r.datos.accion_sugerida, modoDemo: r.modo_demo});
  } else {
    // Un texto rechazado por privacidad tampoco debe viajar con el próximo mensaje.
    if (mensajes.at(-1)?.de === "usuario") mensajes.pop();
    if (rol === rolActual) aviso(r.error, "error");
  }
  dibujarChat();
}

function enviar(texto) {
  texto = texto.trim();
  if (!texto || pendientes.has(rolActual)) return;
  historiales[rolActual].push({de: "usuario", texto});
  responder(rolActual);
}

function abrirAsistente() {
  menu(false);
  asis.hidden = false;
  find(".asisAbrir").setAttribute("aria-expanded", "true");
  if (!historiales[rolActual].length && !pendientes.has(rolActual)) responder(rolActual);
  else dibujarChat();
  asisTexto.focus();
}

function cerrarAsistente() {
  asis.hidden = true;
  find(".asisAbrir").setAttribute("aria-expanded", "false");
  find(".asisAbrir").focus({preventScroll: true});
}

// El estado del servidor se reemplazó (restablecer o cargar un paso): cada módulo limpia
// lo que guarda en el navegador escuchando "sipi-reset" en el panel.
function estadoReiniciado() {
  olvidarChat();
  panel.dispatchEvent(new CustomEvent("sipi-reset"));
}

function olvidarChat() {
  pendientes.clear();
  asisTexto.value = "";
  historiales.pyme = [];
  historiales.joven = [];
  dibujarChat();
}

asis.querySelector("form").addEventListener("submit", event => {
  event.preventDefault();
  if (pendientes.has(rolActual)) return;
  enviar(asisTexto.value);
  asisTexto.value = "";
});
asis.querySelector("[data-asis-cerrar]").addEventListener("click", cerrarAsistente);
asis.addEventListener("keydown", event => {
  if (event.key === "Escape") cerrarAsistente();
});

// ---------- Restablecer demo (con confirmación) ----------
const confirmar = find("dialog.confirmar");
confirmar.addEventListener("click", async event => {
  const boton = event.target.closest("[data-confirmar]");
  if (!boton) return;
  if (boton.dataset.confirmar === "no") return confirmar.close();
  boton.disabled = true;
  const r = await sipi("sipi_restablecer");
  boton.disabled = false;
  confirmar.close();
  if (!r.ok) return aviso(r.error, "error");
  estadoReiniciado();
  if (!shell.hidden) ir(panel.dataset.vista);
  aviso("Demo restablecida con los datos de ejemplo.", "exito");
});

if (new URLSearchParams(location.search).has("presentar")) presentar(true);
