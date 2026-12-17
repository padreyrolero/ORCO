// Editor del sistema de juego del mundo activo: identidad, dados, iniciativa y nombres, y los campos de cada tipo de ficha.
// Trabaja sobre el sistema.yaml tal cual (claves en castellano). Cada campo recuerda su clave original (_orig) y, si es una tabla,
// su nombre original (_origNombre): al guardar, el servidor renombra esas claves y esos títulos en las fichas del mundo.
"use strict";
const $ = id => document.getElementById(id);
const copia = o => JSON.parse(JSON.stringify(o));
let S = null, ORIG = "", VERSION = null, USO = {}, PAPELES = {}, TIPOS = [], TEMAS = [], TIPOS_FICHA = {}, SECCION = "identidad";
// Modo: «mundo» (la copia del mundo activo), «ref» (un sistema de la biblioteca; los de serie, solo lectura) o «biblioteca» (solo la lista)
const MODO = document.body.dataset.editor || "mundo", REF = document.body.dataset.ref || "";
let EDITABLE = true;
const conRef = url => REF ? url + (url.includes("?") ? "&" : "?") + "ref=" + encodeURIComponent(REF) : url;

const NOMBRE_TIPO = { texto: "Texto", numero: "Número", lista: "Lista de opciones", texto_largo: "Texto largo", tabla: "Tabla" };
const PAPEL_CORTO = { vida_max: "Vida máx.", defensa: "Defensa", ataque: "Ataque", dado_vida: "Dado de vida", nivel: "Nivel / DG", px: "PX", iniciativa: "Iniciativa" };
const DADOS_COMUNES = ["d2", "d3", "d4", "d6", "d8", "d10", "d12", "d20", "d100"];

// ───────────────────────────────── utilidades de DOM
function h(tag, attrs = {}, ...hijos) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (k === "html") e.innerHTML = v;                     // solo para iconos (texto fijo nuestro)
    else if (k === "value") e.value = v;
    else if (k === "checked") e.checked = !!v;
    else e.setAttribute(k, v === true ? "" : v);
  }
  for (const c of hijos.flat()) if (c !== null && c !== undefined && c !== false) e.append(c instanceof Node ? c : String(c));
  return e;
}
const ico = n => h("span", { class: "ic", html: orcoIco(n) });
function campoTexto(etiqueta, valor, alCambiar, extra = {}) {
  const input = h(extra.largo ? "textarea" : "input", { value: valor ?? "", placeholder: extra.ph, maxlength: extra.max, readonly: extra.soloLectura,
    oninput: e => alCambiar(e.target.value), class: extra.mono ? "mono" : null, rows: extra.largo ? 3 : null });
  return h("label", { class: "fila" }, h("span", { class: "etq" }, etiqueta), input, extra.nota ? h("small", {}, extra.nota) : null);
}
function selector(opciones, valor, alCambiar, attrs = {}) {
  const s = h("select", { ...attrs, onchange: e => alCambiar(e.target.value) });
  for (const [v, t] of opciones) s.append(h("option", { value: v }, t));
  s.value = valor ?? "";
  return s;
}

// ───────────────────────────────── estado: cambios, validación
const limpio = () => JSON.stringify(sinMarcas(S));
function sinMarcas(datos) {
  const d = copia(datos);
  for (const f of Object.values(d.fichas || {})) for (const c of f.campos || []) { delete c._orig; delete c._origNombre; delete c._nueva; delete c._abierto; }
  return d;
}
function marcar() {
  for (const f of Object.values(S.fichas || {})) for (const c of f.campos || []) {
    c._orig = c.clave; if (c.tipo === "tabla") c._origNombre = c.nombre;
  }
}
function errores() {
  const lista = [];
  for (const [tipo, f] of Object.entries(S.fichas || {})) {
    const claves = {}, papeles = {};
    if (!String(f.carpeta || "").trim()) lista.push(`${f.nombre || tipo}: falta la carpeta`);
    for (const c of f.campos || []) {
      if (!String(c.clave || "").trim()) lista.push(`${f.nombre || tipo}: un campo no tiene clave`);
      if (!String(c.nombre || "").trim()) lista.push(`${f.nombre || tipo}: el campo «${c.clave}» no tiene nombre`);
      if (claves[c.clave]) lista.push(`${f.nombre || tipo}: la clave «${c.clave}» está repetida`);
      claves[c.clave] = 1;
      if (c.papel) { if (papeles[c.papel]) lista.push(`${f.nombre || tipo}: el papel «${PAPELES[c.papel] || c.papel}» está en dos campos`); papeles[c.papel] = 1; }
      if (c.tipo === "tabla" && !(c.columnas || []).length) lista.push(`${f.nombre || tipo}: la tabla «${c.nombre}» no tiene columnas`);
    }
  }
  return lista;
}
function actualizarEstado() {
  if (!S) { $("cambios").textContent = ""; return; }             // la biblioteca sola: no hay sistema abierto
  const sucio = limpio() !== ORIG, errs = errores();
  $("guardar").disabled = !sucio || errs.length > 0;
  $("cambios").textContent = errs.length ? errs[0] + (errs.length > 1 ? ` (y ${errs.length - 1} más)` : "") : sucio ? "Cambios sin guardar" : "Guardado";
  $("cambios").className = "cambios" + (errs.length ? " mal" : sucio ? " sucio" : "");
}
const cambio = (repintar = false) => { if (repintar) pintar(); else { actualizarEstado(); pintarPrevia(); } };

