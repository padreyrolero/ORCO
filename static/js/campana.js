"use strict";
// Módulo Campaña de O.R.C.O.: árbol de la carpeta de campañas, editor con vista enriquecida, propiedades y enlaces.
const $ = id => document.getElementById(id);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
orcoPintarIconos();

let NOTAS = [], ADJ = [], actual = null, ed = null, sucia = false, tGuardar = 0, guardando = false, modo = "editar";
const ACCESOS = [["CAMPANA", "Campaña", "book-open"], ["SESION_ACTUAL", "Sesión actual", "calendar"], ["SESION_SIGUIENTE", "Siguiente sesión", "calendar"],
  ["PJS", "Personajes", "users"], ["PNJS", "PNJ", "users"], ["Diario de viaje", "Diario de viaje", "footprints"]];
let abiertas = new Set(); try { abiertas = new Set(JSON.parse(localStorage.getItem("orco.carpetas") || "[]")); } catch {}

function estado(txt, error) { $("orcoEstado").textContent = txt; $("orcoEstadoC").classList.toggle("error", !!error); }
async function api(url, opts = {}) {
  const r = await fetch(url, { headers: { "Content-Type": "application/json" }, ...opts });
  const j = await r.json().catch(() => ({}));
  if (!r.ok && r.status !== 409) throw new Error(j.error || j.description || r.statusText);
  return { status: r.status, ...j };
}
const carpetaDe = ruta => ruta.includes("/") ? ruta.slice(0, ruta.lastIndexOf("/")) : "";

// ── frontmatter: el editor lleva el cuerpo; las propiedades, el YAML
function partir(texto) {
  const m = /^---\n([\s\S]*?)\n---\n?/.exec(texto);
  return m ? { fm: m[1], cuerpo: texto.slice(m[0].length).replace(/^\n/, "") } : { fm: "", cuerpo: texto };
}
const juntar = () => { const fm = $("props").value.trim(); return (fm ? `---\n${fm}\n---\n\n` : "") + ed.texto(); };
function pintarChips() {
  const fm = $("props").value.split("\n").map(l => /^([\w\-áéíóúñ]+):\s*(.+)$/i.exec(l)).filter(Boolean);
  $("chips").innerHTML = fm.slice(0, 12).map(([, k, v]) => `<span><b>${esc(k)}</b>${esc(v.replace(/^"|"$/g, ""))}</span>`).join("");
}

// ── árbol
async function cargarArbol() {
  const j = await api("/api/campana/arbol");
  NOTAS = j.notas; ADJ = j.adjuntos; $("raizNombre").textContent = j.raiz; pintarArbol(); pintarAccesos();
}
function pintarArbol() {
  const raiz = { carpetas: {}, notas: [] };
  for (const n of NOTAS) {
    const partes = n.ruta.split("/"); let nodo = raiz;
    for (const p of partes.slice(0, -1)) nodo = (nodo.carpetas[p] ||= { carpetas: {}, notas: [] });
    nodo.notas.push(n);
  }
  const html = (nodo, base) => Object.keys(nodo.carpetas).sort((a, b) => a.localeCompare(b, "es")).map(c => {
    const ruta = base ? base + "/" + c : c, abierta = abiertas.has(ruta);
    return `<button class="carpeta" data-carpeta="${esc(ruta)}">${orcoIco(abierta ? "chevron-down" : "chevron-right")}${orcoIco(abierta ? "folder-open" : "folder")}${esc(c)}</button>`
      + (abierta ? `<div class="hijos">${html(nodo.carpetas[c], ruta)}</div>` : "");
  }).join("") + nodo.notas.sort((a, b) => a.nombre.localeCompare(b.nombre, "es")).map(n =>
    `<button data-ruta="${esc(n.ruta)}"${actual && actual.ruta === n.ruta ? ' aria-current="true"' : ""}>${orcoIco("file-text")}${esc(n.nombre)}</button>`).join("");
  $("arbol").innerHTML = html(raiz, "");
}
$("arbol").addEventListener("click", e => {
  const b = e.target.closest("button"); if (!b) return;
  if (b.dataset.carpeta) { const c = b.dataset.carpeta; abiertas.has(c) ? abiertas.delete(c) : abiertas.add(c); try { localStorage.setItem("orco.carpetas", JSON.stringify([...abiertas])); } catch {} return pintarArbol(); }
  abrir(b.dataset.ruta);
});
function campanaDe(ruta) {                                    // la carpeta con CAMPANA.md más cercana hacia arriba
  for (let c = carpetaDe(ruta || ""); ; c = carpetaDe(c)) {
    if (NOTAS.some(n => n.ruta === (c ? c + "/" : "") + "CAMPANA.md")) return c;
    if (!c) return null;
  }
}
function pintarAccesos() {
  const c = actual && campanaDe(actual.ruta), cont = $("accesos");
  if (c === null || c === undefined) {                       // sin campaña abierta: las campañas que hay
    const camps = NOTAS.filter(n => n.nombre === "CAMPANA" && !/(^|\/)archivo/i.test(n.ruta));
    cont.innerHTML = camps.length ? `<div class="cab"><span>Campañas</span></div>` + camps.map(n => `<button data-ruta="${esc(n.ruta)}">${orcoIco("book-open")}${esc(carpetaDe(n.ruta).split("/").pop())}</button>`).join("") : "";
  } else {
    cont.innerHTML = `<div class="camp">${orcoIco("book-open")}${esc(c.split("/").pop())}</div>` + ACCESOS.map(([f, nom, ic]) => {
      const ruta = (c ? c + "/" : "") + f + ".md"; if (!NOTAS.some(n => n.ruta === ruta)) return "";
      return `<button data-ruta="${esc(ruta)}"${actual.ruta === ruta ? ' aria-current="true"' : ""}>${orcoIco(ic)}${nom}</button>`;
    }).join("");
  }
  cont.querySelectorAll("button[data-ruta]").forEach(b => b.onclick = () => abrir(b.dataset.ruta));
}

