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
const SESION = crypto.randomUUID?.() ?? String(Math.random()).slice(2);
const sipi = (nombre, datos = {}) => server[nombre]({...datos, sesion: SESION})
  .catch(() => ({ok: false, error: "No pudimos conectar con SIPI. Inténtalo de nuevo."}));
const landing = find(".landing");
const shell = find(".shell");
const dialog = find("dialog");
const tour = find(".tour");
const select = find(".tour select");
const panel = find(".screens");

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

  const plantilla = root.getElementById(clave);
  const rol = plantilla.dataset.panel;
  const activa = clave.startsWith("profile-") ? "matches" : clave;
  panel.dataset.vista = clave;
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
  pasoDemo = n;
  barra.hidden = false;
  for (const b of pasosDemo) {
    if (b === boton) b.setAttribute("aria-current", "step");
    else b.removeAttribute("aria-current");
  }
  if (sembrar || "siembra" in boton.dataset) {
    avisoBarra("Cargando respaldo…");
    const r = await sipi("sipi_preparar_paso", {paso: n});
    avisoBarra(r.ok ? `Paso ${n} · estado sembrado` : r.error);
  } else {
    avisoBarra(`Paso ${n} · ${boton.title.split(" · ")[0]}`);
  }
  ir(boton.dataset.destino);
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
  await irPaso(1, true);
  avisoBarra("Demo restablecida en el paso 1.");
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

if (new URLSearchParams(location.search).has("presentar")) presentar(true);
