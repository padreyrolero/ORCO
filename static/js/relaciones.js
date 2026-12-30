/* Mapa de relaciones de O.R.C.O. (pantalla del máster): PJ, PNJ y notas como hexágonos unidos por sus relaciones.
 * Todo sale de las notas y se guarda en ellas (routes/relaciones.py): aquí solo se dibuja y se piden los cambios.
 * Hexágonos de lado plano (como el Mapa), en columnas desplazadas: (c, r) ↔ centro en píxeles. */
"use strict";
const $ = id => document.getElementById(id);
const NS = "http://www.w3.org/2000/svg";
const R = 58, H = Math.sqrt(3) * R;                               // radio y alto del hexágono
const TONOS = { "": "Sin tono", bien: "Bien", mal: "Mal", tenso: "Tenso", familia: "Familia" };

let D = null;                                                     // lo último que ha dado /api/relaciones
let campana = new URLSearchParams(location.search).get("campana") || "";
let vista = { x: 0, y: 0, s: 1 };
let sel = null;                                                   // {tipo: "nodo"|"union", id}
let modo = null;                                                  // {tipo: "poner", ruta} | {tipo: "relacionar", de}
let resaltar = null;                                              // id de la facción resaltada (los demás, atenuados)
const fac = id => (D.facciones || []).find(f => f.id === id);
const deResaltada = n => !resaltar || n.faccion === resaltar || (n.facciones || []).includes(resaltar);
let editando = null;                                              // la relación del diálogo

const svg = (tag, attrs = {}, padre) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) if (v != null) e.setAttribute(k, v); if (padre) padre.append(e); return e; };
const centro = (c, r) => ({ x: c * 1.5 * R, y: r * H + (Math.abs(c) % 2 ? H / 2 : 0) });
const esquinas = (x, y, rr = R) => Array.from({ length: 6 }, (_, i) => { const a = Math.PI / 3 * i; return `${(x + rr * Math.cos(a)).toFixed(1)},${(y + rr * Math.sin(a)).toFixed(1)}`; }).join(" ");
function celdaEn(px, py) {                                        // la celda cuyo centro está más cerca de un punto del tablero
  const c0 = Math.round(px / (1.5 * R)); let mejor = null;
  for (let c = c0 - 1; c <= c0 + 1; c++) {
    const r0 = Math.round((py - (Math.abs(c) % 2 ? H / 2 : 0)) / H);
    for (let r = r0 - 1; r <= r0 + 1; r++) { const p = centro(c, r), d = (p.x - px) ** 2 + (p.y - py) ** 2; if (!mejor || d < mejor.d) mejor = { c, r, d }; }
  }
  return mejor;
}
const deTablero = (ev) => { const b = $("tablero").getBoundingClientRect(); return { x: (ev.clientX - b.left - vista.x) / vista.s, y: (ev.clientY - b.top - vista.y) / vista.s }; };
const ocupada = (c, r, salvo) => D.nodos.some(n => n.c === c && n.r === r && n.ruta !== salvo);
const nodo = ruta => D.nodos.find(n => n.ruta === ruta);
const nombreDe = ruta => (nodo(ruta) || D.disponibles.find(n => n.ruta === ruta) || { nombre: ruta }).nombre;
const iniciales = n => n.split(/\s+/).filter(Boolean).slice(0, 2).map(p => p[0]).join("").toUpperCase();

function aviso(texto, mal) { const a = $("aviso"); a.textContent = texto || ""; a.classList.toggle("mal", !!mal); }

async function api(url, cuerpo) {
  const r = await fetch(url, cuerpo ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(cuerpo) } : undefined);
  if (!r.ok) { let m = r.statusText; try { m = (await r.text()).replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim().slice(0, 300) || m; } catch {} throw new Error(m); }
  return r.json();
}

async function cargar(encuadrar) {
  FICHAS.clear();
  try { D = await api("/api/relaciones?campana=" + encodeURIComponent(campana)); }
  catch (e) { aviso("No se pudo cargar: " + e.message, true); return; }
  campana = D.campana;
  history.replaceState(null, "", "?campana=" + encodeURIComponent(campana));
  const s = $("campana"); s.replaceChildren(...D.campanas.map(c => new Option(c.nombre, c.nombre, false, c.nombre === campana)));
  if (sel && !(sel.tipo === "nodo" ? nodo(sel.id) : D.uniones.some(u => claveU(u) === sel.id))) sel = null;
  if (resaltar && !fac(resaltar)) resaltar = null;
  pintarFacciones(); pintarLista(); pintar(); pintarPanel();
  if (encuadrar) encuadre();
}

