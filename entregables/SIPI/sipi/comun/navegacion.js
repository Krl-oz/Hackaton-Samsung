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