// ───────────────────────────────── índice
function pintarIndice() {
  const nav = $("indice"); nav.replaceChildren();
  const boton = (clave, texto, detalle) => h("button", { "aria-current": SECCION === clave ? "true" : "false", onclick: () => { SECCION = clave; pintar(); } },
    h("span", {}, texto), detalle ? h("small", {}, detalle) : null);
  if (MODO === "biblioteca") { nav.append(boton("biblioteca", "Sistemas", "Ver, editar, duplicar, .zip")); $("sisNombre").textContent = ""; return; }
  nav.append(boton("identidad", "Identidad"), boton("dados", "Dados", (S.dados || []).join(" ")), boton("iniciativa", "Iniciativa y nombres"));
  nav.append(h("div", { class: "grupo" }, "Tipos de ficha"));
  for (const [tipo, f] of Object.entries(S.fichas || {}))
    nav.append(boton("ficha:" + tipo, f.nombre || tipo, `${(f.campos || []).length} campos · ${f.carpeta || "?"}/`));
  nav.append(h("button", { class: "anadir", onclick: nuevoTipo }, ico("plus"), "Tipo de ficha"));
  if (MODO === "mundo") nav.append(h("div", { class: "grupo" }, "Compartir"), boton("biblioteca", "Biblioteca", "Guardar, traer, duplicar, .zip"));
  else nav.append(h("a", { class: "anadir", href: "/sistemas" }, "← Todos los sistemas"));
  $("sisNombre").textContent = `${S.nombre || ""} · reglas de serie: ${S.id}` + (EDITABLE ? "" : " · de serie, solo lectura");
}

// ───────────────────────────────── secciones
function pintarIdentidad(c) {
  $("titulo").textContent = "Identidad";
  c.append(h("p", { class: "intro" }, "Cómo se llama el sistema y cómo se ve. Es la copia de este mundo: cambiarla no afecta a otros mundos."),
    h("div", { class: "rejilla" },
      campoTexto("Nombre", S.nombre, v => { S.nombre = v; cambio(); }, { max: 80 }),
      campoTexto("Nombre corto", S.nombre_corto, v => { S.nombre_corto = v; cambio(); }, { max: 30, nota: "El que sale en la Mesa y en los mundos" }),
      campoTexto("Cabecera de la Mesa", S.cabecera, v => { S.cabecera = v; cambio(); }, { max: 80 }),
      campoTexto("Icono", S.icono, v => { S.icono = v; cambio(); }, { max: 4 }),
      h("label", { class: "fila" }, h("span", { class: "etq" }, "Tema visual"),
        selector(TEMAS.map(t => [t, t === "orco" ? "orco (hoja de exploración)" : t]), S.tema, v => { S.tema = v; cambio(); })),
      campoTexto("Id", S.id, () => {}, { soloLectura: true, mono: true, nota: "Fijo: elige el grimorio y las reglas de serie que usa" })),
    campoTexto("Descripción", S.descripcion, v => { S.descripcion = v; cambio(); }, { largo: true, max: 400 }),
    h("h3", {}, "Asistente"),
    h("div", { class: "rejilla" },
      campoTexto("Nombre del asistente", (S.asistente || {}).nombre, v => { (S.asistente ||= {}).nombre = v; cambio(); }, { max: 40 }),
      campoTexto("Icono del asistente", (S.asistente || {}).icono, v => { (S.asistente ||= {}).icono = v; cambio(); }, { max: 4 })));
}

