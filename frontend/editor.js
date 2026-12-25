// Editor de Markdown de O.R.C.O.: CodeMirror 6 con vista enriquecida (como la edición en vivo de Obsidian)
// y lectura con markdown-it. Se empaqueta con `npm run build` en static/vendor/orco-editor.js → window.OrcoEditor
import { EditorState } from "@codemirror/state";
import { EditorView, keymap, Decoration, ViewPlugin, WidgetType, drawSelection, placeholder } from "@codemirror/view";
import { defaultKeymap, history, historyKeymap, indentWithTab } from "@codemirror/commands";
import { markdown, markdownLanguage } from "@codemirror/lang-markdown";
import { syntaxTree, syntaxHighlighting, HighlightStyle } from "@codemirror/language";
import { tags as t } from "@lezer/highlight";
import { autocompletion } from "@codemirror/autocomplete";
import { searchKeymap, highlightSelectionMatches } from "@codemirror/search";
import MarkdownIt from "markdown-it";
import yaml from "js-yaml";
import { crearVisual, accion, activo, TIPOS_AVISO, avisosDOM, claseAviso, datosAviso, cambiarAviso, nombreAviso } from "./visual.js";

const ENLACE = /(!?)\[\[([^\]|#]+)(#[^\]|]*)?(?:\|([^\]]+))?\]\]/g;          // [[nota]], [[nota|texto]], ![[imagen.png]]
const TAREA = /^(\s*[-*+] )\[( |x|X)\]/;
const IMAGEN = /\.(png|jpe?g|gif|webp|svg|avif)$/i;

const estilo = HighlightStyle.define([
  { tag: t.heading1, fontSize: "1.6em", fontWeight: "700" }, { tag: t.heading2, fontSize: "1.35em", fontWeight: "700" },
  { tag: t.heading3, fontSize: "1.15em", fontWeight: "700" }, { tag: [t.heading4, t.heading5, t.heading6], fontWeight: "700" },
  { tag: t.strong, fontWeight: "700" }, { tag: t.emphasis, fontStyle: "italic" }, { tag: t.strikethrough, textDecoration: "line-through" },
  { tag: t.link, color: "var(--form)" }, { tag: t.url, color: "var(--tenue)" }, { tag: t.monospace, fontFamily: "var(--mono)", background: "var(--papel2)" },
  { tag: t.quote, color: "var(--tenue)", fontStyle: "italic" }, { tag: t.processingInstruction, color: "var(--tenue)" },
  { tag: t.contentSeparator, color: "var(--regla)" },
]);

const AVISO = /^(\s*>\s*)\[!(\w+)\][-+]?\s*(.*)$/;               // > [!INFO] título (cajas de aviso de Obsidian)
const tipoAviso = t => (t = t.toLowerCase(), /^(tip|hint|important|success|check|done)$/.test(t) ? "ok" : /^(warning|caution|attention)$/.test(t) ? "ojo"
  : /^(danger|error|bug|failure|fail|missing)$/.test(t) ? "peligro" : /^(quote|cite|example|abstract|summary|tldr)$/.test(t) ? "cita" : "info");
class Etiqueta extends WidgetType {
  constructor(texto, tipo) { super(); this.texto = texto; this.tipo = tipo; }
  eq(o) { return o.texto === this.texto && o.tipo === this.tipo; }
  toDOM() { const s = document.createElement("span"); s.className = "cm-aviso-t"; s.textContent = this.texto; return s; }
}
class Oculto extends WidgetType { toDOM() { return document.createElement("span"); } }
class EnlaceW extends WidgetType {
  constructor(nota, texto, abrir) { super(); this.nota = nota; this.texto = texto; this.abrir = abrir; }
  eq(o) { return o.nota === this.nota && o.texto === this.texto; }
  toDOM() { const a = document.createElement("a"); a.className = "cm-enlace"; a.textContent = this.texto; a.title = this.nota;
    a.onmousedown = e => { e.preventDefault(); this.abrir(this.nota); }; return a; }
  ignoreEvent() { return false; }
}
class ImagenW extends WidgetType {
  constructor(src) { super(); this.src = src; }
  eq(o) { return o.src === this.src; }
  toDOM() { const i = document.createElement("img"); i.src = this.src; i.className = "cm-imagen"; return i; }
}
class CasillaW extends WidgetType {
  constructor(hecho, pos) { super(); this.hecho = hecho; this.pos = pos; }
  eq(o) { return o.hecho === this.hecho && o.pos === this.pos; }
  toDOM(view) { const c = document.createElement("input"); c.type = "checkbox"; c.checked = this.hecho; c.className = "cm-casilla";
    c.onmousedown = e => { e.preventDefault(); view.dispatch({ changes: { from: this.pos, to: this.pos + 1, insert: this.hecho ? " " : "x" } }); }; return c; }
  ignoreEvent() { return false; }
}

function vistaEnriquecida(opts) {
  const ocultar = Decoration.replace({ widget: new Oculto() });
  const construir = view => {
    const { state } = view, activas = new Set(), deco = [];
    for (const r of state.selection.ranges) {                  // en las líneas con cursor se ve el Markdown tal cual
      for (let l = state.doc.lineAt(r.from).number; l <= state.doc.lineAt(r.to).number; l++) activas.add(l);
    }
    const activa = pos => activas.has(state.doc.lineAt(pos).number);
    for (const { from, to } of view.visibleRanges) {
      syntaxTree(state).iterate({ from, to, enter: n => {
        const nombre = n.name;
        const h = /^ATXHeading(\d)$/.exec(nombre);
        if (h) deco.push(Decoration.line({ class: "cm-h cm-h" + h[1] }).range(state.doc.lineAt(n.from).from));
        if (nombre === "Blockquote") {
          const primera = state.doc.lineAt(n.from), av = AVISO.exec(primera.text), tipo = av && tipoAviso(av[2]);
          for (let p = n.from; p <= n.to;) { const l = state.doc.lineAt(p); deco.push(Decoration.line({ class: av ? "cm-aviso cm-aviso-" + tipo + (l.number === primera.number ? " cm-aviso-1" : "") : "cm-cita" }).range(l.from)); p = l.to + 1; }
          if (av && !activas.has(primera.number)) {          // fuera de la línea activa, «> [!INFO] Título» se ve como «INFO · Título»
            const fin = primera.from + av[1].length + primera.text.slice(av[1].length).indexOf("]") + 1;
            deco.push(Decoration.replace({ widget: new Etiqueta(av[2].toUpperCase() + (av[3] ? " · " : ""), tipo) }).range(primera.from, Math.min(primera.to, fin + (primera.text[fin - primera.from] === " " ? 1 : 0))));
          }
        }
        if (nombre === "FencedCode") for (let p = n.from; p <= n.to;) { const l = state.doc.lineAt(p); deco.push(Decoration.line({ class: "cm-bloque" }).range(l.from)); p = l.to + 1; }
        if (nombre === "HorizontalRule" && !activa(n.from)) deco.push(Decoration.line({ class: "cm-raya" }).range(state.doc.lineAt(n.from).from));
        if (activa(n.from)) return;
        if (nombre === "HeaderMark") { const fin = Math.min(n.to + 1, state.doc.lineAt(n.from).to); deco.push(ocultar.range(n.from, fin)); }
        else if (["EmphasisMark", "CodeMark", "StrikethroughMark", "QuoteMark"].includes(nombre)) { if (n.to > n.from) deco.push(ocultar.range(n.from, n.to)); }
        else if (nombre === "HorizontalRule") deco.push(ocultar.range(n.from, n.to));
        else if (nombre === "Link") {                          // [texto](url): se ve solo el texto
          const txt = state.sliceDoc(n.from, n.to), m = /^\[([^\]]*)\]\(([^)]*)\)$/.exec(txt);
          if (m) { deco.push(ocultar.range(n.from, n.from + 1)); deco.push(Decoration.mark({ class: "cm-enlace-ext" }).range(n.from + 1, n.from + 1 + m[1].length)); deco.push(ocultar.range(n.from + 1 + m[1].length, n.to)); }
        }
        else if (nombre === "Image") {
          const m = /^!\[[^\]]*\]\(([^)\s]+)/.exec(state.sliceDoc(n.from, n.to));
          if (m) deco.push(Decoration.replace({ widget: new ImagenW(opts.urlArchivo(m[1])) }).range(n.from, n.to));
        }
      } });
      for (let l = state.doc.lineAt(from).number; l <= state.doc.lineAt(to).number; l++) {
        const linea = state.doc.line(l), tx = linea.text;
        const tm = TAREA.exec(tx);
        if (tm) { const pos = linea.from + tm[1].length + 1, hecho = tm[2] !== " ";
          if (!activas.has(l)) deco.push(Decoration.replace({ widget: new CasillaW(hecho, pos) }).range(linea.from + tm[1].length - 2, linea.from + tm[0].length));
          if (hecho) deco.push(Decoration.line({ class: "cm-hecha" }).range(linea.from)); }
        if (activas.has(l)) continue;
        for (const m of tx.matchAll(ENLACE)) {
          const a = linea.from + m.index, b = a + m[0].length, nota = m[2].trim();
          if (m[1] && IMAGEN.test(nota)) deco.push(Decoration.replace({ widget: new ImagenW(opts.urlArchivo(nota)) }).range(a, b));
          else deco.push(Decoration.replace({ widget: new EnlaceW(nota, (m[4] || nota + (m[3] || "")).trim(), opts.abrir) }).range(a, b));
        }
      }
    }
    return Decoration.set(deco.sort((x, y) => x.from - y.from || x.value.startSide - y.value.startSide), true);
  };
  return ViewPlugin.fromClass(class {
    constructor(view) { this.decorations = construir(view); }
    update(u) { if (u.docChanged || u.viewportChanged || u.selectionSet || syntaxTree(u.startState) !== syntaxTree(u.state)) this.decorations = construir(u.view); }
  }, { decorations: v => v.decorations });
}