// ───────────────────────────────── lista de la izquierda
function pintarFacciones() {
  const ul = $("facciones"), lista = D.facciones || [];
  $("sinFacciones").hidden = lista.length > 0; ul.replaceChildren();
  for (const f of lista) {
    const li = document.createElement("li"), b = document.createElement("button");
    b.type = "button"; b.setAttribute("aria-pressed", String(resaltar === f.id)); b.title = resaltar === f.id ? "Ver a todos" : "Resaltar a los suyos";
    const m = Object.assign(document.createElement("span"), { className: "muestra" }); m.style.setProperty("--c", f.color);
    const n = Object.assign(document.createElement("small"), { className: "cuenta", textContent: String(f.miembros) });
    b.append(m, document.createTextNode(f.nombre + (f.ruta ? "" : " (sin nota)")), n);
    b.onclick = () => { resaltar = resaltar === f.id ? null : f.id; pintarFacciones(); pintar(); };
    li.append(b); ul.append(li);
  }
}

function botonDisponible(n) {
  const li = document.createElement("li"), b = document.createElement("button");
  b.type = "button"; b.draggable = true; b.setAttribute("aria-pressed", String(modo?.tipo === "poner" && modo.ruta === n.ruta));
  const mini = n.imagen ? Object.assign(document.createElement("img"), { src: n.imagen, alt: "", className: "mini" }) : Object.assign(document.createElement("span"), { className: "mini", textContent: iniciales(n.nombre) });
  if (n.tipo === "faccion" && !n.imagen && fac(n.faccion)) { mini.style.background = fac(n.faccion).color; mini.style.color = "#fff"; }
  const tipo = document.createElement("small"); tipo.textContent = { pj: "PJ", pnj: "PNJ", faccion: "Facción" }[n.tipo] || "";
  b.append(mini, document.createTextNode(n.nombre), tipo);
  b.onclick = () => { modo = modo?.tipo === "poner" && modo.ruta === n.ruta ? null : { tipo: "poner", ruta: n.ruta }; actualizarModo(); pintarLista(); };
  b.ondragstart = ev => { ev.dataTransfer.setData("text/orco-nota", n.ruta); ev.dataTransfer.effectAllowed = "move"; };
  li.append(b); return li;
}

function pintarLista() {                                          // agrupada: por facción, las facciones y los que no tienen
  const f = $("filtro").value.trim().toLowerCase(), ul = $("disponibles");
  const lista = D.disponibles.filter(n => !f || n.nombre.toLowerCase().includes(f));
  ul.replaceChildren();
  if (!lista.length) { const li = document.createElement("li"); li.className = "vacia"; li.textContent = D.disponibles.length ? "Nada con ese nombre." : "Todos los personajes están ya en el tablero."; ul.append(li); return; }
  const grupo = (titulo, color, gente) => {
    if (!gente.length) return;
    if ((D.facciones || []).length) {
      const li = document.createElement("li"); li.className = "grupo";
      if (color) { const m = Object.assign(document.createElement("span"), { className: "muestra" }); m.style.setProperty("--c", color); li.append(m); }
      li.append(titulo); ul.append(li);
    }
    gente.forEach(n => ul.append(botonDisponible(n)));
  };
  for (const fa of D.facciones || []) grupo(fa.nombre, fa.color, lista.filter(n => n.tipo !== "faccion" && (n.facciones || []).includes(fa.id)));
  grupo("Facciones", null, lista.filter(n => n.tipo === "faccion"));
  grupo("Sin facción", null, lista.filter(n => n.tipo !== "faccion" && !(n.facciones || []).length));
}

function actualizarModo() {
  const t = $("tablero"); t.classList.toggle("poniendo", modo?.tipo === "poner"); t.classList.toggle("relacionando", modo?.tipo === "relacionar");
  if (modo?.tipo === "poner") aviso(`Pulsa un hexágono libre para poner a ${nombreDe(modo.ruta)} (Esc para cancelar).`);
  else if (modo?.tipo === "relacionar") aviso(`Pulsa a quien se relaciona con ${nombreDe(modo.de)} (Esc para cancelar).`);
  else aviso("");
  pintar();
}

