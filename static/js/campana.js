"use strict";
// Módulo Campaña de O.R.C.O.: árbol de notas del mundo; la nota con su título, sus propiedades (formulario) y su texto,
// que se edita en Visual (TipTap), Markdown (en bruto, con la cabecera), Dividido (Markdown + vista) o se lee; a la derecha, sus relaciones.
const $ = id => document.getElementById(id);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
orcoPintarIconos();

let NOTAS = [], ADJ = [], CARPETAS = [], actual = null, sucia = false, tGuardar = 0, guardando = false;
let modo = "visual"; try { modo = localStorage.getItem("orco.modoNota") || "visual"; } catch {}
if (!["visual", "markdown", "dividido", "leer"].includes(modo)) modo = "visual";
const ACCESOS = [["CAMPANA", "Campaña", "book-open"], ["SESION_ACTUAL", "Sesión actual", "calendar"], ["SESION_SIGUIENTE", "Siguiente sesión", "calendar"],
  ["PJS", "Personajes", "users"], ["PNJS", "PNJ", "users"], ["Diario de campaña", "Diario de campaña", "footprints"], ["Diario de viaje", "Diario de viaje", "footprints"]];
let abiertas = new Set(); try { abiertas = new Set(JSON.parse(localStorage.getItem("orco.carpetas") || "[]")); } catch {}

function estado(txt, error) { $("orcoEstado").textContent = txt; $("orcoEstadoC").classList.toggle("error", !!error); }
async function api(url, opts = {}) {
  const r = await fetch(url, { headers: { "Content-Type": "application/json" }, ...opts });
  const j = await r.json().catch(() => ({}));
  if (!r.ok && r.status !== 409) throw new Error(j.error || j.description || r.statusText);
  return { status: r.status, ...j };
}
const carpetaDe = ruta => ruta.includes("/") ? ruta.slice(0, ruta.lastIndexOf("/")) : "";