function completarEnlaces(opts) {                             // [[ → nombres de notas
  return ctx => {
    const m = ctx.matchBefore(/\[\[[^\]\n]*/); if (!m) return null;
    return { from: m.from + 2, options: opts.notas().map(n => ({ label: n, apply: n + "]]" })), validFor: /^[^\]\n]*$/ };
  };
}

function crear(padre, opts) {
  const alCambiar = EditorView.updateListener.of(u => { if (u.docChanged) opts.cambio && opts.cambio(); });
  const clicEnlace = EditorView.domEventHandlers({ mousedown(e, view) {      // Ctrl/Cmd+clic sobre un [[enlace]] en la línea activa
    if (!(e.ctrlKey || e.metaKey)) return false;
    const pos = view.posAtCoords({ x: e.clientX, y: e.clientY }); if (pos == null) return false;
    const linea = view.state.doc.lineAt(pos);
    for (const m of linea.text.matchAll(ENLACE)) { const a = linea.from + m.index; if (pos >= a && pos <= a + m[0].length) { e.preventDefault(); opts.abrir(m[2].trim()); return true; } }
    return false;
  } });
  const view = new EditorView({ parent: padre, state: EditorState.create({ doc: opts.texto || "", extensions: [
    history(), drawSelection(), highlightSelectionMatches(), EditorView.lineWrapping, placeholder(opts.crudo ? "El Markdown de la nota, con su cabecera entre líneas ---" : "Escribe aquí… [[ para enlazar otra nota"),
    markdown({ base: markdownLanguage }), syntaxHighlighting(estilo), ...(opts.crudo ? [] : [vistaEnriquecida(opts)]), autocompletion({ override: [completarEnlaces(opts)] }),
    keymap.of([...defaultKeymap, ...historyKeymap, ...searchKeymap, indentWithTab]), alCambiar, clicEnlace,
  ] }) });
  return {
    view,
    texto: () => view.state.doc.toString(),
    poner: tx => view.dispatch({ changes: { from: 0, to: view.state.doc.length, insert: tx }, selection: { anchor: 0 } }),
    foco: () => view.focus(),
  };
}