// ───────────────────────────────── tablero
const claveU = u => u.a + "\n" + u.b;
function aplicarVista() { $("vista").setAttribute("transform", `translate(${vista.x.toFixed(1)} ${vista.y.toFixed(1)}) scale(${vista.s.toFixed(3)})`); pintarRejilla(); }

function pintarRejilla() {
  const g = $("rejilla"); g.replaceChildren();
  if (vista.s < 0.3 || !D) return;
  const b = $("tablero").getBoundingClientRect();
  const x0 = -vista.x / vista.s, y0 = -vista.y / vista.s, x1 = x0 + b.width / vista.s, y1 = y0 + b.height / vista.s;
  const c0 = Math.floor(x0 / (1.5 * R)) - 1, c1 = Math.ceil(x1 / (1.5 * R)) + 1, r0 = Math.floor(y0 / H) - 1, r1 = Math.ceil(y1 / H) + 1;
  if ((c1 - c0) * (r1 - r0) > 2500) return;
  for (let c = c0; c <= c1; c++) for (let r = r0; r <= r1; r++) {
    const p = centro(c, r), libre = !ocupada(c, r);
    const e = svg("polygon", { points: esquinas(p.x, p.y), class: "celda" + (libre ? " libre" : "") }, g);
    e.dataset.c = c; e.dataset.r = r;
  }
}

function pintar() {
  if (!D) return;
  $("vacio").hidden = D.nodos.length > 0;
  const defs = $("defs"), cn = $("capaNodos"), cu = $("capaUniones"), cm = $("capaMenciones"), ce = $("capaEtiquetas");
  defs.replaceChildren(); cn.replaceChildren(); cu.replaceChildren(); cm.replaceChildren(); ce.replaceChildren();
  if ($("verMenciones").checked) for (const m of D.menciones) {
    const a = nodo(m.a), b = nodo(m.b); if (!a || !b) continue;
    const p = centro(a.c, a.r), q = centro(b.c, b.r);
    svg("line", { x1: p.x, y1: p.y, x2: q.x, y2: q.y, class: "mencion" }, cm);
  }
  for (const u of D.uniones) {
    const a = nodo(u.a), b = nodo(u.b); if (!a || !b) continue;
    const p = centro(a.c, a.r), q = centro(b.c, b.r), id = claveU(u);
    const tenue = resaltar && !(deResaltada(a) && deResaltada(b)) ? " atenuado" : "";
    const g = svg("g", { class: "union-grupo" + (sel?.tipo === "union" && sel.id === id ? " sel" : "") + tenue }, cu);
    svg("line", { x1: p.x, y1: p.y, x2: q.x, y2: q.y, class: "union-toque" }, g);
    // Una línea por cada dirección escrita (quien la escribe → a quien se refiere), con su tono, su punta en el borde del
    // hexágono de destino y su texto. Si están las dos, van en paralelo, separadas, cada una en su lado: así se ven los dos
    // tonos aunque sean distintos. Las puntas y los textos van encima de los hexágonos para que se vean aunque estén pegados.
    const dos = new Set(u.textos.map(t => t.de)).size > 1, SEP = dos ? 5 : 0;
    for (const t of u.textos) {
      const desde = t.de === u.a ? p : q, hacia = t.de === u.a ? q : p;
      const dx = hacia.x - desde.x, dy = hacia.y - desde.y, largo = Math.hypot(dx, dy) || 1, ux = dx / largo, uy = dy / largo;
      const nx = -uy * SEP, ny = ux * SEP;                          // a la derecha de su sentido: las dos direcciones no se pisan
      const tono = t.tono || (dos ? "" : u.tono || "");
      svg("line", { x1: desde.x + nx, y1: desde.y + ny, x2: hacia.x + nx, y2: hacia.y + ny, class: "union " + tono }, g);
      const fin = { x: hacia.x - ux * (H / 2 - 2) + nx, y: hacia.y - uy * (H / 2 - 2) + ny };   // el borde del hexágono de destino
      const punta = [[0, 0], [-13, -6.5], [-13, 6.5]].map(([a, b]) => `${(fin.x + a * ux - b * uy).toFixed(1)},${(fin.y + a * uy + b * ux).toFixed(1)}`).join(" ");
      svg("polygon", { points: punta, class: "punta " + tono + tenue }, ce);
      if (!t.texto) continue;
      const f = dos ? 0.62 : 0.5, lado = dos ? 3.2 : 0;             // con dos, cada texto en su lado y junto a su punta
      const e = svg("text", { x: desde.x + dx * f + nx * lado, y: desde.y + dy * f + ny * lado, class: "etiqueta" + tenue, "text-anchor": "middle", "dominant-baseline": "central" }, ce);
      e.textContent = t.texto.length > 40 ? t.texto.slice(0, 38) + "…" : t.texto;
    }
    g.addEventListener("pointerdown", ev => ev.stopPropagation());
    g.addEventListener("click", ev => { ev.stopPropagation(); sel = { tipo: "union", id }; pintar(); pintarPanel(); });
  }
  for (const n of D.nodos) {
    const p = centro(n.c, n.r);
    const g = svg("g", { class: `nodo ${n.tipo}` + (sel?.tipo === "nodo" && sel.id === n.ruta ? " sel" : "") + (modo?.tipo === "relacionar" && modo.de === n.ruta ? " origen" : "") + (deResaltada(n) ? "" : " atenuado"), tabindex: 0, role: "button", "aria-label": n.nombre }, cn);
    g.dataset.ruta = n.ruta;
    // Un reborde por facción (hasta tres), de fuera hacia dentro; el hexágono del personaje queda dentro de ellos
    const anillos = (n.facciones || []).map(fac).filter(Boolean).slice(0, 3);
    anillos.forEach((f, k) => svg("polygon", { points: esquinas(p.x, p.y, R - 3 - k * 5), class: "anillo", stroke: f.color }, g));
    const dentro = R - 3 - anillos.length * 5;
    const propia = n.tipo === "faccion" ? fac(n.faccion) : null;  // la nota de una facción: rellena de su color
    const marco = svg("polygon", { points: esquinas(p.x, p.y, dentro), class: "marco" }, g);
    if (propia) { marco.style.fill = `color-mix(in srgb, ${propia.color} 28%, var(--blanco))`; marco.style.stroke = propia.color; }
    if (n.imagen) {
      const id = "clip" + D.nodos.indexOf(n);
      const cp = svg("clipPath", { id }, defs); svg("polygon", { points: esquinas(p.x, p.y, dentro - 3) }, cp);
      svg("image", { href: n.imagen, x: p.x - R, y: p.y - H / 2, width: 2 * R, height: H, preserveAspectRatio: "xMidYMin slice", "clip-path": `url(#${id})` }, g);
    } else {
      const t = svg("text", { x: p.x, y: p.y - 6, class: "inicial" }, g); t.textContent = iniciales(n.nombre);
    }
    const t = svg("text", { x: p.x, y: p.y + R * 0.62, class: "nombre" }, g); t.textContent = n.nombre.length > 18 ? n.nombre.slice(0, 17) + "…" : n.nombre;
    g.addEventListener("pointerdown", ev => empezarNodo(ev, n));
    g.addEventListener("keydown", ev => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); pulsarNodo(n); } });
  }
  pintarRejilla();
}

