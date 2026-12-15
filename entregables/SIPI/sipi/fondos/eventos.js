// Fondos y subsidios: filtro por etapa y necesidad, y borrador de postulación.
// Usa delegación sobre el panel persistente y solo actúa en la vista "fondos".
const enFondos = () => panel.dataset.vista === "fondos";
const q = selector => panel.querySelector(selector);
let preparandoBorrador = false;

function bloquearBorradores(bloqueados) {
  for (const boton of panel.querySelectorAll("[data-fondos-borrador]")) {
    boton.disabled = bloqueados;
  }
}

function negocio() {
  const datos = {};
  for (const campo of ["nombre", "rubro", "region", "problema", "proyecto"]) {
    datos[campo] = q(`.fondosFiltro [name=${campo}]`)?.value ?? "";
  }
  return datos;
}

function filtrar() {
  const etapa = q(".fondosFiltro [name=etapa]:checked")?.value;
  const necesidades = [...panel.querySelectorAll(".fondosFiltro [name=necesidad]:checked")].map(c => c.value);
  const todos = q("[data-fondos-todos]").checked;
  const tarjetas = [...panel.querySelectorAll(".fondosPrograma")];
  let visibles = 0;
  for (const tarjeta of tarjetas) {
    const etapas = tarjeta.dataset.etapas.split(" ");
    const cubre = tarjeta.dataset.necesidades.split(" ").filter(n => necesidades.includes(n)).length;
    const aplica = etapas.includes(etapa) && cubre > 0;
    tarjeta.hidden = !(aplica || todos);
    tarjeta.classList.toggle("fondosFuera", todos && !aplica);
    // Los programas generales (asesoría, buscador) van después de los específicos.
    const general = tarjeta.dataset.general === "true";
    tarjeta.style.order = aplica ? String((general ? 0 : -10) - cubre) : "1";
    if (aplica) visibles += 1;
  }
  q("[data-fondos-conteo]").textContent = visibles
    ? `${visibles} ${visibles === 1 ? "programa calza" : "programas calzan"} con tu negocio.`
    : "Ningún programa calza con lo que marcaste. Prueba otra necesidad o mira todos los programas.";
}

async function borrador(id) {
  if (preparandoBorrador) return;
  const caja = q(".fondosBorrador");
  const titulo = caja.querySelector("[data-fondos-titulo]");
  const estado = caja.querySelector("[data-fondos-modo]");
  const resultado = caja.querySelector("[data-fondos-resultado]");
  const texto = caja.querySelector("[data-fondos-texto]");
  preparandoBorrador = true;
  bloquearBorradores(true);
  caja.hidden = false;
  titulo.textContent = "Preparando borrador…";
  estado.textContent = "";
  resultado.hidden = true;
  texto.value = "";
  try {
    const respuesta = await sipi("sipi_borrador_fondos", {id, negocio: negocio()});
    if (!caja.isConnected || caja.hidden) return;
    if (respuesta.ok) {
      titulo.textContent = respuesta.titulo;
      texto.value = respuesta.texto;
      estado.textContent = "Generado con una plantilla a partir de tus datos (sin IA).";
      resultado.hidden = false;
    } else {
      titulo.textContent = "No pudimos preparar el borrador";
      estado.textContent = respuesta.error;
    }
    caja.scrollIntoView({behavior: "smooth", block: "start"});
    (respuesta.ok ? texto : estado).focus({preventScroll: true});
  } finally {
    preparandoBorrador = false;
    bloquearBorradores(false);
  }
}

panel.addEventListener("change", event => {
  if (enFondos() && event.target.closest(".fondosFiltro, .fondosTodos")) filtrar();
});

panel.addEventListener("click", event => {
  if (!enFondos()) return;
  const boton = event.target.closest("button");
  if (!boton) return;
  if (boton.dataset.fondosBorrador && event.detail <= 1) borrador(boton.dataset.fondosBorrador);
  if ("fondosCerrar" in boton.dataset) q(".fondosBorrador").hidden = true;
  if ("fondosCopiar" in boton.dataset) {
    const texto = q("[data-fondos-texto]");
    const estado = q("[data-fondos-modo]");
    const avisar = mensaje => {
      if (!preparandoBorrador && texto.value && !texto.closest(".fondosBorrador").hidden) {
        estado.textContent = mensaje;
      }
    };
    const seleccionar = () => { texto.select(); avisar("Selecciona y copia con Ctrl+C."); };
    if (navigator.clipboard?.writeText) {
      navigator.clipboard.writeText(texto.value).then(() => avisar("Texto copiado."), seleccionar);
    } else {
      seleccionar();
    }
  }
});

new MutationObserver(() => {
  if (!enFondos() || !q(".fondosPrograma")) return;
  filtrar();
  bloquearBorradores(preparandoBorrador);
}).observe(panel, {childList: true});