function pintarDados(c) {
  $("titulo").textContent = "Dados";
  S.dados ||= [];
  const activos = new Set(S.dados);
  const chips = h("div", { class: "chips" }, DADOS_COMUNES.map(d => h("button", { class: "chip", "aria-pressed": activos.has(d) ? "true" : "false",
    onclick: () => { activos.has(d) ? S.dados.splice(S.dados.indexOf(d), 1) : S.dados.push(d); ordenarDados(); cambio(true); } }, d)));
  const otros = S.dados.filter(d => !DADOS_COMUNES.includes(d));
  const nuevo = h("input", { placeholder: "dF, d66, d30…", maxlength: 10, onkeydown: e => { if (e.key === "Enter") anadir(); } });
  const anadir = () => { const v = nuevo.value.trim(); if (v && !S.dados.includes(v)) { S.dados.push(v); cambio(true); } };
  c.append(h("p", { class: "intro" }, "Los dados que se usan en este sistema. Pulsa para marcarlos o quitarlos."), chips,
    h("h3", {}, "Otros dados"),
    h("div", { class: "chips" }, otros.map(d => h("button", { class: "chip", "aria-pressed": "true", title: "Quitar", onclick: () => { S.dados.splice(S.dados.indexOf(d), 1); cambio(true); } }, d, ico("x"))),
      h("span", { class: "linea" }, nuevo, h("button", { class: "celda", onclick: anadir }, ico("plus"), "Añadir"))));
}
function ordenarDados() {
  const n = d => DADOS_COMUNES.includes(d) ? DADOS_COMUNES.indexOf(d) : 100;
  S.dados.sort((a, b) => n(a) - n(b));
}

function pintarIniciativa(c) {
  $("titulo").textContent = "Iniciativa y nombres";
  const ini = (S.iniciativa ||= {}), et = (S.etiquetas ||= {}), pe = (S.pestanas ||= {});
  const gana = h("div", { class: "pest", role: "radiogroup", "aria-label": "Quién actúa antes" },
    [["menor", "Gana el más bajo"], ["mayor", "Gana el más alto"]].map(([v, t]) =>
      h("button", { role: "radio", "aria-pressed": (ini.gana || "mayor") === v ? "true" : "false", onclick: () => { ini.gana = v; cambio(true); } }, t)));
  c.append(h("p", { class: "intro" }, "Cómo se ordena la iniciativa y cómo se llaman las cosas en la Mesa."),
    h("h3", {}, "Iniciativa"), h("div", { class: "fila" }, h("span", { class: "etq" }, "Quién actúa antes"), gana),
    h("div", { class: "rejilla" }, campoTexto("Nombre de la iniciativa", ini.etiqueta, v => { ini.etiqueta = v; cambio(); }, { max: 12, ph: "Ini" })),
    h("h3", {}, "Nombres"),
    h("div", { class: "rejilla" },
      campoTexto("Vida", et.vida, v => { et.vida = v; cambio(); }, { max: 12, ph: "PG" }),
      campoTexto("Estrés", et.estres, v => { et.estres = v; cambio(); }, { max: 16, ph: "Estrés" }),
      h("label", { class: "fila marca" }, h("input", { type: "checkbox", checked: !!S.estres, onchange: e => { S.estres = e.target.checked; cambio(); } }),
        h("span", {}, "Llevar la cuenta del estrés en la iniciativa"))),
    h("h3", {}, "Pestañas del grimorio"),
    h("div", { class: "rejilla" },
      campoTexto("Criaturas", pe.criaturas, v => { pe.criaturas = v; cambio(); }, { max: 20, ph: "Bestiario" }),
      campoTexto("Conjuros", pe.conjuros, v => { pe.conjuros = v; cambio(); }, { max: 20, ph: "Conjuros" }),
      campoTexto("Reglas", pe.reglas, v => { pe.reglas = v; cambio(); }, { max: 20, ph: "Reglas" })));
}

// ───────────────────────────────── tipos de ficha y sus campos
const claveDe = nombre => String(nombre || "").toLowerCase().normalize("NFD").replace(/ñ/g, "ñ").replace(/[̀-ͯ]/g, "")
  .replace(/[^a-z0-9ñ]+/g, "_").replace(/^_+|_+$/g, "").slice(0, 40);