function encuadre() {
  const b = $("tablero").getBoundingClientRect();
  if (!D.nodos.length) { vista = { x: b.width / 2, y: b.height / 2, s: 1 }; return aplicarVista(); }
  const ps = D.nodos.map(n => centro(n.c, n.r));
  const xs = ps.map(p => p.x), ys = ps.map(p => p.y);
  const minx = Math.min(...xs) - R * 1.5, maxx = Math.max(...xs) + R * 1.5, miny = Math.min(...ys) - R * 1.5, maxy = Math.max(...ys) + R * 1.5;
  const s = Math.max(0.35, Math.min(1.4, Math.min(b.width / (maxx - minx), (b.height - 40) / (maxy - miny))));
  vista = { s, x: b.width / 2 - (minx + maxx) / 2 * s, y: (b.height + 40) / 2 - (miny + maxy) / 2 * s };
  aplicarVista();
}

// ───────────────────────────────── ratón y dedos
const punteros = new Map();
let pan = null, arrastre = null, pinza = null;

$("tablero").addEventListener("pointerdown", ev => {
  punteros.set(ev.pointerId, ev);
  if (punteros.size === 2) { const [a, b] = [...punteros.values()]; pinza = { d: Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY), s: vista.s }; pan = null; return; }
  pan = { x: ev.clientX, y: ev.clientY, vx: vista.x, vy: vista.y, movido: false };
  $("tablero").setPointerCapture(ev.pointerId);
});
$("tablero").addEventListener("pointermove", ev => {
  if (punteros.has(ev.pointerId)) punteros.set(ev.pointerId, ev);
  if (pinza && punteros.size === 2) {
    const [a, b] = [...punteros.values()], d = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
    zoom(pinza.s * d / pinza.d, (a.clientX + b.clientX) / 2, (a.clientY + b.clientY) / 2); return;
  }
  if (arrastre) return moverNodo(ev);
  if (!pan) return;
  const dx = ev.clientX - pan.x, dy = ev.clientY - pan.y;
  if (Math.abs(dx) + Math.abs(dy) > 4) { pan.movido = true; $("tablero").classList.add("arrastrando"); }
  if (pan.movido) { vista.x = pan.vx + dx; vista.y = pan.vy + dy; aplicarVista(); }
});
const soltar = ev => {
  punteros.delete(ev.pointerId);
  if (punteros.size < 2) pinza = null;
  $("tablero").classList.remove("arrastrando");
  if (arrastre) return terminarNodo(ev);
  if (pan && !pan.movido) pulsarFondo(ev);
  pan = null;
};
$("tablero").addEventListener("pointerup", soltar);
$("tablero").addEventListener("pointercancel", ev => { punteros.delete(ev.pointerId); pan = arrastre = pinza = null; $("capaFantasma").replaceChildren(); pintar(); });
$("tablero").addEventListener("wheel", ev => { ev.preventDefault(); zoom(vista.s * Math.exp(-ev.deltaY * 0.0015), ev.clientX, ev.clientY); }, { passive: false });