// ── abrir y guardar
function editor() {
  if (ed) return ed;
  ed = OrcoEditor.crear($("editor"), {
    texto: "", notas: () => NOTAS.map(n => n.nombre), abrir: abrirEnlace,
    urlArchivo: n => "/api/campana/archivo?ruta=" + encodeURIComponent(/^https?:/.test(n) ? n : (n.includes("/") || !actual ? n : (carpetaDe(actual.ruta) ? carpetaDe(actual.ruta) + "/" : "") + n)),
    cambio: () => { if (actual && !actual.cargando) programarGuardado(); },
  });
  return ed;
}
async function abrir(ruta, { sinHistoria } = {}) {
  if (!ruta) return;
  if (sucia) await guardar();
  try {
    const j = await api("/api/campana/nota?ruta=" + encodeURIComponent(ruta));
    const { fm, cuerpo } = partir(j.texto);
    actual = { ruta: j.ruta, mtime: j.mtime, cargando: true };
    editor().poner(cuerpo); $("props").value = fm; pintarChips(); actual.cargando = false; sucia = false;
    $("vacio").hidden = true; ponerModo(modo);
    const partes = j.ruta.split("/"); $("miga").innerHTML = `${esc(partes.slice(0, -1).join(" › "))}${partes.length > 1 ? " › " : ""}<b>${esc(partes.at(-1).replace(/\.md$/, ""))}</b>`;
    document.title = partes.at(-1).replace(/\.md$/, "") + " · O.R.C.O.";
    let c = ""; for (const p of partes.slice(0, -1)) { c = c ? c + "/" + p : p; abiertas.add(c); }
    pintarArbol(); pintarAccesos(); entrantes(); estado("Abierta");
    if (!sinHistoria) history.replaceState(null, "", "#" + encodeURIComponent(j.ruta));
    if (modo === "editar") ed.foco();
  } catch (e) { estado("No se pudo abrir: " + e.message, true); }
}
function programarGuardado() { sucia = true; estado("Sin guardar…"); clearTimeout(tGuardar); tGuardar = setTimeout(guardar, 900); }
async function guardar(forzar) {
  if (!actual || guardando || (!sucia && !forzar)) return;
  guardando = true; clearTimeout(tGuardar);
  try {
    const j = await api("/api/campana/nota", { method: "PUT", body: JSON.stringify({ ruta: actual.ruta, texto: juntar(), mtime: actual.mtime, forzar: !!forzar }) });
    if (j.status === 409) { conflicto(j); return; }
    actual.mtime = j.mtime; sucia = false; estado("Guardado");
  } catch (e) { estado("No se pudo guardar: " + e.message, true); }
  finally { guardando = false; }
}
function conflicto(j) {
  $("cNombre").textContent = actual.ruta.split("/").pop(); $("dConflicto").showModal(); estado("Conflicto: la nota cambió fuera", true);
  $("cSuya").onclick = () => { $("dConflicto").close(); const { fm, cuerpo } = partir(j.texto); actual.cargando = true; ed.poner(cuerpo); $("props").value = fm; pintarChips(); actual.cargando = false; actual.mtime = j.mtime; sucia = false; estado("Cargada la otra versión"); };
  $("cMia").onclick = () => { $("dConflicto").close(); actual.mtime = j.mtime; guardar(true); };
}
$("props").addEventListener("input", () => { pintarChips(); if (actual) programarGuardado(); });
addEventListener("keydown", e => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") { e.preventDefault(); guardar(); }
  if ((e.ctrlKey || e.metaKey) && e.altKey && e.key.toLowerCase() === "n") { e.preventDefault(); abrirNueva(); }
});
addEventListener("beforeunload", e => { if (sucia && actual) { fetch("/api/campana/nota", { method: "PUT", keepalive: true, headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ruta: actual.ruta, texto: juntar(), mtime: actual.mtime }) }); } });
// si Obsidian cambia la nota abierta y aquí no hay nada pendiente, se recarga sola
setInterval(async () => {
  if (!actual || sucia || guardando || document.hidden) return;
  try { const j = await api("/api/campana/nota?ruta=" + encodeURIComponent(actual.ruta));
    if (Math.abs(j.mtime - actual.mtime) > .001) { const { fm, cuerpo } = partir(j.texto); actual.cargando = true; ed.poner(cuerpo); $("props").value = fm; pintarChips(); actual.cargando = false; actual.mtime = j.mtime; if (modo === "leer") ponerModo("leer"); estado("Actualizada desde fuera"); } } catch {}
}, 6000);