function pintarFicha(c, tipo) {
  const f = S.fichas[tipo], uso = USO[tipo] || {};
  f.campos ||= [];
  $("titulo").textContent = f.nombre || tipo;
  const deSerie = tipo in TIPOS_FICHA;
  c.append(h("p", { class: "intro" }, `Cada ${(f.nombre || tipo).toLowerCase()} es un .md en la carpeta ${f.carpeta || "?"}/ del mundo. Los campos van en su frontmatter; las tablas, en el cuerpo bajo su nombre.`),
    h("div", { class: "rejilla" },
      campoTexto("Nombre del tipo", f.nombre, v => { f.nombre = v; pintarIndice(); cambio(); }, { max: 40 }),
      campoTexto("Carpeta del mundo", f.carpeta, v => { f.carpeta = v; pintarIndice(); cambio(); }, { max: 40, nota: "Si la cambias, se mueve la carpeta" }),
      deSerie ? null : h("div", { class: "fila" }, h("span", { class: "etq" }, "Quitar"), h("button", { class: "celda peligro", onclick: () => quitarTipo(tipo) }, ico("x"), "Quitar este tipo"))));

  const tabla = h("div", { class: "campos", role: "table", "aria-label": "Campos" },
    h("div", { class: "fila-campo cab-campos", role: "row" }, ["", "Nombre", "Clave", "Tipo", "Grupo", "Papel", "Oblig.", ""].map(t => h("span", { role: "columnheader" }, t))));
  const grupos = [...new Set(f.campos.map(x => x.grupo).filter(Boolean))];
  const listaGrupos = h("datalist", { id: "grupos-" + tipo }, grupos.map(g => h("option", { value: g })));
  f.campos.forEach((campo, i) => tabla.append(...filaCampo(f, tipo, campo, i, uso)));
  c.append(h("h3", {}, `Campos · ${f.campos.length}`), listaGrupos, tabla,
    h("button", { class: "celda anadir-campo", onclick: () => { f.campos.push({ clave: "", nombre: "", tipo: "texto", _nueva: true }); cambio(true); enfocarUltimo(); } }, ico("plus"), "Campo"));
  const sueltas = Object.keys(uso).filter(k => !f.campos.some(x => x.clave === k) && k !== "nombre");
  if (sueltas.length) c.append(h("p", { class: "nota-campos" }, ico("triangle-alert"),
    `Las fichas tienen datos que este tipo no muestra: ${sueltas.map(k => `${k} (${uso[k]})`).join(", ")}. Se conservan; si añades un campo con esa clave, volverán a verse.`));
}
function enfocarUltimo() { const ins = document.querySelectorAll(".fila-campo .c-nombre"); ins[ins.length - 1]?.focus(); }

function filaCampo(f, tipo, campo, i, uso) {
  const n = uso[campo._orig || campo.clave] || 0;
  const abierto = campo._abierto;
  const papeles = [["", "—"], ...Object.keys(PAPELES).map(k => [k, PAPEL_CORTO[k] || k])];
  const clave = h("input", { class: "c-clave mono", value: campo.clave, maxlength: 40, "aria-label": "Clave", spellcheck: "false",
    oninput: e => { campo.clave = e.target.value.trim(); campo._nueva = false; cambio(); } });
  const fila = h("div", { class: "fila-campo" + (abierto ? " abierta" : ""), role: "row" },
    h("span", { class: "num" }, String(i + 1)),
    h("input", { class: "c-nombre", value: campo.nombre, maxlength: 60, "aria-label": "Nombre", placeholder: "Nombre del campo",
      oninput: e => { campo.nombre = e.target.value; if (campo._nueva) { campo.clave = claveDe(campo.nombre); clave.value = campo.clave; } cambio(); } }),
    h("span", { class: "c-clave-celda" }, clave, n ? h("small", { title: `Tiene datos en ${n} ficha${n === 1 ? "" : "s"}` }, `${n}`) : null),
    selector(Object.entries(NOMBRE_TIPO), campo.tipo || "texto", v => { campo.tipo = v; if (v === "tabla" && !campo.columnas) campo.columnas = [{ clave: "nombre", nombre: "Nombre" }]; if (v === "lista" && !campo.opciones) campo.opciones = []; if (v === "lista" || v === "tabla") campo._abierto = true; cambio(true); }, { "aria-label": "Tipo" }),
    h("input", { value: campo.grupo || "", list: "grupos-" + tipo, maxlength: 40, "aria-label": "Grupo", placeholder: "—",
      oninput: e => { campo.grupo = e.target.value.trim() || undefined; if (!campo.grupo) delete campo.grupo; cambio(); } }),
    selector(papeles, campo.papel || "", v => { if (v) campo.papel = v; else delete campo.papel; cambio(true); },
      { "aria-label": "Papel en la Mesa", title: campo.papel ? `Papel en la Mesa: ${PAPELES[campo.papel]}` : "Papel en la Mesa: qué significa este campo para la iniciativa y los encuentros" }),
    h("span", { class: "c-marca" }, h("input", { type: "checkbox", "aria-label": "Obligatorio", checked: !!campo.obligatorio,
      onchange: e => { if (e.target.checked) campo.obligatorio = true; else delete campo.obligatorio; cambio(); } })),
    h("span", { class: "c-acciones" },
      h("button", { class: "mini", title: "Subir", "aria-label": "Subir", disabled: i === 0, onclick: () => { mover(f.campos, i, -1); } }, "↑"),
      h("button", { class: "mini", title: "Bajar", "aria-label": "Bajar", disabled: i === f.campos.length - 1, onclick: () => { mover(f.campos, i, 1); } }, "↓"),
      h("button", { class: "mini", title: "Más opciones", "aria-label": "Más opciones", "aria-expanded": abierto ? "true" : "false",
        onclick: () => { campo._abierto = !campo._abierto; pintar(); } }, "⋯"),
      h("button", { class: "mini borrar", title: "Quitar el campo", "aria-label": "Quitar el campo", onclick: () => quitarCampo(f, i, n) }, ico("x"))));
  if (!abierto) return [fila];
  return [fila, detalleCampo(campo, n)];
}
function mover(lista, i, d) { [lista[i], lista[i + d]] = [lista[i + d], lista[i]]; cambio(true); }