// ── árbol
async function cargarArbol() {
  const j = await api("/api/campana/arbol");
  NOTAS = j.notas; ADJ = j.adjuntos; CARPETAS = j.carpetas || []; $("raizNombre").textContent = j.raiz; pintarArbol(); pintarAccesos(); pintarPersonajes();
}
function pintarArbol() {
  const raiz = { carpetas: {}, notas: [] };
  for (const c of CARPETAS) { let nodo = raiz; for (const p of c.split("/")) nodo = (nodo.carpetas[p] ||= { carpetas: {}, notas: [] }); }   // también las vacías
  for (const n of NOTAS) {
    const partes = n.ruta.split("/"); let nodo = raiz;
    for (const p of partes.slice(0, -1)) nodo = (nodo.carpetas[p] ||= { carpetas: {}, notas: [] });
    nodo.notas.push(n);
  }
  const esConfig = ruta => ruta === "Sistema";                  // la configuración del mundo (sistema, equipo, categorías): al final y con otro icono
  const html = (nodo, base) => Object.keys(nodo.carpetas).sort((a, b) => (esConfig(a) - esConfig(b)) || a.localeCompare(b, "es")).map(c => {
    const ruta = base ? base + "/" + c : c, abierta = abiertas.has(ruta), cfg = esConfig(ruta);
    return `<button class="carpeta${cfg ? " config" : ""}" data-carpeta="${esc(ruta)}"${cfg ? ' title="Configuración del mundo (sistema de juego, equipo, categorías de PNJ): no son notas de campaña. Se gestiona mejor desde Ajustes."' : ""}>${orcoIco(abierta ? "chevron-down" : "chevron-right")}${orcoIco(cfg ? "settings" : abierta ? "folder-open" : "folder")}${esc(cfg ? "Sistema (configuración)" : c)}</button>`
      + (abierta ? `<div class="hijos">${html(nodo.carpetas[c], ruta) || '<span class="vacia">vacía</span>'}</div>` : "");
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
    cont.innerHTML = `<div class="cab"><span>Campañas</span><button class="cab-mas" id="nuevaCampana" title="Crear una campaña en este mundo">${orcoIco("plus")}</button></div>`
      + (camps.length ? camps.map(n => `<button data-ruta="${esc(n.ruta)}">${orcoIco("book-open")}${esc(carpetaDe(n.ruta).split("/").pop())}</button>`).join("")
                      : `<p class="nota">Ninguna todavía. Con «+» creas una: su carpeta en Campañas/, con su CAMPANA.md, su grupo en el mapa y su diario.</p>`);
    $("nuevaCampana").onclick = nuevaCampana;
  } else {
    cont.innerHTML = `<div class="camp">${orcoIco("book-open")}${esc(c.split("/").pop())}</div>` + ACCESOS.map(([f, nom, ic]) => {
      const ruta = (c ? c + "/" : "") + f + ".md"; if (!NOTAS.some(n => n.ruta === ruta)) return "";
      return `<button data-ruta="${esc(ruta)}"${actual.ruta === ruta ? ' aria-current="true"' : ""}>${orcoIco(ic)}${nom}</button>`;
    }).join("");
  }
  cont.querySelectorAll("button[data-ruta]").forEach(b => b.onclick = () => abrir(b.dataset.ruta));
}

// ── Personajes del mundo: los PJ y PNJ (las fichas de sus carpetas), siempre a mano y con «+» para crear uno
let plegados = new Set(); try { plegados = new Set(JSON.parse(localStorage.getItem("orco.personajesPlegados") || "[]")); } catch {}
let TIPOS_PERS = [];                                         // los tipos de ficha de personaje del mundo (pj, pnj), con su carpeta
async function pintarPersonajes() {
  let j; try { j = await api("/api/campana/personajes"); } catch { return; }
  TIPOS_PERS = j.tipos || [];
  const cont = $("personajes");
  cont.innerHTML = j.tipos.length ? `<div class="cab"><span>Personajes</span></div>` + j.tipos.map(t => {
    const abierto = !plegados.has(t.tipo);
    return `<div class="pers-grupo"><div class="pers-cab"><button class="pers-tit" data-tipo="${t.tipo}">${orcoIco(abierto ? "chevron-down" : "chevron-right")}${esc(t.nombre)} <small>${t.notas.length}</small></button>`
      + `<button class="pers-mas" data-crear="${t.tipo}" title="Crear un ${esc(t.nombre.toLowerCase())} en ${esc(t.carpeta)}/">${orcoIco("plus")}</button></div>`
      + (abierto ? (t.notas.length ? t.notas.map(n => `<button class="pers" data-ruta="${esc(n.ruta)}"${actual && actual.ruta === n.ruta ? ' aria-current="true"' : ""}>${orcoIco("users")}${esc(n.nombre)}</button>`).join("")
                                   : `<p class="nota">Ninguno todavía.</p>`) : "") + "</div>";
  }).join("") : "";
  cont.querySelectorAll("button[data-ruta]").forEach(b => b.onclick = () => abrir(b.dataset.ruta));
  cont.querySelectorAll("button.pers-tit").forEach(b => b.onclick = () => { const t = b.dataset.tipo; plegados.has(t) ? plegados.delete(t) : plegados.add(t);
    try { localStorage.setItem("orco.personajesPlegados", JSON.stringify([...plegados])); } catch {} pintarPersonajes(); });
  cont.querySelectorAll("button[data-crear]").forEach(b => b.onclick = () => crearPersonaje(b.dataset.crear, j.tipos.find(t => t.tipo === b.dataset.crear)));
}
async function nuevaCampana() {
  const nombre = (prompt("Nombre de la campaña nueva:") || "").trim(); if (!nombre) return;
  try {
    const r = await fetch("/api/mundos/campanas/nueva", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ nombre }) });
    const d = await r.json().catch(() => ({}));
    if (!r.ok || d.error) throw new Error(d.error || r.statusText);
    await cargarArbol();
    const nota = NOTAS.find(n => n.nombre === "CAMPANA" && carpetaDe(n.ruta).split("/").pop().toLowerCase() === nombre.toLowerCase())
      || NOTAS.filter(n => n.nombre === "CAMPANA").find(n => carpetaDe(n.ruta).toLowerCase().includes(nombre.toLowerCase().slice(0, 6)));
    if (nota) abrir(nota.ruta);
    estado(`Campaña «${nombre}» creada`);
  } catch (e) { estado("No se pudo crear la campaña: " + e.message, true); }
}
async function crearPersonaje(tipo, info, dado) {
  const nombre = (dado || prompt(`Nombre del ${info.nombre.toLowerCase()} nuevo:`) || "").trim(); if (!nombre) return;
  try {
    const r = await fetch(tipo === "pj" ? "/api/players" : "/api/pnjs", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ nombre }) });
    const d = await r.json();
    if (!r.ok || d.error || d.success === false) throw new Error(d.error || r.statusText);
    await cargarArbol();
    const nota = NOTAS.find(n => n.ruta.startsWith(info.carpeta + "/") && n.nombre.toLowerCase() === nombre.toLowerCase())
      || NOTAS.find(n => n.ruta.startsWith(info.carpeta + "/") && n.nombre.toLowerCase().startsWith(nombre.toLowerCase().slice(0, 8)));
    if (nota) abrir(nota.ruta);
    estado(`${info.nombre} creado`);
  } catch (e) { estado("No se pudo crear: " + e.message, true); }
}

