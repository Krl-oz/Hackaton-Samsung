const textoJ = (contenedor, valor, tag="p") => {
  const n=document.createElement(tag);
  n.textContent=valor;
  contenedor.append(n);
};
async function consultarJ(zona, datos) {
  const estado=zona.querySelector("[role=status]");
  if (zona.getAttribute("aria-busy")==="true") return;
  zona.setAttribute("aria-busy","true");
  estado.textContent="Consultando a Claude…";
  const r=await sipi("joven_orientacion",datos);
  zona.removeAttribute("aria-busy");
  if (!zona.isConnected) return;
  estado.textContent=r.ok ? "Respuesta de Claude" : r.error;
  return r.ok ? r.datos : null;
}

new MutationObserver(async () => {
  const permiso=panel.querySelector("[data-recomendable]");
  if (permiso) {
    const estado=panel.querySelector("[data-permiso-estado]");
    const sincronizar=async datos=>{
      permiso.disabled=true;
      const r=await sipi("preferencias_talento",datos);
      if (!r.ok) {estado.textContent=r.error;return;}
      permiso.checked=r.permitir;
      permiso.disabled=false;
      estado.textContent=!r.visible ? "Tu perfil está oculto." : r.permitir
        ? "Puedes aparecer en recomendaciones en esta sesión." : "Solo aparecerás si postulas.";
    };
    permiso.onchange=()=>sincronizar({permitir:permiso.checked});
    await sincronizar({});
    return;
  }
  const chat=panel.querySelector("[data-consulta-joven]");
  if (chat) {
    const hilo=panel.querySelector("[data-hilo-joven]");
    const historial=[];
    chat.onsubmit=async ev=>{
      ev.preventDefault();
      const texto=chat.elements.texto.value.trim();
      const r=await consultarJ(chat,{tipo:"chat",texto,historial});
      if (!r) return;
      historial.push({de:"usuario",texto},{de:"asistente",texto:r.mensaje});
      if (historial.length>8) historial.splice(0,2);
      textoJ(hilo,texto,"strong");
      textoJ(hilo,r.mensaje);
      if (chat.elements.texto.value.trim()===texto) chat.reset();
    };
  }
  const cv=panel.querySelector("[data-cv-joven]");
  if (cv) cv.onsubmit=async ev=>{
    ev.preventDefault();
    const zona=cv.querySelector("[data-analisis]");
    zona.replaceChildren();
    const r=await consultarJ(cv,{tipo:"cv",texto:cv.elements.texto.value,consentimiento:cv.elements.permiso.checked});
    if (!r) return;
    textoJ(zona,"Evaluación del documento · "+r.puntaje+"/100","h3");
    for (const m of r.mejoras) {
      textoJ(zona,m.antes+" → "+m.despues,"strong");
      textoJ(zona,m.motivo);
    }
  };
  const lista=panel.querySelector("[data-mis-matches]");
  if (lista) {
    const r=await sipi("sipi_mis_matches");
    lista.textContent=!r.ok ? r.error : r.matches.length ? "" : "Todavía no hay coincidencias mutuas.";
    for (const f of r.matches || []) {
      textoJ(lista,f.pyme+" · "+f.oportunidad,"h3");
      textoJ(lista,f.match.entrevista ? "Entrevista · "+f.match.entrevista.replace("T"," ") : "Sin entrevista agendada");
      if (f.microproyecto) textoJ(lista,"Proyecto · "+f.microproyecto.estado.replaceAll("_"," "));
    }
  }
  const zona=panel.querySelector("[data-practica]");
  if (!zona) return;
  const puesto=zona.querySelector("select");
  const preparar=zona.querySelector("[data-preparar]");
  const form=zona.querySelector("form");
  const otra=zona.querySelector("[data-otra]");
  const feedback=zona.querySelector("[data-feedback]");
  const estado=zona.querySelector("[role=status]");
  preparar.disabled=true;
  const r=await sipi("joven_orientacion",{tipo:"puestos"});
  if (!r.ok || !r.puestos.length) {estado.textContent=r.error || "No hay ofertas activas.";return;}
  for (const o of r.puestos) puesto.add(new Option(o.titulo,o.id));
  if (puesto.dataset.preseleccion) puesto.value=puesto.dataset.preseleccion;
  preparar.disabled=false;
  let preguntas=[],indice=0;
  function mostrar(){
    feedback.replaceChildren();
    otra.hidden=true;
    form.reset();
    form.hidden=indice>=preguntas.length;
    if (!form.hidden) zona.querySelector("[data-pregunta]").textContent=preguntas[indice].texto;
  }
  puesto.onchange=()=>{preguntas=[];mostrar();estado.textContent="";};
  preparar.onclick=async()=>{
    if (zona.hasAttribute("aria-busy")) return;
    puesto.disabled=true;
    const d=await consultarJ(zona,{tipo:"preguntas",id:puesto.value});
    puesto.disabled=false;
    if (!d) return;
    preguntas=d.preguntas;
    indice=0;
    mostrar();
    if (!preguntas.length) estado.textContent="Claude no devolvió preguntas. Inténtalo otra vez.";
  };
  form.onsubmit=async ev=>{
    ev.preventDefault();
    if (zona.hasAttribute("aria-busy")) return;
    puesto.disabled=true;
    const d=await consultarJ(zona,{tipo:"evaluar",id:puesto.value,pregunta:preguntas[indice].texto,texto:form.elements.texto.value});
    puesto.disabled=false;
    if (!d) return;
    feedback.replaceChildren();
    for (const t of ["Puntaje · "+d.puntaje,d.bien,d.mejorar,"Respuesta sugerida · "+d.respuesta_modelo]) textoJ(feedback,t);
    otra.hidden=indice+1>=preguntas.length;
  };
  otra.onclick=()=>{if (!zona.hasAttribute("aria-busy")) {indice++;mostrar();}};
}).observe(panel,{childList:true});