function detalleCampo(campo, n) {
  const caja = h("div", { class: "detalle-campo" });
  if (campo.tipo === "lista") {
    caja.append(campoTexto("Opciones, una por línea", (campo.opciones || []).join("\n"),
      v => { campo.opciones = v.split("\n").map(x => x.trim()).filter(Boolean); cambio(); }, { largo: true }));
  } else if (campo.tipo === "tabla") {
    campo.columnas ||= [];
    const cols = h("div", { class: "columnas" }, h("span", { class: "etq" }, "Columnas"));
    campo.columnas.forEach((col, j) => cols.append(h("div", { class: "columna" },
      h("input", { value: col.nombre, placeholder: "Nombre", maxlength: 40, "aria-label": "Nombre de la columna",
        oninput: e => { const antes = claveDe(col.nombre); col.nombre = e.target.value; if (!col.clave || col.clave === antes) col.clave = claveDe(col.nombre); cambio(); } }),
      h("button", { class: "mini", "aria-label": "Subir columna", disabled: j === 0, onclick: () => mover(campo.columnas, j, -1) }, "↑"),
      h("button", { class: "mini", "aria-label": "Bajar columna", disabled: j === campo.columnas.length - 1, onclick: () => mover(campo.columnas, j, 1) }, "↓"),
      h("button", { class: "mini borrar", "aria-label": "Quitar columna", onclick: () => { campo.columnas.splice(j, 1); cambio(true); } }, ico("x")))));
    cols.append(h("button", { class: "celda", onclick: () => { campo.columnas.push({ clave: "", nombre: "" }); cambio(true); } }, ico("plus"), "Columna"));
    caja.append(cols, campoTexto("Filas vacías al empezar", campo.filas_min ?? "", v => { const x = parseInt(v, 10); if (x > 0) campo.filas_min = x; else delete campo.filas_min; cambio(); }, { max: 2 }));
  }
  caja.append(h("p", { class: "nota" }, campo._orig && campo._orig !== campo.clave
    ? `Al guardar, «${campo._orig}» pasa a llamarse «${campo.clave}» en todas las fichas${n ? ` (${n} con datos)` : ""}.`
    : n ? `Tiene datos en ${n} ficha${n === 1 ? "" : "s"} del mundo.` : "Ninguna ficha tiene todavía este dato."));
  return caja;
}