// ── la nota: cabecera YAML (propiedades) + cuerpo Markdown. La cabecera solo se reescribe si se tocan las propiedades.
function partir(texto) {
  const m = /^---\n([\s\S]*?)\n---[ \t]*\n?/.exec(texto);
  return m ? { fm: m[1], cuerpo: texto.slice(m[0].length).replace(/^\n/, "") } : { fm: "", cuerpo: texto };
}
const juntar = () => (actual.fm.trim() ? `---\n${actual.fm.replace(/\n+$/, "")}\n---\n\n` : "") + actual.cuerpo.replace(/\n*$/, "\n");
const urlArchivo = n => "/api/campana/archivo?ruta=" + encodeURIComponent(/^https?:/.test(n) ? n : (n.includes("/") || !actual ? n : (carpetaDe(actual.ruta) ? carpetaDe(actual.ruta) + "/" : "") + n));
const urlLectura = n => "/api/campana/archivo?ruta=" + encodeURIComponent(n);
function leerProps(fm) {
  if (!fm.trim()) return { props: {}, error: "" };
  try { const o = OrcoEditor.yaml.load(fm); return o && typeof o === "object" && !Array.isArray(o) ? { props: o, error: "" } : { props: null, error: "La cabecera no es una lista de propiedades." }; }
  catch (e) { return { props: null, error: "La cabecera tiene un error de YAML: corrígela en Markdown." }; }
}

// ── editores (se crean una vez)
let vis = null, cru = null;
function visual() {
  if (vis) return vis;
  vis = OrcoEditor.crearVisual($("visual"), { urlArchivo, abrir: abrirEnlace, cambio: () => {
    if (!actual || actual.cargando) return; actual.cuerpo = vis.texto(); programarGuardado(); pintarRelaciones();
  } });
  vis.editor.on("selectionUpdate", pintarHerr); vis.editor.on("transaction", pintarHerr);
  $("visual").addEventListener("click", e => {                 // pulsar la cabecera de un aviso: cambiar su título o su tipo
    const t = e.target.closest(".aviso-t"); if (!t) return;
    const d = OrcoEditor.datosAviso(vis, t.parentElement); if (!d) return;
    const titulo = prompt(`Título del aviso (tipo «${d.attrs.tipo}»; para cambiar el tipo escribe «tipo: texto», p. ej. «warning: Cuidado»):`, d.attrs.titulo);
    if (titulo === null) return;
    const m = /^(\w+):\s*(.*)$/.exec(titulo.trim());
    OrcoEditor.cambiarAviso(vis, d.pos, m && OrcoEditor.TIPOS_AVISO.some(([t]) => t === m[1].toLowerCase()) ? { tipo: m[1].toLowerCase(), titulo: m[2] } : { titulo: titulo.trim() });
  });
  return vis;
}
function crudo() {
  if (cru) return cru;
  cru = OrcoEditor.crear($("crudo"), { crudo: true, texto: "", notas: () => NOTAS.map(n => n.nombre), abrir: abrirEnlace, urlArchivo,
    cambio: () => {
      if (!actual || actual.cargando) return;
      const { fm, cuerpo } = partir(cru.texto()); actual.fm = fm; actual.cuerpo = cuerpo; actual.visualViejo = true;
      programarGuardado(); pintarRelaciones(); if (modo === "dividido") previaLuego();
    } });
  return cru;
}
let tPrevia = 0;
const previaLuego = () => { clearTimeout(tPrevia); tPrevia = setTimeout(pintarPrevia, 250); };
function pintarPrevia() { $("previa").innerHTML = OrcoEditor.leer(actual ? actual.cuerpo : "", { urlArchivo: urlLectura }); }