// ── enlaces [[...]]
function resolver(nombre) {
  const n = nombre.toLowerCase().replace(/\.md$/, ""), aqui = actual ? carpetaDe(actual.ruta) : "";
  const cand = NOTAS.filter(x => x.nombre.toLowerCase() === n || x.ruta.toLowerCase().replace(/\.md$/, "").endsWith("/" + n) || x.ruta.toLowerCase() === n + ".md");
  return cand.find(x => carpetaDe(x.ruta) === aqui) || cand[0];
}
async function abrirEnlace(nombre) {
  const n = resolver(nombre); if (n) return abrir(n.ruta);
  if (!confirm(`«${nombre}» no existe todavía. ¿Crear la nota en esta carpeta?`)) return;
  const j = await api("/api/campana/nueva", { method: "POST", body: JSON.stringify({ carpeta: actual ? carpetaDe(actual.ruta) : "", nombre, plantilla: "vacia" }) });
  await cargarArbol(); abrir(j.ruta);
}
async function entrantes() {
  $("entrantes").innerHTML = '<p class="nota">Buscando…</p>'; $("numEnlaces").textContent = "";
  try { const j = await api("/api/campana/enlaces?ruta=" + encodeURIComponent(actual.ruta));
    $("numEnlaces").textContent = j.enlaces.length || "";
    $("entrantes").innerHTML = j.enlaces.length ? j.enlaces.map(x => `<button data-ruta="${esc(x.ruta)}">${esc(x.nombre)} <small style="display:inline">· ${esc(carpetaDe(x.ruta).split("/").slice(-2).join("/"))}</small><small>${esc(x.contexto)}</small></button>`).join("") : '<p class="nota">Ninguna nota enlaza aquí.</p>';
    $("entrantes").querySelectorAll("button").forEach(b => b.onclick = () => abrir(b.dataset.ruta));
  } catch { $("entrantes").innerHTML = '<p class="nota">—</p>'; }
}

// ── modos editar / leer
function ponerModo(m) {
  modo = m; $("modoEditar").setAttribute("aria-pressed", String(m === "editar")); $("modoLeer").setAttribute("aria-pressed", String(m === "leer"));
  if (!actual) return;
  $("editor").hidden = m !== "editar"; $("lectura").hidden = m !== "leer";
  if (m === "leer") $("lectura").innerHTML = OrcoEditor.leer(ed.texto(), { urlArchivo: n => "/api/campana/archivo?ruta=" + encodeURIComponent(n) });
}
$("modoEditar").onclick = () => { ponerModo("editar"); ed && ed.foco(); };
$("modoLeer").onclick = () => ponerModo("leer");
$("lectura").addEventListener("click", e => { const a = e.target.closest('a[href^="#nota:"]'); if (!a) return; e.preventDefault(); abrirEnlace(decodeURIComponent(a.getAttribute("href").slice(6))); });

