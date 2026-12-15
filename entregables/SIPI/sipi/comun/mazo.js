// Mazo de swipe compartido. Se activa en cualquier pantalla que use {{ui.mazo('joven')}}
// o {{ui.mazo('pyme', oportunidad='ds-catalogo')}}. Los datos vienen de sipi/comun/acciones.py.
// Todo el texto se inserta con textContent: las ofertas las escriben usuarios.

const TIPOS = {empleo: "Empleo", practica: "Práctica", microproyecto: "Microproyecto pagado"};
const reduceMovimiento = () => matchMedia("(prefers-reduced-motion: reduce)").matches;

function el(tag, clase = "", texto = "") {
  const nodo = document.createElement(tag);
  if (clase) nodo.className = clase;
  if (texto) nodo.textContent = texto;
  return nodo;
}

function anillo(puntaje, tam = 72) {
  const n = puntaje ?? 0;
  const ns = "http://www.w3.org/2000/svg";
  const caja = el("span", "ring");
  caja.style.cssText = `width:${tam}px;height:${tam}px;font-size:${tam * 0.27}px;` +
    `--accent:${n >= 90 ? "#46efcd" : n >= 70 ? "#70b6ff" : "#b6a3ff"}`;
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", "0 0 64 64");
  svg.setAttribute("aria-hidden", "true");
  for (const lleno of [false, true]) {
    const c = document.createElementNS(ns, "circle");
    c.setAttribute("cx", "32"); c.setAttribute("cy", "32"); c.setAttribute("r", "28");
    if (lleno) { c.setAttribute("pathLength", "100"); c.setAttribute("stroke-dasharray", `${n} 100`); }
    svg.append(c);
  }
  const numero = el("b", "", puntaje == null ? "?" : String(n));
  if (puntaje != null) numero.append(el("small", "", "%"));
  caja.append(svg, numero);
  caja.setAttribute("role", "img");
  caja.setAttribute("aria-label", puntaje == null ? "Información insuficiente" : `${n} % de compatibilidad`);
  return caja;
}

// Sube el porcentaje en vivo, de `desde` a `hasta`.
function animarAnillo(caja, desde, hasta) {
  const nuevo = anillo(hasta, parseInt(caja.style.width, 10));
  caja.replaceWith(nuevo);
  if (reduceMovimiento() || desde == null || hasta == null) return nuevo;
  const numero = nuevo.querySelector("b");
  const arco = nuevo.querySelector("circle:last-child");
  const inicio = performance.now();
  const paso = ahora => {
    const t = Math.min(1, (ahora - inicio) / 900);
    const v = Math.round(desde + (hasta - desde) * (1 - (1 - t) ** 3));
    numero.firstChild.textContent = String(v);
    arco.setAttribute("stroke-dasharray", `${v} 100`);
    if (t < 1) requestAnimationFrame(paso);
  };
  requestAnimationFrame(paso);
  nuevo.classList.add("mazoSube");
  return nuevo;
}

function lista(items, clase) {
  const ul = el("ul", clase);
  for (const texto of items) ul.append(el("li", "", texto));
  return ul;
}

function tarjetaJoven(t) {
  const o = t.oportunidad;
  const card = el("article", "card mazoCarta");
  const cabeza = el("div", "row split");
  const titulo = el("div");
  titulo.append(el("span", "pill", TIPOS[o.tipo] ?? o.tipo), el("h3", "", o.titulo), el("small", "", t.pyme));
  cabeza.append(titulo, anillo(t.match.puntaje));
  card.append(cabeza, el("p", "mazoResumen", t.match.resumen));
  if (t.razones.length) {
    card.append(el("strong", "mazoSub", "Por qué calzas"), lista(t.razones, "mazoRazones"));
  }
  if (t.brecha) card.append(el("p", "mazoBrecha", `Te falta: ${t.brecha}`));
  const meta = [o.pago_clp ? `$${o.pago_clp.toLocaleString("es-CL")} CLP${o.tipo === "microproyecto" ? " (acordado)" : " al mes"}` : "",
                o.plazo_semanas ? `${o.plazo_semanas} semanas` : "", o.horas_semana ? `${o.horas_semana} h/semana` : ""];
  card.append(lista(meta.filter(Boolean), "tags"));
  return card;
}