// ── propiedades como formulario (con los campos del sistema si la nota es una ficha)
async function cargarEsquema() {
  actual.esquema = null;
  try { const j = await api("/api/campana/esquema?ruta=" + encodeURIComponent(actual.ruta)); if (j.tipo) actual.esquema = j; } catch {}
}
// texto editable de una propiedad; null = valor compuesto (objeto o lista de objetos), que solo se edita en Markdown
const valorTexto = v => v == null ? "" : Array.isArray(v) ? (v.some(x => x && typeof x === "object") ? null : v.join(", ")) : typeof v === "object" ? null : String(v);
function pintarProps() {
  const { props, error } = leerProps(actual.fm), form = $("propsForm"), solo = modo === "leer";
  $("propsTipo").textContent = actual.esquema ? "· ficha de " + actual.esquema.nombre.toLowerCase() : "";
  $("propsAviso").textContent = error; $("propsAviso").classList.remove("ok"); $("propsMas").hidden = solo || !props;
  form.replaceChildren();
  if (!props) return;
  const filas = [], vistas = new Set();
  for (const c of (actual.esquema ? actual.esquema.campos : [])) { filas.push({ clave: c.clave, nombre: c.nombre, tipo: c.tipo, opciones: c.opciones, grupo: c.grupo, formula: c.formula }); vistas.add(c.clave); }
  for (const k of Object.keys(props)) if (!vistas.has(k)) filas.push({ clave: k, nombre: k, tipo: Array.isArray(props[k]) ? "lista" : typeof props[k] === "number" ? "number" : "text", libre: true });
  if (!filas.length) { form.append(Object.assign(document.createElement("p"), { className: "nota", textContent: solo ? "Sin propiedades." : "Sin propiedades. Añade una con «+ Propiedad»." })); return; }
  const cars = new Map(((actual.esquema || {}).caracteristicas || []).map(c => [c.clave, c]));
  if (!solo && [...cars.values()].some(c => c.tirada)) {                // tirar las características de la ficha (3d6, 4d6kh3…)
    const b = document.createElement("button"); b.type = "button"; b.className = "props-tirar";
    b.textContent = "🎲 Tirar características"; b.title = "Según el sistema: " + [...new Set([...cars.values()].map(c => c.tirada).filter(Boolean))].join(", ");
    b.onclick = () => tirarCaracteristicas([...cars.keys()]); form.append(b);
  }
  if (!solo && actual.esquema && actual.esquema.tipo === "pj") {           // la ficha completa para imprimir (la misma que en la Mesa)
    const slug = actual.ruta.split("/").pop().replace(/\.md$/i, "");
    const b = document.createElement("button"); b.type = "button"; b.className = "props-tirar";
    b.textContent = "📄 Imprimir ficha"; b.title = "La ficha completa del PJ, lista para imprimir";
    b.onclick = () => open("/sheet/player/" + encodeURIComponent(slug), "fichaJugador-" + slug); form.append(b);
  }
  let grupo = null;
  for (const f of filas) {
    if (!solo && f.grupo && f.grupo !== grupo) { grupo = f.grupo; form.append(Object.assign(document.createElement("div"), { className: "props-grupo", textContent: grupo })); }
    const v = props[f.clave], txt = valorTexto(v);
    if (solo && (v == null || v === "")) continue;
    const fila = document.createElement("label"); fila.className = "prop";
    const et = document.createElement("span"); et.className = "prop-k"; et.textContent = f.nombre; et.title = f.clave;
    let campo;
    if (f.tipo === "calc") {                                        // calculado: no se escribe, sale de la fórmula (se pide abajo)
      campo = document.createElement("span"); campo.className = "prop-v prop-calc"; campo.dataset.calc = f.clave;
      campo.textContent = txt || "…"; campo.title = "Calculado: " + (f.formula || "");
    }
    else if (solo) { campo = document.createElement("span"); campo.className = "prop-v"; campo.textContent = txt ?? JSON.stringify(v); }
    else if (txt === null) { campo = document.createElement("span"); campo.className = "prop-v tenue";
      campo.textContent = Array.isArray(v) ? `(lista de ${v.length}: edítala en Markdown)` : "(valor compuesto: edítalo en Markdown)"; }
    else if (f.tipo === "select" && f.opciones && f.opciones.length) {
      campo = document.createElement("select");
      for (const o of ["", ...f.opciones]) campo.append(new Option(o || "—", o, false, String(o) === txt));
    } else if (f.tipo === "textarea") { campo = document.createElement("textarea"); campo.rows = 2; campo.value = txt; }
    else { campo = document.createElement("input"); campo.type = f.tipo === "number" ? "number" : "text"; campo.step = "any"; campo.value = txt;
      if (f.tipo === "lista") campo.placeholder = "valores separados por comas"; }
    if (!solo && txt !== null && f.tipo !== "calc") campo.addEventListener("change", () => ponerProp(f, campo.value));
    fila.append(et, campo);
    const car = cars.get(f.clave);
    if (car && Object.keys(car.mods).length) {                       // el modificador de la característica, al lado del valor
      const m = document.createElement("span"); m.className = "prop-mod"; m.title = "Modificador";
      const pinta = x => { const n = car.mods[String(parseInt(x, 10))]; m.textContent = n === undefined ? "" : (n > 0 ? "+" : n < 0 ? "−" : "±") + Math.abs(n); };
      pinta(txt); if (!solo && campo.addEventListener) campo.addEventListener("input", () => pinta(campo.value));
      fila.append(m);
    }
    if (!solo && f.libre) { const x = document.createElement("button"); x.type = "button"; x.className = "prop-x"; x.title = "Quitar la propiedad"; x.textContent = "✕";
      x.onclick = e => { e.preventDefault(); if (confirm(`¿Quitar la propiedad «${f.clave}» de la nota?`)) ponerProp(f, null, true); }; fila.append(x); }
    form.append(fila);
  }
  if (form.querySelector(".prop-calc")) calcularProps(props);
}
let calcPeticion = 0;
/** Pide al servidor el valor de los campos calculados con las propiedades de ahora (aún sin guardar) y los pinta. */
async function calcularProps(props) {
  const n = ++calcPeticion, ruta = actual.ruta;
  let j;
  try { j = await api("/api/campana/calcular", { method: "POST", body: JSON.stringify({ ruta, props }) }); } catch { return; }
  if (n !== calcPeticion || !actual || actual.ruta !== ruta) return;   // ya se ha pedido otra o se ha cambiado de nota
  for (const el of $("propsForm").querySelectorAll(".prop-calc")) {
    const k = el.dataset.calc, v = (j.valores || {})[k], motivo = (j.fallos || {})[k];
    el.textContent = v != null && v !== "" ? String(v) : "—";
    el.classList.toggle("tenue", v == null || v === "");
    el.title = "Calculado" + (motivo ? ` (no se puede: ${motivo})` : "") + ": " + (((actual.esquema || {}).campos || []).find(c => c.clave === k) || {}).formula;
  }
}
async function tirarCaracteristicas(claves) {
  const { props } = leerProps(actual.fm); if (!props) return;
  if (claves.some(k => props[k] !== undefined && props[k] !== "") && !confirm("Esta ficha ya tiene características. ¿Tirarlas de nuevo y sustituirlas?")) return;
  let r;
  try { r = await api("/api/campana/tirar-caracteristicas", { method: "POST", body: JSON.stringify({ claves }) }); delete r.status; } catch (e) { alert("No se pudieron tirar: " + e.message); return; }
  const orden = claves.filter(k => r[k]);                          // en el orden del sistema (el servidor las da por orden alfabético)
  for (const k of orden) props[k] = r[k].valor;
  actual.fm = OrcoEditor.yaml.dump(props).replace(/\n$/, "");
  actual.crudoViejo = true; programarGuardado(); pintarProps();
  $("propsAviso").classList.add("ok");
  $("propsAviso").textContent = "Tirado: " + orden.map(k => [k, r[k]]).map(([k, t]) => `${((actual.esquema.caracteristicas || []).find(c => c.clave === k) || {}).corto || k} ${t.valor} ${t.detalle}`).join(" · ");
}
function ponerProp(f, valor, quitar) {
  const { props } = leerProps(actual.fm); if (!props) return;
  if (quitar || valor === "" || valor == null) delete props[f.clave];
  else if (f.tipo === "number" && valor.trim() !== "" && !isNaN(Number(valor))) props[f.clave] = Number(valor);
  else if (f.tipo === "lista") props[f.clave] = valor.split(",").map(x => x.trim()).filter(Boolean);
  else props[f.clave] = valor;
  actual.fm = Object.keys(props).length ? OrcoEditor.yaml.dump(props).replace(/\n$/, "") : "";
  actual.crudoViejo = true; programarGuardado(); pintarProps(); pintarRelaciones();
}
$("propsMas").onclick = () => {
  const k = (prompt("Nombre de la propiedad (sin espacios, p. ej. «lugar» o «facción»):") || "").trim().replace(/\s+/g, "_");
  if (!k) return;
  const { props } = leerProps(actual.fm); if (!props) return;
  if (k in props) return alert("Ya existe esa propiedad.");
  props[k] = ""; actual.fm = OrcoEditor.yaml.dump(props).replace(/\n$/, ""); actual.crudoViejo = true; programarGuardado(); pintarProps();
  setTimeout(() => [...$("propsForm").querySelectorAll(".prop")].find(l => l.querySelector(".prop-k").title === k)?.querySelector("input,select,textarea")?.focus(), 0);
};

