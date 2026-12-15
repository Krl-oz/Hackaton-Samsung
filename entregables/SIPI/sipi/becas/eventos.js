// Becas y programas: filtra por interés y edad. Primero lo vigente, luego por confirmar y al final lo cerrado.
const enBecas = () => panel.dataset.vista === "becas";
const ORDEN = {"vigente": 0, "por-confirmar": 1, "cerrado": 2};

function filtrarBecas() {
  const intereses = [...panel.querySelectorAll(".becasFiltro [name=interes]:checked")].map(c => c.value);
  const edad = Number(panel.querySelector(".becasFiltro [name=edad]").value) || 0;
  let visibles = 0;
  for (const tarjeta of panel.querySelectorAll(".becasPrograma")) {
    const cubre = tarjeta.dataset.intereses.split(" ").some(i => intereses.includes(i));
    const edadOk = !edad || (edad >= Number(tarjeta.dataset.edadMin) && edad <= Number(tarjeta.dataset.edadMax));
    tarjeta.hidden = !(cubre && edadOk);
    tarjeta.style.order = String(ORDEN[tarjeta.dataset.estado] ?? 3);
    if (!tarjeta.hidden) visibles += 1;
  }
  panel.querySelector("[data-becas-conteo]").textContent = visibles
    ? `${visibles} ${visibles === 1 ? "programa calza" : "programas calzan"} contigo.`
    : "Ningún programa calza con lo que marcaste. Prueba con otra opción.";
}

panel.addEventListener("input", event => {
  if (enBecas() && event.target.closest(".becasFiltro")) filtrarBecas();
});

new MutationObserver(() => { if (enBecas() && panel.querySelector(".becasPrograma")) filtrarBecas(); })
  .observe(panel, {childList: true});