function leer(md, opts) {                                     // modo lectura: Markdown → HTML, con [[enlaces]], imágenes, avisos y columnas
  const it = new MarkdownIt({ html: false, linkify: true, typographer: true });
  const html = it.render(md.replace(ENLACE, (todo, img, nota, anc, txt) => {
    nota = nota.trim();
    if (img && IMAGEN.test(nota)) return `![${nota}](${opts.urlArchivo(nota)})`;
    return `[${(txt || nota + (anc || "")).trim()}](#nota:${encodeURIComponent(nota)})`;
  }).replace(/^(\s*[-*+] )\[( |x|X)\]/gm, (_, a, x) => `${a}${x === " " ? "☐" : "☑"}`));
  const t = document.createElement("template"); t.innerHTML = html; avisosDOM(t.content);
  for (const d of t.content.querySelectorAll("[data-aviso]")) {      // misma pinta que antes: «aviso aviso-<clase>» con su título
    d.className = "aviso aviso-" + claseAviso(d.getAttribute("data-aviso"));
    const tit = document.createElement("div"); tit.className = "aviso-t"; tit.textContent = d.getAttribute("data-titulo") || nombreAviso(d.getAttribute("data-aviso"));
    d.prepend(tit);
  }
  for (const d of t.content.querySelectorAll("[data-columnas]")) { d.className = "columnas"; d.style.setProperty("--n", d.querySelectorAll(":scope > [data-columna]").length); }
  for (const d of t.content.querySelectorAll("[data-columna]")) d.className = "columna";
  const div = document.createElement("div"); div.append(t.content); return div.innerHTML;
}

window.OrcoEditor = { crear, leer, crearVisual, accion, activo, TIPOS_AVISO, datosAviso, cambiarAviso, yaml: { load: t => yaml.load(t), dump: o => yaml.dump(o, { lineWidth: -1, noRefs: true, sortKeys: false }) } };