// ── título = nombre del fichero (renombrar actualiza los [[enlaces]])
$("tituloNota").addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); e.target.blur(); } if (e.key === "Escape") { e.target.value = nombreDe(actual.ruta); e.target.blur(); } });
$("tituloNota").addEventListener("blur", async () => {
  if (!actual) return;
  const nuevo = $("tituloNota").value.trim(), viejo = nombreDe(actual.ruta);
  if (!nuevo || nuevo === viejo) { $("tituloNota").value = viejo; return; }
  if (sucia) await guardar();
  try {
    const j = await api("/api/campana/renombrar", { method: "POST", body: JSON.stringify({ ruta: actual.ruta, nombre: nuevo }) });
    if (j.status === 409) throw new Error(j.error || "ya existe");
    actual.ruta = j.ruta; actual.mtime = j.mtime; await cargarArbol(); pintarMiga(); history.replaceState(null, "", "#" + encodeURIComponent(j.ruta));
    estado(j.aviso ? "Renombrada; " + j.aviso : j.enlaces_cambiados ? `Renombrada; ${j.enlaces_cambiados} nota(s) con enlaces actualizados` : "Renombrada", !!j.aviso);
  } catch (e) { $("tituloNota").value = viejo; estado("No se pudo renombrar: " + e.message, true); }
});
const nombreDe = ruta => ruta.split("/").pop().replace(/\.md$/, "");
function pintarMiga() {
  const partes = actual.ruta.split("/");
  $("miga").innerHTML = `${esc(partes.slice(0, -1).join(" › "))}${partes.length > 1 ? " › " : ""}<b>${esc(nombreDe(actual.ruta))}</b>`;
  $("tituloNota").value = nombreDe(actual.ruta); document.title = nombreDe(actual.ruta) + " · O.R.C.O.";
}