function zoom(s, cx, cy) {
  s = Math.max(0.25, Math.min(2.5, s));
  const b = $("tablero").getBoundingClientRect(), px = cx - b.left, py = cy - b.top;
  vista.x = px - (px - vista.x) * s / vista.s; vista.y = py - (py - vista.y) * s / vista.s; vista.s = s;
  aplicarVista();
}

async function pulsarFondo(ev) {
  const p = deTablero(ev), cel = celdaEn(p.x, p.y);
  if (modo?.tipo === "poner" && cel) {
    if (ocupada(cel.c, cel.r)) return aviso("Ese hexágono ya está ocupado: elige uno libre.", true);
    const ruta = modo.ruta; modo = null; actualizarModo();
    await poner(ruta, cel.c, cel.r, true);
    return;
  }
  if (modo) { modo = null; actualizarModo(); pintarLista(); }
  if (sel) { sel = null; pintar(); pintarPanel(); }
}

function empezarNodo(ev, n) {
  ev.stopPropagation();
  punteros.set(ev.pointerId, ev);
  arrastre = { n, x: ev.clientX, y: ev.clientY, movido: false, destino: null };
  $("tablero").setPointerCapture(ev.pointerId);
}
function moverNodo(ev) {
  const a = arrastre;
  if (!a.movido && Math.abs(ev.clientX - a.x) + Math.abs(ev.clientY - a.y) < 6) return;
  if (!a.movido) { a.movido = true; document.querySelector(`.nodo[data-ruta="${CSS.escape(a.n.ruta)}"]`)?.classList.add("moviendo"); }
  const p = deTablero(ev), cel = celdaEn(p.x, p.y), f = $("capaFantasma");
  f.replaceChildren();
  if (cel && !ocupada(cel.c, cel.r, a.n.ruta)) { const q = centro(cel.c, cel.r); svg("polygon", { points: esquinas(q.x, q.y, R - 3), class: "fantasma" }, f); a.destino = cel; }
  else a.destino = null;
}
async function terminarNodo(ev) {
  const a = arrastre; arrastre = null; $("capaFantasma").replaceChildren();
  if (!a.movido) return pulsarNodo(a.n);
  if (a.destino && (a.destino.c !== a.n.c || a.destino.r !== a.n.r)) await poner(a.n.ruta, a.destino.c, a.destino.r);
  else pintar();
}

function pulsarNodo(n) {
  if (modo?.tipo === "relacionar") {
    const de = modo.de; modo = null; actualizarModo();
    if (de === n.ruta) return;
    const u = D.uniones.find(u => (u.a === de && u.b === n.ruta) || (u.b === de && u.a === n.ruta));
    const suyo = u?.textos.find(t => t.de === de);
    return abrirRelacion({ de, a: n.ruta, texto: suyo?.texto || "", tono: suyo?.tono || "", antes: suyo?.escrito, existe: !!suyo });
  }
  if (modo?.tipo === "poner") { modo = null; actualizarModo(); pintarLista(); }
  sel = { tipo: "nodo", id: n.ruta }; pintar(); pintarPanel();
}