async function quitarCampo(f, i, n) {
  const c = f.campos[i];
  if (n && !(await confirmar("Quitar el campo", `«${c.nombre || c.clave}» tiene datos en ${n} ficha${n === 1 ? "" : "s"}. Los datos se quedan en las fichas, pero O.R.C.O. dejará de mostrarlos.`, "Quitar"))) return;
  f.campos.splice(i, 1); cambio(true);
}
async function nuevoTipo() {
  const nombre = prompt("Nombre del tipo de ficha nuevo (por ejemplo, Nave o Seguidor):");
  if (!nombre || !nombre.trim()) return;
  const tipo = claveDe(nombre).replace(/ñ/g, "n") || "tipo";
  if (S.fichas[tipo]) { alert("Ya hay un tipo de ficha con ese nombre."); return; }
  S.fichas[tipo] = { nombre: nombre.trim(), carpeta: nombre.trim().replace(/[\\/:*?"<>|]/g, " ").trim(), campos: [{ clave: "nombre", nombre: "Nombre", tipo: "texto", obligatorio: true, _orig: "nombre" }] };
  SECCION = "ficha:" + tipo; cambio(true);
}
async function quitarTipo(tipo) {
  const f = S.fichas[tipo];
  if (!(await confirmar("Quitar el tipo de ficha", `«${f.nombre}» deja de estar en el sistema. Su carpeta ${f.carpeta}/ y sus fichas no se borran.`, "Quitar"))) return;
  delete S.fichas[tipo]; SECCION = "identidad"; cambio(true);
}

// ───────────────────────────────── biblioteca: guardar este sistema, traer otro, duplicar, quitar, exportar e importar
let BIBLIO = null;
async function api(url, cuerpo) {
  const r = await fetch(url, cuerpo instanceof FormData ? { method: "POST", body: cuerpo }
    : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(cuerpo || {}) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw Object.assign(new Error(j.error || "No se pudo hacer."), { datos: j });
  return j;
}
async function pintarBiblioteca(c) {
  $("titulo").textContent = "Biblioteca";
  c.append(h("p", { class: "intro" }, "Aquí se guardan sistemas para empezar otros mundos con ellos o pasárselos a otra persona. Los de serie vienen con O.R.C.O.; los tuyos son carpetas en tu carpeta de mundos. Un mundo siempre juega con su propia copia."));
  const carga = h("p", { class: "nota" }, "Cargando…"); c.append(carga);
  try { BIBLIO = await (await fetch("/api/sistema/biblioteca")).json(); } catch { carga.textContent = "No se pudo cargar la biblioteca."; return; }
  carga.remove();
  const importar = h("input", { type: "file", accept: ".zip,application/zip", hidden: true, onchange: e => importarZip(e.target.files[0]) });
  if (MODO === "mundo") c.append(h("h3", {}, "Este mundo"),
    h("div", { class: "botonera" },
      h("button", { class: "celda", onclick: guardarEnBiblioteca }, ico("save"), "Guardar en la biblioteca…"),
      h("a", { class: "celda", href: "/api/sistema/exportar", download: "" }, ico("external-link"), "Exportar .zip"),
      h("button", { class: "celda", onclick: () => importar.click() }, ico("plus"), "Importar .zip…"), importar));
  else c.append(h("div", { class: "botonera" }, h("button", { class: "celda", onclick: () => importar.click() }, ico("plus"), "Importar .zip…"), importar));
  c.append(h("p", { class: "nota" }, `Los tuyos se guardan en ${BIBLIO.carpeta}`), h("h3", {}, `Sistemas · ${BIBLIO.sistemas.length}`));
  const lista = h("div", { class: "biblio" });
  for (const s of BIBLIO.sistemas) {
    lista.append(h("div", { class: "biblio-fila" },
      h("div", { class: "biblio-datos" },
        h("b", {}, s.nombre), h("span", { class: "insignia" + (s.origen === "tuya" ? " tuya" : "") }, s.origen === "tuya" ? "Tuyo" : "De serie"),
        h("small", {}, `${Object.values(s.tipos).join(" · ")} · reglas de serie: ${s.id}`),
        s.descripcion ? h("small", {}, s.descripcion) : null),
      h("div", { class: "biblio-acciones" },
        h("a", { class: "celda", href: "/sistema?ref=" + encodeURIComponent(s.ref) }, s.origen === "tuya" ? "Editar" : "Ver"),
        MODO === "mundo" ? h("button", { class: "celda", onclick: () => traer(s) }, "Usar en este mundo") : null,
        h("button", { class: "celda", onclick: () => duplicar(s) }, "Duplicar…"),
        h("a", { class: "celda", href: "/api/sistema/exportar?ref=" + encodeURIComponent(s.ref), download: "" }, "Exportar"),
        s.origen === "tuya" ? h("button", { class: "celda peligro", onclick: () => quitarDeBiblioteca(s) }, "Quitar") : null)));
  }
  c.append(lista);
  orcoPintarIconos(c);
}
async function guardarEnBiblioteca() {
  if (limpio() !== ORIG && !(await confirmar("Cambios sin guardar", "Se guardará en la biblioteca la última versión guardada del sistema, sin los cambios que aún no has guardado.", "Seguir"))) return;
  const nombre = prompt("Nombre con el que guardarlo en la biblioteca:", S.nombre_corto || S.nombre || "");
  if (!nombre || !nombre.trim()) return;
  try { await api("/api/sistema/biblioteca/guardar", { nombre }); }
  catch (e) {
    if (!e.datos?.existe || !(await confirmar("Ya existe", `Ya hay un sistema «${nombre}» en tu biblioteca. ¿Lo sustituyes por este?`, "Sustituir"))) { if (!e.datos?.existe) aviso(e.message, "mal"); return; }
    try { await api("/api/sistema/biblioteca/guardar", { nombre, sobrescribir: true }); } catch (e2) { aviso(e2.message, "mal"); return; }
  }
  aviso(`Guardado en la biblioteca como «${nombre.trim()}».`, "bien"); pintar();
}
async function traer(s) {
  if (limpio() !== ORIG && !(await confirmar("Cambios sin guardar", "Si usas otro sistema, los cambios que no has guardado se pierden.", "Seguir"))) return;
  const otrasReglas = s.id !== S.id;
  if (!(await confirmar("Usar en este mundo", `Este mundo pasará a jugar con una copia de «${s.nombre}». El sistema de ahora se guarda al lado, en una carpeta «Sistema (antes …)». Las fichas no se tocan: los campos que el sistema nuevo no tenga se conservan en ellas, aunque no se vean.` +
      (otrasReglas ? ` Ojo: usa otras reglas de serie (${s.id} en vez de ${S.id}), así que la Mesa cambia de grimorio.` : ""), "Usar"))) return;
  try { const j = await api("/api/sistema/biblioteca/traer", { ref: s.ref }); ORIG = ""; await cargar(); SECCION = "identidad"; pintar(); aviso(`Este mundo juega ahora con «${j.nombre}».`, "bien"); }
  catch (e) { aviso(e.message, "mal"); }
}
async function duplicar(s, abrir = false) {
  const nombre = prompt(`Nombre de la copia de «${s.nombre}»:`, `${s.nombre_corto || s.nombre} (copia)`);
  if (!nombre || !nombre.trim()) return;
  try {
    const j = await api("/api/sistema/biblioteca/duplicar", { ref: s.ref, nombre });
    if (abrir) { location.href = "/sistema?ref=" + encodeURIComponent(j.ref); return; }
    aviso(`Duplicado como «${nombre.trim()}».`, "bien"); pintar();
  } catch (e) { aviso(e.message, "mal"); }
}
async function quitarDeBiblioteca(s) {
  if (!(await confirmar("Quitar de la biblioteca", `«${s.nombre}» se borra de tu biblioteca. Los mundos que lo usan no se enteran: cada uno tiene su copia.`, "Quitar"))) return;
  try { await api("/api/sistema/biblioteca/quitar", { ref: s.ref }); aviso(`«${s.nombre}» quitado de la biblioteca.`, "bien"); pintar(); }
  catch (e) { aviso(e.message, "mal"); }
}
async function importarZip(fichero, nombre) {
  if (!fichero) return;
  const datos = new FormData(); datos.append("zip", fichero); if (nombre) datos.append("nombre", nombre);
  try { const j = await api("/api/sistema/importar", datos); aviso(`Importado a la biblioteca como «${j.nombre}».`, "bien"); pintar(); }
  catch (e) {
    if (e.datos?.existe) { const otro = prompt(e.message + "\nOtro nombre:"); if (otro && otro.trim()) return importarZip(fichero, otro); return; }
    aviso(e.message, "mal");
  }
}

// ───────────────────────────────── vista previa de la ficha
function pintarPrevia() {
  const p = $("previa"); p.replaceChildren();
  if (SECCION === "biblioteca") {
    p.append(h("p", { class: "nota" }, "«Usar en este mundo» sustituye la copia del mundo por la del sistema elegido; la de antes se guarda al lado."),
      h("p", { class: "nota" }, "«Duplicar» sirve para hacer tu versión de uno de serie («AD&D 2e casero»): sigue las mismas reglas de serie, con tus campos y nombres."),
      h("p", { class: "nota" }, "El .zip se pasa a otra persona, que lo importa en su biblioteca."));
    return;
  }
  if (!SECCION.startsWith("ficha:")) {
    p.append(h("p", { class: "nota" }, "Elige un tipo de ficha a la izquierda para ver aquí cómo queda."),
      h("p", { class: "nota" }, "El «papel» de un campo le dice a la Mesa qué es: la vida, la defensa, el dado que se tira para los PG… Así la iniciativa y los encuentros funcionan con cualquier sistema."));
    return;
  }
  const f = S.fichas[SECCION.slice(6)];
  if (!f) return;
  let grupoActual = null, caja = p;
  for (const c of f.campos || []) {
    if ((c.grupo || null) !== grupoActual) {
      grupoActual = c.grupo || null;
      caja = h("fieldset", {}, grupoActual ? h("legend", {}, grupoActual) : null); p.append(caja);
    }
    const etq = h("span", { class: "etq" }, c.nombre || c.clave || "—", c.obligatorio ? " *" : "", c.papel ? h("em", { title: PAPELES[c.papel] }, PAPEL_CORTO[c.papel] || c.papel) : null);
    let control;
    if (c.tipo === "tabla") control = h("table", {}, h("thead", {}, h("tr", {}, (c.columnas || []).map(col => h("th", {}, col.nombre || col.clave)))),
      h("tbody", {}, h("tr", {}, (c.columnas || []).map(() => h("td", {})))));
    else if (c.tipo === "lista") control = selector([["", "—"], ...(c.opciones || []).map(o => [o, o])], "", () => {}, { tabindex: -1 });
    else if (c.tipo === "texto_largo") control = h("textarea", { rows: 2, tabindex: -1, readonly: true });
    else control = h("input", { tabindex: -1, readonly: true, class: c.tipo === "numero" ? "num" : null });
    caja.append(h("label", { class: c.tipo === "tabla" || c.tipo === "texto_largo" ? "ancho" : null }, etq, control));
  }
  orcoPintarIconos(p);
}

// ───────────────────────────────── pintar, cargar, guardar
function pintar() {
  pintarIndice();
  const c = $("contenido"); c.replaceChildren();
  if (SECCION === "identidad") pintarIdentidad(c);
  else if (SECCION === "dados") pintarDados(c);
  else if (SECCION === "iniciativa") pintarIniciativa(c);
  else if (SECCION.startsWith("ficha:") && S.fichas[SECCION.slice(6)]) pintarFicha(c, SECCION.slice(6));
  else if (SECCION === "biblioteca") pintarBiblioteca(c);
  else { SECCION = "identidad"; return pintar(); }
  c.inert = !EDITABLE && SECCION !== "biblioteca";          // un sistema de serie se ve, no se toca
  actualizarEstado(); pintarPrevia();
}
function aviso(texto, tipo = "") { const a = $("aviso"); a.textContent = texto; a.className = "aviso " + tipo; a.hidden = !texto; }

async function cargar() {
  if (MODO === "biblioteca") { SECCION = "biblioteca"; $("guardar").hidden = true; return pintar(); }
  const r = await fetch(conRef("/api/sistema")), j = await r.json();
  if (!r.ok) { aviso(j.error || "No se pudo cargar el sistema.", "mal"); $("contenido").replaceChildren(); return; }
  ({ papeles: PAPELES, tipos: TIPOS, temas: TEMAS, tipos_ficha: TIPOS_FICHA, uso: USO, version: VERSION } = j);
  EDITABLE = j.editable !== false;
  S = j.datos; S.fichas ||= {}; marcar(); ORIG = limpio();
  try { const s = sessionStorage.getItem("orco.sistema.seccion" + MODO); if (s && (MODO === "mundo" || s !== "biblioteca")) SECCION = s; } catch {}
  if (!EDITABLE) { $("guardar").hidden = true;
    const avisoSerie = h("div", {}, `«${S.nombre}» es un sistema de serie: se puede ver, pero no cambiar. `,
      h("button", { class: "celda", onclick: () => duplicar({ ref: REF, nombre: S.nombre, nombre_corto: S.nombre_corto }, true) }, "Duplicar para editarlo…"));
    const a = $("aviso"); a.replaceChildren(avisoSerie); a.className = "aviso"; a.hidden = false; }
  pintar();
}

async function guardar() {
  if ($("guardar").disabled) return;
  const renombres = {}, titulos = {};
  for (const [tipo, f] of Object.entries(S.fichas)) for (const c of f.campos || []) {
    if (c._orig && c._orig !== c.clave) (renombres[tipo] ||= {})[c._orig] = c.clave;
    if (c.tipo === "tabla" && c._origNombre && c._origNombre !== c.nombre) (titulos[tipo] ||= {})[c.clave] = [c._origNombre, c.nombre];
  }
  $("guardar").disabled = true; $("cambios").textContent = "Guardando…";
  const datos = sinMarcas(S);
  const r = await fetch(conRef("/api/sistema"), { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ datos, version: VERSION, renombres, titulos }) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) { aviso(j.error || "No se pudo guardar.", "mal"); actualizarEstado(); return; }
  VERSION = j.version; USO = j.uso; marcar(); ORIG = limpio();
  aviso(j.fichas_cambiadas ? `Guardado. Se han actualizado ${j.fichas_cambiadas} ficha${j.fichas_cambiadas === 1 ? "" : "s"} del mundo.` : "", "bien");
  pintar();
}

function confirmar(titulo, texto, si = "Aceptar") {
  return new Promise(res => {
    const d = $("dlg"); $("dlgTitulo").textContent = titulo; $("dlgTexto").textContent = texto; $("dlgSi").textContent = si;
    const fin = v => { d.close(); res(v); };
    $("dlgSi").onclick = () => fin(true); $("dlgNo").onclick = () => fin(false); d.oncancel = () => fin(false);
    d.showModal();
  });
}

$("guardar").addEventListener("click", guardar);
document.addEventListener("keydown", e => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") { e.preventDefault(); guardar(); } });
window.addEventListener("beforeunload", e => { if (S && limpio() !== ORIG) { e.preventDefault(); e.returnValue = ""; } });
const _pintar = pintar;
pintar = function () { try { sessionStorage.setItem("orco.sistema.seccion" + MODO, SECCION); } catch {} _pintar(); orcoPintarIconos(document.body); };
orcoPintarIconos(document.body);
cargar();