// ── abrir y guardar
// ¿Cambiaría el modo Visual algo de esta nota al guardarla? (alineación de tablas, HTML, líneas en blanco seguidas…)
const normal = t => t.replace(/[ \t]+$/gm, "").replace(/\n{3,}/g, "\n\n").replace(/^\n+|\n+$/g, "");
function comprobarFidelidad() {
  if (!vis || modo !== "visual") return ($("aviso_visual").hidden = true);
  const fiel = normal(vis.texto()) === normal(actual.cuerpo);
  $("aviso_visual").hidden = fiel;
}
$("aviso_md").onclick = () => ponerModo("markdown");
function cargarEnVistas() {                                     // pone fm/cuerpo de «actual» en el modo que se ve
  actual.cargando = true;
  if (modo === "visual") { visual().poner(actual.cuerpo); actual.visualViejo = false; }
  if (modo === "markdown" || modo === "dividido") { crudo().poner(juntar()); actual.crudoViejo = false; }
  if (modo === "dividido") pintarPrevia();
  if (modo === "leer") $("lectura").innerHTML = OrcoEditor.leer(actual.cuerpo, { urlArchivo: urlLectura });
  actual.cargando = false;
  pintarProps(); pintarRelaciones(); comprobarFidelidad();
}
async function abrir(ruta, { sinHistoria } = {}) {
  if (!ruta) return;
  if (sucia) await guardar();
  try {
    const j = await api("/api/campana/nota?ruta=" + encodeURIComponent(ruta));
    const { fm, cuerpo } = partir(j.texto);
    actual = { ruta: j.ruta, mtime: j.mtime, fm, cuerpo, cargando: false };
    sucia = false; $("vacio").hidden = true;
    $("aviso_config").hidden = !/^Sistema\//.test(j.ruta);
    await cargarEsquema();
    ponerModo(modo, true);
    pintarMiga();
    let c = ""; for (const p of j.ruta.split("/").slice(0, -1)) { c = c ? c + "/" + p : p; abiertas.add(c); }
    pintarArbol(); pintarAccesos(); pintarPersonajes(); entrantes(); estado("Abierta");
    if (!sinHistoria) history.replaceState(null, "", "#" + encodeURIComponent(j.ruta));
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
function recargar(texto, mtime) { const { fm, cuerpo } = partir(texto); Object.assign(actual, { fm, cuerpo, mtime }); sucia = false; cargarEnVistas(); }
function conflicto(j) {
  $("cNombre").textContent = actual.ruta.split("/").pop(); $("dConflicto").showModal(); estado("Conflicto: la nota cambió fuera", true);
  $("cSuya").onclick = () => { $("dConflicto").close(); recargar(j.texto, j.mtime); estado("Cargada la otra versión"); };
  $("cMia").onclick = () => { $("dConflicto").close(); actual.mtime = j.mtime; guardar(true); };
}
addEventListener("keydown", e => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") { e.preventDefault(); guardar(); }
  if ((e.ctrlKey || e.metaKey) && e.altKey && e.key.toLowerCase() === "n") { e.preventDefault(); abrirNueva(); }
});
addEventListener("beforeunload", () => { if (sucia && actual) fetch("/api/campana/nota", { method: "PUT", keepalive: true, headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ruta: actual.ruta, texto: juntar(), mtime: actual.mtime }) }); });
setInterval(async () => {                                        // si Obsidian cambia la nota abierta y aquí no hay nada pendiente, se recarga sola
  if (!actual || sucia || guardando || document.hidden) return;
  try { const j = await api("/api/campana/nota?ruta=" + encodeURIComponent(actual.ruta));
    if (Math.abs(j.mtime - actual.mtime) > .001) { recargar(j.texto, j.mtime); estado("Actualizada desde fuera"); } } catch {}
}, 6000);