// Soltar desde la lista (arrastrar con el ratón)
$("tablero").addEventListener("dragover", ev => { if ([...ev.dataTransfer.types].includes("text/orco-nota")) { ev.preventDefault(); ev.dataTransfer.dropEffect = "move"; } });
$("tablero").addEventListener("drop", async ev => {
  const ruta = ev.dataTransfer.getData("text/orco-nota"); if (!ruta) return;
  ev.preventDefault();
  const p = deTablero(ev), cel = celdaEn(p.x, p.y);
  if (!cel || ocupada(cel.c, cel.r)) return aviso("Ese hexágono ya está ocupado: elige uno libre.", true);
  modo = null; actualizarModo();
  await poner(ruta, cel.c, cel.r, true);
});

// ───────────────────────────────── cambios (en las notas)
async function poner(ruta, c, r, nuevo) {
  try { await api("/api/relaciones/poner", { ruta, campana, c, r }); }
  catch (e) { aviso("No se pudo guardar: " + e.message, true); return; }
  if (nuevo) sel = { tipo: "nodo", id: ruta };
  await cargar(); aviso(c == null ? "Quitado del tablero (la nota sigue igual)." : nuevo ? `${nombreDe(ruta)} está en el tablero.` : "");
}

function abrirRelacion(r) {
  editando = r;
  $("drTitulo").textContent = `${nombreDe(r.de)} → ${nombreDe(r.a)}`;
  $("drTexto").value = r.texto || "";
  $("drDonde").textContent = `Se escribe en la nota de ${nombreDe(r.de)}. Las relaciones valen para los dos: no hace falta escribirla también en la del otro.`;
  $("drQuitar").hidden = !r.existe;
  const t = $("drTonos"); t.replaceChildren();
  for (const [k, nombre] of Object.entries(TONOS)) {
    const b = document.createElement("button"); b.type = "button"; b.className = k; b.setAttribute("aria-pressed", String((r.tono || "") === k));
    b.innerHTML = "<i></i>"; b.append(nombre);
    b.onclick = () => { editando.tono = k; t.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", String(x === b))); };
    t.append(b);
  }
  $("dRelacion").showModal(); $("drTexto").focus();
}
async function guardarRelacion(quitar) {
  const r = editando; if (!r) return;
  try { await api("/api/relaciones/relacion", { de: r.de, a: r.a, texto: $("drTexto").value, tono: r.tono || "", quitar, antes: r.antes }); }
  catch (e) { aviso("No se pudo guardar: " + e.message, true); return; }
  $("dRelacion").close(); editando = null;
  await cargar(); aviso(quitar ? "Relación quitada de la nota." : "Relación guardada en la nota.");
}
$("drGuardar").onclick = () => guardarRelacion(false);
$("drQuitar").onclick = () => { if (confirm("¿Quitar esta relación de la nota?")) guardarRelacion(true); };
$("drCancelar").onclick = () => { $("dRelacion").close(); editando = null; };
$("drTexto").addEventListener("keydown", ev => { if (ev.key === "Enter") { ev.preventDefault(); guardarRelacion(false); } });

// ───────────────────────────────── panel de la derecha
function boton(texto, accion, clase) { const b = document.createElement("button"); b.type = "button"; b.textContent = texto; if (clase) b.className = clase; b.onclick = accion; return b; }
function el(tag, clase, texto) { const e = document.createElement(tag); if (clase) e.className = clase; if (texto != null) e.textContent = texto; return e; }

function tarjetaTexto(t, u) {
  const c = el("div", "rel " + (t.tono || ""));
  c.append(el("b", "", `${nombreDe(t.de)} → ${nombreDe(t.a)}`), el("span", "", t.texto || "(sin texto)"), el("br"), el("small", "", (TONOS[t.tono || ""] || "") + " · escrita en la nota de " + nombreDe(t.de)));
  c.append(el("br"), boton("Cambiar", () => abrirRelacion({ de: t.de, a: t.a, texto: t.texto, tono: t.tono, antes: t.escrito, existe: true }), "boton-mini"));
  return c;
}

function pintarPanel() {
  const p = $("panel"), c = $("panelContenido");
  c.replaceChildren();
  if (!sel) { p.hidden = true; return; }
  p.hidden = false;
  c.append(boton("✕", () => { sel = null; pintar(); pintarPanel(); }, "cerrar boton-mini"));
  if (sel.tipo === "nodo") {
    const n = nodo(sel.id); if (!n) { p.hidden = true; return; }
    c.append(el("h2", "", n.nombre), el("p", "tipo", { pj: "Personaje jugador", pnj: "Personaje no jugador", nota: "Nota" }[n.tipo] || n.tipo));
    if (n.imagen) c.append(Object.assign(document.createElement("img"), { src: n.imagen, alt: "", className: "retrato" }));
    const mini = el("div", "ficha-mini");
    const acc = el("div", "acciones");
    acc.append(boton("Relacionar con…", () => { modo = { tipo: "relacionar", de: n.ruta }; actualizarModo(); }),
      boton("Abrir en Campaña", () => window.open("/campana#" + encodeURIComponent(n.ruta), "orco-campana")),
      boton("Quitar del tablero", () => { if (confirm(`¿Quitar a ${n.nombre} del tablero? La nota y sus relaciones no se borran.`)) { sel = null; poner(n.ruta, null, null); } }, "peligro"));
    c.append(acc, mini); fichaMini(n.ruta, mini);
    if (n.tipo === "faccion") {
      const suyos = [...D.nodos, ...D.disponibles].filter(x => (x.facciones || []).includes(n.faccion));
      c.append(el("div", "cab", suyos.length ? `Miembros (${suyos.length})` : "Sin miembros"));
      for (const x of suyos) c.append(el("div", "fac", x.nombre + (nodo(x.ruta) ? "" : " · fuera del tablero")));
    } else pintarFaccionesDe(c, n);
    const mias = D.uniones.filter(u => u.a === n.ruta || u.b === n.ruta);
    c.append(el("div", "cab", mias.length ? "Relaciones" : "Sin relaciones en este tablero"));
    for (const u of mias) for (const t of u.textos) c.append(tarjetaTexto(t, u));
  } else {
    const u = D.uniones.find(x => claveU(x) === sel.id); if (!u) { p.hidden = true; return; }
    c.append(el("h2", "", `${nombreDe(u.a)} y ${nombreDe(u.b)}`), el("p", "tipo", "Relación"));
    for (const t of u.textos) c.append(tarjetaTexto(t, u));
    const lados = new Set(u.textos.map(t => t.de));
    const acc = el("div", "acciones");
    for (const [de, a] of [[u.a, u.b], [u.b, u.a]]) if (!lados.has(de))
      acc.append(boton(`Añadir lo de ${nombreDe(de)}`, () => abrirRelacion({ de, a, texto: "", tono: u.tono || "", existe: false })));
    c.append(acc);
  }
}

const FICHAS = new Map();                                         // ficha resumida por nota (se vacía al recargar el tablero)
async function fichaMini(ruta, caja) {   // `caja` se reasigna dentro (al desplegable de la ficha)
  let f = FICHAS.get(ruta);
  if (!f) {
    try { f = await api("/api/relaciones/ficha?ruta=" + encodeURIComponent(ruta)); FICHAS.set(ruta, f); }
    catch { caja.textContent = ""; return; }
  }
  caja.replaceChildren();
  for (const i of f.info || []) {                                  // lo que se sabe del personaje: historia, notas… (HTML ya limpio)
    if (f.info.length > 1 || i.titulo !== "Nota") caja.append(el("div", "fm-titulo", i.titulo));
    const x = el("div", "fm-info"); x.innerHTML = i.html; caja.append(x);
  }
  if (!f.secciones.length) return;
  const det = document.createElement("details"); det.className = "fm-ficha"; det.open = !(f.info || []).length;
  det.append(el("summary", "", "Ficha"));
  caja.append(det); caja = det;
  for (const s of f.secciones) {
    caja.append(el("div", "fm-titulo", s.titulo));
    const rej = el("div", "fm-datos");
    for (const d of s.datos) {
      const x = el("div", "fm-dato" + (d.ancho || String(d.v).length > 22 ? " ancho" : ""));
      x.append(el("span", "fm-k", d.k), el("span", "fm-v", String(d.v).length > 140 ? String(d.v).slice(0, 138) + "…" : d.v));
      if (d.mod) x.append(el("span", "fm-mod", d.mod));
      rej.append(x);
    }
    caja.append(rej);
  }
}

function pintarFaccionesDe(c, n) {
  c.append(el("div", "cab", "Facciones"));
  for (const id of n.facciones || []) {
    const f = fac(id); if (!f) continue;
    const fila = el("div", "fac"), m = el("span", "muestra"); m.style.setProperty("--c", f.color);
    const origen = n.origen?.[id];
    fila.append(m, el("span", "", f.nombre), el("small", "", origen === "faccion" ? "· en «Miembros» de la facción" : origen === "las dos" ? "· en su nota y en la facción" : ""));
    if (origen === "faccion") { if (f.ruta) fila.append(boton("Abrir facción", () => window.open("/campana#" + encodeURIComponent(f.ruta), "orco-campana"), "boton-mini")); }
    else fila.append(boton("Quitar", () => cambiarFaccion(n, f.nombre, true), "boton-mini"));
    c.append(fila);
  }
  const s = document.createElement("select"); s.setAttribute("aria-label", "Añadir a una facción");
  s.append(new Option("Añadir a una facción…", ""));
  for (const f of D.facciones || []) if (!(n.facciones || []).includes(f.id)) s.append(new Option(f.nombre, f.nombre));
  s.append(new Option("Otra nueva…", "__nueva"));
  s.onchange = () => {
    let nombre = s.value;
    if (nombre === "__nueva") { s.value = ""; return abrirNuevaFaccion(n); }
    if (nombre) cambiarFaccion(n, nombre, false); else s.value = "";
  };
  c.append(s);
}

async function cambiarFaccion(n, nombre, quitar) {
  try { await api("/api/relaciones/faccion", { ruta: n.ruta, faccion: nombre, quitar }); }
  catch (e) { aviso("No se pudo guardar: " + e.message, true); return; }
  await cargar(); aviso(quitar ? `${n.nombre} ya no es de ${nombre}.` : `${n.nombre} es de ${nombre} (en su nota).`);
}

// Crear una facción (su nota en Facciones/), y si viene de un personaje, apuntarle en ella
const PALETA = ["#3f767c", "#b07a12", "#6b4fa0", "#2e6b57", "#b0466f", "#3b6bb5", "#7a7f2a", "#a85c2a", "#5b6670", "#8c3b8c"];
let nuevaPara = null;
function abrirNuevaFaccion(miembro) {
  nuevaPara = miembro || null;
  $("dfNombre").value = "";
  $("dfColor").value = PALETA[(D.facciones || []).length % PALETA.length];
  $("dfDonde").replaceChildren("Se crea su nota en ", el("b", "", "Facciones/"), " con la plantilla de facción (qué buscan, recursos, relojes y miembros)" + (miembro ? `, y ${miembro.nombre} pasa a ser de ella.` : "."));
  $("dFaccion").showModal(); $("dfNombre").focus();
}
async function crearFaccion() {
  const nombre = $("dfNombre").value.trim(); if (!nombre) return $("dfNombre").focus();
  let r;
  try { r = await api("/api/relaciones/nueva-faccion", { nombre, color: $("dfColor").value, miembro: nuevaPara?.ruta }); }
  catch (e) { aviso("No se pudo crear: " + e.message, true); return; }
  $("dFaccion").close();
  await cargar(); aviso(`Creada la facción ${r.nombre}` + (nuevaPara ? `, con ${nuevaPara.nombre}.` : ": está en la lista para ponerla en el tablero."));
  nuevaPara = null;
}
$("nuevaFaccion").onclick = () => abrirNuevaFaccion(null);
$("dfCrear").onclick = crearFaccion;
$("dfCancelar").onclick = () => { $("dFaccion").close(); nuevaPara = null; };
$("dfNombre").addEventListener("keydown", ev => { if (ev.key === "Enter") { ev.preventDefault(); crearFaccion(); } });

// ───────────────────────────────── arranque
$("campana").onchange = () => { campana = $("campana").value; sel = null; modo = null; cargar(true); };
$("filtro").oninput = pintarLista;
$("verMenciones").onchange = pintar;
$("centrar").onclick = encuadre;
addEventListener("keydown", ev => { if (ev.key === "Escape" && !$("dRelacion").open && (modo || sel)) { modo = null; sel = null; actualizarModo(); pintarLista(); pintarPanel(); } });
addEventListener("resize", () => pintarRejilla());
orcoPintarIconos();
cargar(true);