// ── proyectar en la pantalla de jugadores: lo seleccionado o la nota entera (sin propiedades)
$("proyectar").onclick = async () => {
  if (!actual) return estado("Abre una nota primero", true);
  const v = ed.view, sel = v.state.selection.main, trozo = sel.empty ? ed.texto() : v.state.sliceDoc(sel.from, sel.to);
  const titulo = actual.ruta.split("/").pop().replace(/\.md$/, "");
  const html = OrcoEditor.leer(trozo, { urlArchivo: n => "/api/campana/archivo?ruta=" + encodeURIComponent(n) });
  try { await api("/api/screen/show-card", { method: "POST", body: JSON.stringify({ title: sel.empty ? titulo : "", html }) }); estado(sel.empty ? "Nota proyectada" : "Selección proyectada"); }
  catch (e) { estado("No se pudo proyectar: " + e.message, true); }
};

// ── búsqueda
let tBuscar = 0;
$("buscar").addEventListener("input", () => { clearTimeout(tBuscar); tBuscar = setTimeout(async () => {
  const q = $("buscar").value.trim(); if (q.length < 2) return ($("resultados").hidden = true);
  const j = await api("/api/campana/buscar?q=" + encodeURIComponent(q));
  $("resultados").hidden = false;
  $("resultados").innerHTML = j.resultados.length ? j.resultados.map(r => `<button data-ruta="${esc(r.ruta)}">${esc(r.nombre)}<small>${esc(r.contexto || carpetaDe(r.ruta))}</small></button>`).join("") : '<p class="nota">Nada.</p>';
  $("resultados").querySelectorAll("button").forEach(b => b.onclick = () => { $("resultados").hidden = true; $("buscar").value = ""; abrir(b.dataset.ruta); });
}, 250); });

// ── nota nueva
function abrirNueva() {
  const carpetas = [...new Set(NOTAS.map(n => carpetaDe(n.ruta)))].sort((a, b) => a.localeCompare(b, "es"));
  $("nCarpeta").innerHTML = carpetas.map(c => `<option value="${esc(c)}">${esc(c || "(raíz)")}</option>`).join("");
  $("nCarpeta").value = actual ? carpetaDe(actual.ruta) : (carpetas[0] || "");
  $("nNombre").value = ""; $("nAviso").textContent = ""; $("dNueva").showModal(); $("nNombre").focus();
}
$("nuevaBtn").onclick = abrirNueva;
$("nCancelar").onclick = () => $("dNueva").close();
$("nCrear").onclick = async () => {
  const nombre = $("nNombre").value.trim(); if (!nombre) return ($("nAviso").textContent = "Ponle un nombre");
  try { const j = await api("/api/campana/nueva", { method: "POST", body: JSON.stringify({ carpeta: $("nCarpeta").value, nombre, plantilla: $("nPlantilla").value }) });
    $("dNueva").close(); await cargarArbol(); abrir(j.ruta); if (j.existia) estado("Ya existía: abierta"); }
  catch (e) { $("nAviso").textContent = e.message; }
};

// ── arranque: la nota del enlace (#ruta) o la última abierta
(async () => {
  try { await cargarArbol(); } catch (e) { return estado("No se pudo leer la carpeta de campañas: " + e.message, true); }
  const desdeUrl = decodeURIComponent(location.hash.slice(1));
  let ultima = ""; try { ultima = localStorage.getItem("orco.nota") || ""; } catch {}
  const ruta = [desdeUrl, ultima].find(r => r && NOTAS.some(n => n.ruta === r));
  if (ruta) abrir(ruta);
})();
addEventListener("hashchange", () => { const r = decodeURIComponent(location.hash.slice(1)); if (r && (!actual || r !== actual.ruta)) abrir(r, { sinHistoria: true }); });
setInterval(() => { if (actual) try { localStorage.setItem("orco.nota", actual.ruta); } catch {} }, 3000);