// ── modos: Visual, Markdown, Dividido, Leer
function ponerModo(m, cargar) {
  const antes = modo; modo = m;
  try { localStorage.setItem("orco.modoNota", m); } catch {}
  document.querySelectorAll(".pest button[data-modo]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.modo === m)));
  document.body.dataset.modo = m;
  if (!actual) return;
  $("nota").hidden = !(m === "visual" || m === "leer");
  $("visual").hidden = m !== "visual"; $("lectura").hidden = m !== "leer";
  $("crudo").hidden = !(m === "markdown" || m === "dividido"); $("previa").hidden = m !== "dividido";
  $("herr").hidden = m !== "visual";
  if (cargar) return cargarEnVistas();
  actual.cargando = true;
  if (m === "visual" && (actual.visualViejo || !vis)) { visual().poner(actual.cuerpo); actual.visualViejo = false; }
  if ((m === "markdown" || m === "dividido") && (actual.crudoViejo || !cru || antes === "visual" || antes === "leer")) { crudo().poner(juntar()); actual.crudoViejo = false; }
  if (m === "dividido") pintarPrevia();
  if (m === "leer") $("lectura").innerHTML = OrcoEditor.leer(actual.cuerpo, { urlArchivo: urlLectura });
  actual.cargando = false;
  pintarProps(); comprobarFidelidad();
  if (m === "visual") vis.foco(); else if (m !== "leer") cru.foco();
}
document.querySelectorAll(".pest button[data-modo]").forEach(b => b.onclick = () => ponerModo(b.dataset.modo));
$("lectura").addEventListener("click", e => { const a = e.target.closest('a[href^="#nota:"]'); if (!a) return; e.preventDefault(); abrirEnlace(decodeURIComponent(a.getAttribute("href").slice(6))); });
$("previa").addEventListener("click", e => { const a = e.target.closest('a[href^="#nota:"]'); if (!a) return; e.preventDefault(); abrirEnlace(decodeURIComponent(a.getAttribute("href").slice(6))); });

// ── barra de herramientas del modo Visual
$("hAviso").append(...OrcoEditor.TIPOS_AVISO.map(([v, t]) => new Option(t, v)));
$("herr").addEventListener("mousedown", e => { if (e.target.closest("button")) e.preventDefault(); });   // no perder la selección
$("herr").addEventListener("click", e => {
  const b = e.target.closest("button[data-a]"); if (!b || !vis) return;
  const a = b.dataset.a;
  if (a === "enlace") return pedirEnlace();
  if (a === "imagen") {
    const n = prompt("Imagen: nombre del fichero en la carpeta del mundo (p. ej. «Adjuntos/mapa.png») o dirección web:"); if (!n) return;
    return OrcoEditor.accion(vis, "imagen", /^https?:/.test(n) ? { src: n } : { src: urlArchivo(n.trim()), nota: n.trim() });
  }
  OrcoEditor.accion(vis, a);
});
$("hBloque").onchange = e => { const v = e.target.value; OrcoEditor.accion(vis, v === "p" ? "p" : "h", Number(v)); };
$("hAviso").onchange = e => { const tipo = e.target.value; e.target.value = ""; if (!tipo) return; OrcoEditor.accion(vis, "aviso", { tipo, titulo: "" }); };
$("hColumnas").onchange = e => { const n = Number(e.target.value); e.target.value = ""; if (n) OrcoEditor.accion(vis, "columnas", n); };
function pintarHerr() {
  if (!vis || $("herr").hidden) return;
  $("herr").querySelectorAll("button[data-a]").forEach(b => b.classList.toggle("on", OrcoEditor.activo(vis, b.dataset.a)));
  const nivel = [1, 2, 3, 4].find(n => OrcoEditor.activo(vis, "h", n));
  $("hBloque").value = nivel ? String(nivel) : "p";
  $("hTabla").hidden = !OrcoEditor.activo(vis, "tabla");
}
function pedirEnlace() {
  $("eLista").replaceChildren(...NOTAS.map(n => new Option(n.nombre))); $("eNota").value = ""; $("eTexto").value = "";
  $("dEnlace").showModal(); $("eNota").focus();
}
$("eCancelar").onclick = () => $("dEnlace").close();
$("eOk").onclick = () => { const nota = $("eNota").value.trim(); $("dEnlace").close(); if (nota) OrcoEditor.accion(vis, "enlace", { nota, texto: $("eTexto").value.trim() }); };
$("eNota").addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); $("eOk").click(); } });

