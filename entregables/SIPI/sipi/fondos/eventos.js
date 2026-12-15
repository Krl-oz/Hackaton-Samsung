// Fondos y subsidios: filtro por etapa y necesidad, y borrador de postulación.
// Usa delegación sobre el panel persistente y solo actúa en la vista "fondos".
const enFondos = () => panel.dataset.vista === "fondos";
const q = selector => panel.querySelector(selector);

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

async function borrador(id, conIA = false) {
  const caja = q(".fondosBorrador");
  const texto = q("[data-fondos-texto]");
  caja.hidden = false;
  q("[data-fondos-titulo]").textContent = "Preparando borrador…";
  texto.value = "";
  try {
    const resultado = conIA ? await sipi("fondos_claude", {id, negocio: negocio()}) : await server.borrador_postulacion(id, negocio());
    if (!caja.isConnected) return;
    if (conIA && !resultado.ok) {
      q("[data-fondos-titulo]").textContent = "No se generó la postulación";
      q("[data-fondos-modo]").textContent = resultado.error;
      return;
    }
    q("[data-fondos-titulo]").textContent = resultado.titulo;
    texto.value = resultado.texto;
    q("[data-fondos-modo]").textContent = resultado.modo === "plantilla"
      ? "Generado con una plantilla a partir de tus datos (sin IA)."
      : "Redactado con IA a partir de tus datos. Revísalo antes de usarlo.";
  } catch (error) {
    q("[data-fondos-titulo]").textContent = "No pudimos preparar el borrador";
    texto.value = "Inténtalo de nuevo en unos segundos.";
  }
  caja.scrollIntoView({behavior: "smooth", block: "start"});
  texto.focus({preventScroll: true});
}

panel.addEventListener("change", event => {
  if (enFondos() && event.target.closest(".fondosFiltro, .fondosTodos")) filtrar();
});

panel.addEventListener("click", event => {
  if (!enFondos()) return;
  const boton = event.target.closest("button");
  if (!boton) return;
  if (boton.dataset.fondosIa) borrador(boton.dataset.fondosIa, true);
  if (boton.dataset.fondosBorrador) borrador(boton.dataset.fondosBorrador);
  if ("fondosCerrar" in boton.dataset) q(".fondosBorrador").hidden = true;
  if ("fondosCopiar" in boton.dataset) {
    const texto = q("[data-fondos-texto]");
    const avisar = mensaje => { q("[data-fondos-modo]").textContent = mensaje; };
    const seleccionar = () => { texto.select(); avisar("Selecciona y copia con Ctrl+C."); };
    if (navigator.clipboard?.writeText) {
      navigator.clipboard.writeText(texto.value).then(() => avisar("Texto copiado."), seleccionar);
    } else {
      seleccionar();
    }
  }
});

new MutationObserver(() => { if (enFondos() && q(".fondosPrograma")) filtrar(); })
  .observe(panel, {childList: true});