function tarjetaPyme(t) {
  const card = el("article", "card mazoCarta");
  const cabeza = el("div", "row split");
  const titulo = el("div");
  titulo.append(el("span", "pill", "Perfil anónimo hasta el match"), el("h3", "", t.nombre), el("small", "", t.area));
  cabeza.append(titulo, anillo(t.match.puntaje));
  card.append(cabeza, el("p", "mazoResumen", t.match.resumen));
  const fuentes = {declarada: "declarada", evidencia: "con evidencia", revisada: "revisada por una pyme"};
  card.append(el("strong", "mazoSub", "Habilidades"),
    lista(Object.entries(t.habilidades).map(([h, f]) => `${h} · ${fuentes[f] ?? f}`), "tags"));
  if (t.brechas.length) card.append(el("p", "mazoBrecha", `Brechas: ${t.brechas.join(", ")}`));
  const pruebas = [...t.evidencias.map(e => `${e.titulo} (revisado por ${e.revisado_por})`), ...t.proyectos];
  if (pruebas.length) card.append(el("strong", "mazoSub", "Evidencias y proyectos"), lista(pruebas, "mazoRazones"));
  return card;
}

function iniciarMazo(raiz) {
  if (raiz.dataset.listo) return;
  raiz.dataset.listo = "1";
  const esJoven = raiz.dataset.mazo === "joven";
  const q = s => raiz.querySelector(s);
  const pila = q("[data-mazo-pila]");
  let tarjetas = [];
  let revisados = 0;
  let ocupado = false;

  const avisar = mensaje => {
    const conteo = q("[data-mazo-conteo]");
    conteo.textContent = mensaje;
    conteo.classList.add("mazoError");
  };

  function dibujar() {
    pila.replaceChildren();
    const conteo = q("[data-mazo-conteo]");
    conteo.classList.remove("mazoError");
    const hay = tarjetas.length > 0;
    for (const b of raiz.querySelectorAll("[data-mazo-decidir], [data-mazo-porque]")) b.disabled = !hay;
    if (!esJoven) {
      q("[data-mazo-lista]").hidden = !hay;
      q(".mazoAcciones").hidden = !hay;
      q(".mazoAyuda").hidden = !hay;
      if (!hay) {
        pila.hidden = false;
        pila.style.minHeight = "96px";
        q("[data-mazo-listado]").hidden = true;
      }
    }
    if (!hay) {
      conteo.textContent = esJoven ? "Viste todas las oportunidades." : (revisados ? "Ya revisaste las postulaciones disponibles." : "Aún no hay postulantes visibles.");
      pila.append(el("p", "mazoVacio", esJoven
        ? "Vuelve más tarde: cuando una pyme publique algo nuevo aparecerá aquí."
        : "Las tarjetas aparecen cuando alguien con perfil visible marca «Me interesa». La compatibilidad por sí sola no es una postulación."));
    } else {
      const n = tarjetas.length;
      const nombre = esJoven ? (n === 1 ? "oportunidad" : "oportunidades") : (n === 1 ? "candidato" : "candidatos");
      conteo.textContent = `${n} ${nombre} · ${n === 1 ? "según" : "ordenados por"} compatibilidad`;
      const carta = (esJoven ? tarjetaJoven : tarjetaPyme)(tarjetas[0]);
      if (tarjetas[1]) {
        const atras = (esJoven ? tarjetaJoven : tarjetaPyme)(tarjetas[1]);
        atras.classList.add("mazoAtras");
        atras.setAttribute("aria-hidden", "true");
        pila.append(atras);
      }
      pila.append(carta);
      arrastrable(carta);
    }
    const listado = q("[data-mazo-listado]");
    listado.replaceChildren(...tarjetas.map(t => {
      const li = el("li", "row split");
      li.append(el("span", "", `${t.nombre ?? t.oportunidad?.titulo} · ${t.match.resumen}`), anillo(t.match.puntaje, 44));
      return li;
    }));
  }

  async function cargar() {
    const r = esJoven
      ? await sipi("sipi_mazo_joven", {joven_id: raiz.dataset.joven})
      : await sipi("sipi_mazo_pyme", {oportunidad_id: raiz.dataset.oportunidad});
    if (!r.ok) return avisar(r.error);
    if (!raiz.isConnected) return;
    tarjetas = r.tarjetas;
    if (!esJoven) {
      revisados = r.revisados;
      const o = r.oportunidad;
      panel.querySelector("[data-titulo-oferta]").textContent = o.titulo;
      panel.querySelector("[data-alcance]").textContent = r.compatibles == null
        ? "Esta oferta no especifica habilidades obligatorias."
        : (r.compatibles === 1 ? "1 perfil visible cumple" : r.compatibles + " perfiles visibles cumplen")
          + " las habilidades obligatorias · " + o.obligatorias.join(", ");
    } else if (ofertaEnRevision) {
      const indice = tarjetas.findIndex(t => t.oportunidad.id === ofertaEnRevision);
      const volver = el("button","button ghost","Volver a postulantes de la pyme");
      volver.onclick = () => ir("matches");
      const cabecera = panel.querySelector("[data-vista-oferta]");
      const mensaje = el("p","",indice < 0
        ? "Ya respondiste a esta oferta o dejó de estar disponible."
        : "Vista Joven · Solo marca «Me interesa» si quieres postular con este perfil.");
      cabecera.append(mensaje,volver);
      cabecera.hidden = false;
      if (indice < 0) { raiz.hidden = true; return; }
      tarjetas = [tarjetas[indice]];
      const selector = panel.querySelector("[data-practica] select");
      if (selector) selector.dataset.preseleccion = ofertaEnRevision;
      if (selector?.options.length) selector.value = ofertaEnRevision;
      cabecera.scrollIntoView({block:"nearest"});
    }
    dibujar();
  }

  async function decidir(si) {
    const t = tarjetas[0];
    if (!t || ocupado) return;
    ocupado = true;
    const carta = pila.lastElementChild;
    carta?.classList.add(si ? "mazoSale-si" : "mazoSale-no");
    const r = await sipi("sipi_decidir", {
      joven_id: esJoven ? raiz.dataset.joven : t.joven_id,
      oportunidad_id: esJoven ? t.oportunidad.id : raiz.dataset.oportunidad,
      de: esJoven ? "joven" : "pyme", si,
    });
    await new Promise(fin => setTimeout(fin, reduceMovimiento() ? 0 : 260));
    ocupado = false;
    if (!r.ok) { carta?.classList.remove("mazoSale-si", "mazoSale-no"); return avisar(r.error); }
    tarjetas.shift();
    if (!esJoven) revisados++;
    if (esJoven && ofertaEnRevision === t.oportunidad.id && !r.match) {
      if (!raiz.isConnected) return;
      panel.querySelector("[data-vista-oferta] p").textContent = si
        ? "Registramos tu interés. Vuelve a la pyme para revisar la postulación."
        : "Pasaste esta oferta. No se registró una postulación.";
      raiz.hidden = true;
      return;
    }
    q("[data-mazo-explica]").hidden = true;
    dibujar();
    if (r.match) mostrarMatch(r.match);
    raiz.focus({preventScroll: true});
  }

  function mostrarMatch(ficha) {
    const dialogo = q("[data-mazo-match]");
    dialogo.dataset.match = ficha.match.id;
    q("[data-mazo-match-texto]").textContent = esJoven
      ? `${ficha.pyme} también dijo que sí a «${ficha.oportunidad}». Ya puedes ver el contacto.`
      : `${ficha.nombre} y ${ficha.pyme} dijeron que sí a «${ficha.oportunidad}». Ahora ves su nombre completo.`;
    dialogo.showModal();
  }

  async function porque() {
    const t = tarjetas[0];
    if (!t || !esJoven) return;
    const caja = q("[data-mazo-explica]");
    caja.hidden = false;
    q("[data-mazo-texto]").textContent = "Revisando tu compatibilidad…";
    q("[data-mazo-recursos]").replaceChildren();
    q("[data-mazo-modo]").textContent = "";
    const r = await sipi("sipi_explicar_match", {joven_id: raiz.dataset.joven, oportunidad_id: t.oportunidad.id});
    if (!r.ok) { q("[data-mazo-texto]").textContent = r.error; return; }
    const d = r.datos;
    q("[data-mazo-texto]").textContent = [d.explicacion, d.desconocido && `No sabemos aún: ${d.desconocido}.`]
      .filter(Boolean).join(" ");
    q("[data-mazo-modo]").textContent = r.modo_demo ? "Cálculo local · " + (r.motivo || "Claude no disponible") : "Explicación redactada con IA. El % no cambia.";
    for (const recurso of r.recursos) {
      const li = el("li", "card");
      const texto = el("div");
      texto.append(el("strong", "", recurso.titulo),
        el("small", "", `${recurso.institucion} · ${recurso.horas} h · ${recurso.costo}`),
        el("small", "", `Tarea práctica: ${recurso.tarea}`));
      const boton = el("button", "button ghost", "Marcar como completado");
      boton.addEventListener("click", () => completar(recurso.habilidad, boton));
      li.append(texto, boton);
      q("[data-mazo-recursos]").append(li);
    }
  }

  async function completar(habilidad, boton) {
    const t = tarjetas[0];
    boton.disabled = true;
    const r = await sipi("sipi_completar_curso", {joven_id: raiz.dataset.joven, habilidad, oportunidad_id: t.oportunidad.id});
    if (!r.ok) { boton.disabled = false; return avisar(r.error); }
    boton.textContent = `${habilidad}: declarada`;
    t.match = r.match;
    t.brecha = r.match.brecha_principal;
    t.razones = r.match.cumplidos.slice(0, 3);
    const nueva = tarjetaJoven(t);
    pila.lastElementChild.replaceWith(nueva);
    arrastrable(nueva);
    animarAnillo(nueva.querySelector(".ring"), r.antes, r.match.puntaje);
    q("[data-mazo-texto]").textContent = `¡Listo! Tu compatibilidad pasó de ${r.antes} % a ${r.match.puntaje} %.`;
  }

  function arrastrable(carta) {
    let x0 = null;
    carta.addEventListener("pointerdown", e => {
      if (e.target.closest("button, a")) return;
      x0 = e.clientX;
      carta.setPointerCapture(e.pointerId);
      carta.classList.add("mazoArrastre");
    });
    carta.addEventListener("pointermove", e => {
      if (x0 === null) return;
      const dx = e.clientX - x0;
      carta.style.transform = `translateX(${dx}px) rotate(${dx / 22}deg)`;
      carta.dataset.hacia = dx > 40 ? "si" : dx < -40 ? "no" : "";
    });
    const soltar = e => {
      if (x0 === null) return;
      const dx = e.clientX - x0;
      x0 = null;
      carta.classList.remove("mazoArrastre");
      carta.style.transform = "";
      carta.dataset.hacia = "";
      if (Math.abs(dx) > 110) decidir(dx > 0);
    };
    carta.addEventListener("pointerup", soltar);
    carta.addEventListener("pointercancel", soltar);
  }

  raiz.addEventListener("click", async event => {
    const b = event.target.closest("button");
    if (!b) return;
    if (b.dataset.mazoDecidir) decidir(b.dataset.mazoDecidir === "si");
    if ("mazoPorque" in b.dataset) porque();
    if ("mazoCerrar" in b.dataset) q("[data-mazo-explica]").hidden = true;
    if ("mazoLista" in b.dataset) {
      const ver = q("[data-mazo-listado]").hidden;
      q("[data-mazo-listado]").hidden = !ver;
      pila.hidden = ver;
      b.setAttribute("aria-pressed", String(ver));
      b.lastChild.textContent = ver ? "Ver como mazo" : "Ver como lista";
    }
    if ("mazoMatchCerrar" in b.dataset) q("[data-mazo-match]").close();
    if ("mazoAgendar" in b.dataset) {
      const dialogo = q("[data-mazo-match]");
      const r = await sipi("sipi_agendar", {match_id: dialogo.dataset.match, fecha_hora: q("[data-mazo-fecha]").value});
      q("[data-mazo-match-texto]").textContent = r.ok
        ? `Entrevista agendada para el ${new Date(r.match.entrevista).toLocaleString("es-CL", {dateStyle: "full", timeStyle: "short"})}`
        : r.error;
      if (r.ok) b.disabled = true;
    }
  });

  raiz.addEventListener("keydown", event => {
    if (event.target.closest("input, dialog") || event.altKey || event.ctrlKey || event.metaKey) return;
    if (event.key === "ArrowRight") { event.preventDefault(); decidir(true); }
    if (event.key === "ArrowLeft") { event.preventDefault(); decidir(false); }
  });

  cargar();
}

new MutationObserver(() => {
  for (const raiz of panel.querySelectorAll("[data-mazo]")) iniciarMazo(raiz);
}).observe(panel, {childList: true});