// ── enlaces [[...]] y relaciones (panel derecho)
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
let tRel = 0;
function pintarRelaciones() { clearTimeout(tRel); tRel = setTimeout(() => {
  if (!actual) return;
  const texto = actual.fm + "\n" + actual.cuerpo, vistos = new Map();
  for (const m of texto.matchAll(/(!?)\[\[([^\]|#\n]+)[^\]\n]*\]\]/g)) if (!m[1]) vistos.set(m[2].trim(), resolver(m[2].trim()));
  $("numSalientes").textContent = vistos.size || "";
  $("salientes").innerHTML = vistos.size ? [...vistos].map(([n, r]) => `<button data-nota="${esc(n)}" class="${r ? "" : "falta"}">${esc(n)}${r ? `<small>${esc(carpetaDe(r.ruta))}</small>` : "<small>no existe todavía: pulsa para crearla</small>"}</button>`).join("")
    : '<p class="nota">Esta nota no enlaza a ninguna.</p>';
  $("salientes").querySelectorAll("button").forEach(b => b.onclick = () => abrirEnlace(b.dataset.nota));
  const { props } = leerProps(actual.fm), tags = new Set();
  for (const t of [].concat(props?.tags || props?.etiquetas || [])) if (t) tags.add(String(t).replace(/^#/, ""));
  for (const m of actual.cuerpo.matchAll(/(^|\s)#([\p{L}\p{N}_\-/]+)/gu)) tags.add(m[2]);
  $("etiquetas").innerHTML = tags.size ? [...tags].map(t => `<span>#${esc(t)}</span>`).join("") : '<p class="nota">Sin etiquetas.</p>';
}, 300); }

// ── duplicar la nota (en su carpeta, con otro nombre)
$("duplicar").onclick = async () => {
  if (!actual) return estado("Abre una nota primero", true);
  const nombre = (prompt("Nombre de la copia:", nombreDe(actual.ruta) + " (copia)") || "").trim(); if (!nombre) return;
  if (sucia) await guardar();
  try {
    const j = await api("/api/campana/duplicar", { method: "POST", body: JSON.stringify({ ruta: actual.ruta, nombre }) });
    if (j.status === 409) throw new Error(j.error);
    await cargarArbol(); abrir(j.ruta); estado("Copia creada");
  } catch (e) { estado("No se pudo duplicar: " + e.message, true); }
};

$("borrar").onclick = async () => {
  if (!actual) return estado("Abre una nota primero", true);
  const ruta = actual.ruta, nombre = nombreDe(ruta);
  let enlaces = 0; try { enlaces = ((await api("/api/campana/enlaces?ruta=" + encodeURIComponent(ruta))).enlaces || []).length; } catch {}
  const extra = (/(^|\/)CAMPANA\.md$/.test(ruta) ? "\n\nEs la nota principal de una campaña: la campaña dejará de salir en el Mapa y en Campañas (su carpeta y sus notas se quedan)." : "")
    + (enlaces ? `\n\n${enlaces} nota${enlaces === 1 ? " enlaza" : "s enlazan"} a ella: esos enlaces se quedarán sin destino.` : "");
  if (!confirm(`¿Borrar «${nombre}»?\n\nNo se pierde: pasa a la papelera de la carpeta de trabajo (.trash), de donde se puede recuperar.${extra}`)) return;
  clearTimeout(tGuardar); sucia = false;                         // que el guardado automático no la vuelva a crear
  try {
    const j = await api("/api/campana/borrar", { method: "POST", body: JSON.stringify({ ruta }) });
    actual = null; $("vacio").hidden = false; history.replaceState(null, "", location.pathname);
    await cargarArbol(); pintarPersonajes(); pintarAccesos();
    estado(`«${nombre}» está en la papelera: ${j.papelera}`);
  } catch (e) { estado("No se pudo borrar: " + e.message, true); }
};

// ── proyectar en la pantalla de jugadores: lo seleccionado o la nota entera (sin propiedades)
$("proyectar").onclick = async () => {
  if (!actual) return estado("Abre una nota primero", true);
  let html = "", seleccion = false;
  if (modo === "visual" && vis) { html = vis.seleccionHTML(); seleccion = !!html; }
  else if ((modo === "markdown" || modo === "dividido") && cru) {
    const sel = cru.view.state.selection.main;
    if (!sel.empty) { html = OrcoEditor.leer(cru.view.state.sliceDoc(sel.from, sel.to), { urlArchivo: urlLectura }); seleccion = true; }
  }
  if (!html) html = OrcoEditor.leer(actual.cuerpo, { urlArchivo: urlLectura });
  try { await api("/api/screen/show-card", { method: "POST", body: JSON.stringify({ title: seleccion ? "" : nombreDe(actual.ruta), html }) }); estado(seleccion ? "Selección proyectada" : "Nota proyectada"); }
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
  $("nNombre").value = ""; $("nAviso").textContent = ""; $("nCarpeta").disabled = false; $("nPlantilla").onchange(); $("dNueva").showModal(); $("nNombre").focus();
}
$("nuevaBtn").onclick = abrirNueva;
$("nCancelar").onclick = () => $("dNueva").close();
$("nPlantilla").onchange = () => {                           // PJ y PNJ: son fichas del sistema, van a su carpeta
  const t = TIPOS_PERS.find(x => x.tipo === $("nPlantilla").value);
  $("nCarpeta").disabled = !!t; $("nAviso").textContent = t ? `Se crea como ficha de ${t.nombre.toLowerCase()} del sistema, en ${t.carpeta}/.` : "";
};
$("nCrear").onclick = async () => {
  const nombre = $("nNombre").value.trim(); if (!nombre) return ($("nAviso").textContent = "Ponle un nombre");
  const t = TIPOS_PERS.find(x => x.tipo === $("nPlantilla").value);
  if (t) { $("dNueva").close(); return crearPersonaje(t.tipo, t, nombre); }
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
