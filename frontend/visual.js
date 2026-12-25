// Editor visual de O.R.C.O. (modo «Visual» del módulo Campaña): TipTap con Markdown de ida y vuelta (tiptap-markdown).
// Lo propio de Obsidian se conserva al guardar: [[enlaces]], ![[imágenes]], avisos «> [!info] Título», casillas, tablas
// y columnas («> [!columnas]» con un «> > [!col]» por columna, que en Obsidian se ven como avisos anidados).
import { Editor, Node, mergeAttributes, InputRule } from "@tiptap/core";
import StarterKit from "@tiptap/starter-kit";
import TaskList from "@tiptap/extension-task-list";
import TaskItem from "@tiptap/extension-task-item";
import Table from "@tiptap/extension-table";
import TableRow from "@tiptap/extension-table-row";
import TableHeader from "@tiptap/extension-table-header";
import TableCell from "@tiptap/extension-table-cell";
import Image from "@tiptap/extension-image";
import Placeholder from "@tiptap/extension-placeholder";
import Link from "@tiptap/extension-link";
import HardBreak from "@tiptap/extension-hard-break";
import { Markdown } from "tiptap-markdown";
import { DOMSerializer } from "@tiptap/pm/model";
import Text from "@tiptap/extension-text";

// Escapar solo lo imprescindible: lo que al principio de una línea la convertiría en título, cita o lista. El resto del texto se
// guarda tal cual (las notas vienen de Markdown y se editan también en Obsidian: nada de «\*», «\[^1\]» ni «&lt;»).
// tiptap-markdown lleva su propia copia de prosemirror-markdown: se cambia «esc» en la clase que usa de verdad.
function escMinimo(str, startOfLine = false) {
  if (!startOfLine) return str;
  return str.replace(/^(#{1,6}\s|>|[-+*]\s)/, "\\$1").replace(/^(\d+)([.)]\s)/, "$1\\$2");
}
function parchearEsc(state) {
  let proto = state;
  while (proto && !Object.prototype.hasOwnProperty.call(proto, "esc")) proto = Object.getPrototypeOf(proto);
  if (proto && proto.esc !== escMinimo) proto.esc = escMinimo;
}
const TextoTalCual = Text.extend({
  addStorage: () => ({ markdown: { serialize(state, node) { parchearEsc(state); state.text(node.text, !state.inAutolink); }, parse: {} } }),
});

export const TIPOS_AVISO = [["info", "Info"], ["nota", "Nota"], ["tip", "Consejo"], ["warning", "Ojo"], ["danger", "Peligro"], ["quote", "Cita"], ["example", "Ejemplo"]];
const IMAGEN = /\.(png|jpe?g|gif|webp|svg|avif)$/i;
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
export const nombreAviso = t => (TIPOS_AVISO.find(([v]) => v === String(t).toLowerCase())?.[1] || String(t)).toUpperCase();
export const claseAviso = t => (t = String(t).toLowerCase(), /^(tip|hint|important|success|check|done)$/.test(t) ? "ok" : /^(warning|caution|attention)$/.test(t) ? "ojo"
  : /^(danger|error|bug|failure|fail|missing)$/.test(t) ? "peligro" : /^(quote|cite|example|abstract|summary|tldr)$/.test(t) ? "cita" : "info");

const esColumnas = el => !!el && (el.hasAttribute?.("data-columnas")
  || (el.tagName === "BLOCKQUOTE" && /^\[!columnas\]/i.test(el.firstElementChild?.textContent || "")));
// ── Markdown → DOM: los blockquote que empiezan por [!tipo] pasan a ser avisos o columnas (lo usan Visual y Leer)
export function avisosDOM(raiz) {
  for (const bq of [...raiz.querySelectorAll("blockquote")].reverse()) {           // de dentro afuera: primero las columnas
    const p = bq.firstElementChild;
    if (!p || p.tagName !== "P" || !p.firstChild || p.firstChild.nodeType !== 3) continue;
    const m = /^\[!([\w-]+)\]([-+]?)[ \t]*([^\n]*)(\n?)/.exec(p.firstChild.textContent);
    if (!m) continue;
    const tipo = m[1].toLowerCase(), titulo = m[3].trim(), pliegue = m[2];
    // quita «[!tipo] título» (y el salto que la sigue) del primer párrafo; si se queda vacío, fuera
    p.firstChild.textContent = p.firstChild.textContent.slice(m[0].length);
    if (!m[4] && p.firstChild.nextSibling?.tagName === "BR") p.firstChild.nextSibling.remove();
    if (!p.firstChild.textContent) p.firstChild.remove();
    if (!p.textContent.trim() && !p.querySelector("img,a")) p.remove();
    const div = document.createElement("div");
    if (tipo === "columnas") div.setAttribute("data-columnas", "");
    else if (tipo === "col" && esColumnas(bq.parentElement)) div.setAttribute("data-columna", "");
    else { div.setAttribute("data-aviso", tipo); div.setAttribute("data-titulo", titulo); if (pliegue) div.setAttribute("data-pliegue", pliegue); }
    const cuerpo = document.createElement("div"); cuerpo.className = "aviso-c";
    while (bq.firstChild) cuerpo.append(bq.firstChild);
    if (!div.hasAttribute("data-aviso")) { while (cuerpo.firstChild) div.append(cuerpo.firstChild); }
    else div.append(cuerpo);
    bq.replaceWith(div);
  }
  return raiz;
}

// ── [[enlace]] e ![[imagen]] en el Markdown → HTML que entienden los nodos de abajo
function reglaEnlaces(md, urlArchivo) {
  md.inline.ruler.before("link", "wiki", (state, silent) => {
    const src = state.src.slice(state.pos);
    const m = /^(!?)\[\[([^\]|#\n]+)(#[^\]|\n]*)?(?:\|([^\]\n]+))?\]\]/.exec(src);   // [[nota#sección|texto]], ![[imagen.png|300]], ![[nota]]
    if (!m) return false;
    if (!silent) {
      const nota = m[2].trim(), tok = state.push("html_inline", "", 0);
      if (m[1] && IMAGEN.test(nota)) tok.content = `<img src="${esc(urlArchivo(nota))}" data-nota="${esc(nota + (m[4] ? "|" + m[4] : ""))}" alt="">`;
      else tok.content = `<a data-nota="${esc(nota + (m[3] || ""))}" data-texto="${esc(m[4] || "")}"${m[1] ? ' data-incrustar="1"' : ""}>${esc((m[4] || nota + (m[3] || "")).trim())}</a>`;
    }
    state.pos += m[0].length;
    return true;
  });
}

const EnlaceNota = opts => Node.create({
  name: "enlaceNota", group: "inline", inline: true, atom: true, selectable: true,
  addAttributes: () => ({ nota: { default: "" }, texto: { default: "" }, incrustar: { default: false } }),
  parseHTML: () => [{ tag: "a[data-nota]", getAttrs: el => ({ nota: el.getAttribute("data-nota"), texto: el.getAttribute("data-texto") || "",
                                                              incrustar: el.getAttribute("data-incrustar") === "1" }) }],
  renderHTML: ({ node }) => ["a", { class: "wiki" + (node.attrs.incrustar ? " incrustada" : ""), href: "#", "data-nota": node.attrs.nota,
                                    title: (node.attrs.incrustar ? "Nota incrustada: " : "") + node.attrs.nota }, (node.attrs.incrustar ? "⧉ " : "") + (node.attrs.texto || node.attrs.nota)],
  addStorage: () => ({ markdown: {
    serialize(state, node) { const { nota, texto, incrustar } = node.attrs; state.write(`${incrustar ? "!" : ""}[[${nota}${texto && texto !== nota ? "|" + texto : ""}]]`); },
    parse: { setup: md => reglaEnlaces(md, opts.urlArchivo) },
  } }),
  addInputRules() {                                            // escribir [[Nota]] o [[Nota|texto]] lo convierte en enlace
    return [new InputRule({ find: /\[\[([^\]|\n]+)(?:\|([^\]\n]+))?\]\]$/, handler: ({ state, range, match }) => {
      state.tr.replaceWith(range.from, range.to, this.type.create({ nota: match[1].trim(), texto: (match[2] || "").trim() }));
    } })];
  },
});

// un salto de línea dentro de un párrafo se guarda como un salto simple (Obsidian lo enseña como salto), no como «\» + salto
const SaltoDeLinea = HardBreak.extend({
  addStorage: () => ({ markdown: { serialize(state, node, parent, index) {
    for (let i = index + 1; i < parent.childCount; i++)
      if (parent.child(i).type !== node.type) { state.write("\n"); return; }
  }, parse: {} } }),
});

const Imagen = Image.extend({
  addAttributes() { return { ...this.parent?.(), nota: { default: null, parseHTML: el => el.getAttribute("data-nota") } }; },
  addStorage() { return { markdown: { serialize(state, node) {
    if (node.attrs.nota) state.write(`![[${node.attrs.nota}]]`);
    else state.write(`![${state.esc(node.attrs.alt || "")}](${node.attrs.src})`);
  }, parse: {} } }; },
});

// avisos, columnas y columna: la cabecera «[!tipo] título» y el contenido con «> » delante
function serializarBloque(cabecera) {
  // El contenido se escribe aparte y luego cada línea lleva «> » delante (así anidan bien avisos y columnas)
  return function (state, node) {
    const sub = new state.constructor(state.nodes, state.marks, state.options);
    sub.renderContent(node);
    const lineas = [cabecera(node), ...sub.out.replace(/\n+$/, "").split("\n")];
    state.wrapBlock("> ", null, node, () => {
      lineas.forEach((l, k) => {
        if (k) state.ensureNewLine();
        state.write(l);
        if (!l.trim()) state.out = state.out.replace(/[ \t]+$/, "");      // «>» y no «> » en las líneas vacías
      });
    });
  };
}
const Aviso = Node.create({
  name: "aviso", group: "block", content: "block+", defining: true,
  addAttributes: () => ({ tipo: { default: "info" }, titulo: { default: "" }, pliegue: { default: "" } }),
  parseHTML: () => [{ tag: "div[data-aviso]", contentElement: ".aviso-c",
                      getAttrs: el => ({ tipo: el.getAttribute("data-aviso") || "info", titulo: el.getAttribute("data-titulo") || "", pliegue: el.getAttribute("data-pliegue") || "" }) }],
  renderHTML: ({ node }) => ["div", { class: "aviso aviso-" + claseAviso(node.attrs.tipo), "data-aviso": node.attrs.tipo, "data-titulo": node.attrs.titulo },
    ["div", { class: "aviso-t", contenteditable: "false" }, (node.attrs.titulo || nombreAviso(node.attrs.tipo))], ["div", { class: "aviso-c" }, 0]],
  addStorage: () => ({ markdown: { serialize: serializarBloque(n => `[!${n.attrs.tipo}]${n.attrs.pliegue || ""}${n.attrs.titulo ? " " + n.attrs.titulo : ""}`), parse: {} } }),
  addKeyboardShortcuts() { return { Enter: ({ editor }) => salirConIntro(editor, ["aviso", "columna"]) }; },
});
// Intro en un párrafo vacío al final de un aviso o de una columna: salir del bloque (como en Obsidian)
function salirConIntro(editor, tipos) {
  const { state } = editor, { $from, empty } = state.selection;
  if (!empty || $from.parent.type.name !== "paragraph" || $from.parent.content.size) return false;
  for (let d = $from.depth - 1; d > 0; d--) {
    const nodo = $from.node(d);
    if (!tipos.includes(nodo.type.name)) continue;
    if ($from.index(d) !== nodo.childCount - 1 || nodo.childCount < 2) return false;
    let fuera = d;                                              // en una columna se sale del grupo de columnas entero
    if (nodo.type.name === "columna" && $from.node(d - 1)?.type.name === "columnas") fuera = d - 1;
    const tras = $from.after(fuera), tr = state.tr.delete($from.before(), $from.after());
    const pos = tr.mapping.map(tras);
    tr.insert(pos, state.schema.nodes.paragraph.create());
    editor.view.dispatch(tr.setSelection(state.selection.constructor.near(tr.doc.resolve(pos + 1))));
    return true;
  }
  return false;
}
const Columnas = Node.create({
  name: "columnas", group: "block", content: "columna{2,4}", defining: true, isolating: true,
  parseHTML: () => [{ tag: "div[data-columnas]" }],
  renderHTML: ({ node }) => ["div", { class: "columnas", "data-columnas": "", style: `--n:${node.childCount}` }, 0],
  addStorage: () => ({ markdown: { serialize: serializarBloque(() => "[!columnas]"), parse: {} } }),
});
const Columna = Node.create({
  name: "columna", content: "block+", defining: true, isolating: true,
  parseHTML: () => [{ tag: "div[data-columna]" }],
  renderHTML: () => ["div", { class: "columna", "data-columna": "" }, 0],
  addStorage: () => ({ markdown: { serialize: serializarBloque(() => "[!col]"), parse: {} } }),
});

export function crearVisual(padre, opts) {
  const ed = new Editor({
    element: padre,
    extensions: [
      StarterKit.configure({ codeBlock: {}, heading: { levels: [1, 2, 3, 4] }, hardBreak: false, text: false }), TextoTalCual,
      SaltoDeLinea,
      TaskList.extend({ addAttributes: () => ({ tight: { default: true } }) }), TaskItem.configure({ nested: true }),
      Table.configure({ resizable: false }), TableRow, TableHeader, TableCell,
      Imagen.configure({ inline: true }), Link.configure({ openOnClick: false, autolink: true }),
      Placeholder.configure({ placeholder: "Escribe aquí… [[Nota]] enlaza otra nota" }),
      EnlaceNota(opts), Aviso, Columnas, Columna,
      Markdown.configure({ html: true, tightLists: true, bulletListMarker: "-", linkify: true, breaks: true, transformPastedText: true }),
    ],
    content: "",
    onUpdate: () => { if (!ed._cargando) opts.cambio && opts.cambio(); },
  });
  // Markdown → DOM: avisos y columnas
  const md = ed.storage.markdown;
  const parserOriginal = md.parser.parse.bind(md.parser);
  md.parser.parse = (contenido, o) => {
    const html = parserOriginal(contenido, o);
    if (typeof html !== "string") return html;
    const t = document.createElement("template"); t.innerHTML = html; avisosDOM(t.content);
    const div = document.createElement("div"); div.append(t.content); return div.innerHTML;
  };
  ed.view.dom.addEventListener("click", e => {                   // clic en un [[enlace]] → abrir la nota
    const a = e.target.closest("a.wiki[data-nota]"); if (!a) return;
    e.preventDefault(); opts.abrir(a.getAttribute("data-nota").replace(/#.*$/, ""));
  });
  return {
    editor: ed,
    poner(texto) { ed._cargando = true; ed.commands.setContent(texto || "", false); ed._cargando = false; },
    texto: () => ed.storage.markdown.getMarkdown(),
    foco: () => ed.commands.focus(),
    seleccionHTML() {                                          // lo seleccionado, como HTML (para proyectar)
      const { from, to, empty } = ed.state.selection; if (empty) return "";
      const div = document.createElement("div");
      div.append(DOMSerializer.fromSchema(ed.schema).serializeFragment(ed.state.doc.slice(from, to).content));
      return div.innerHTML;
    },
    destruir: () => ed.destroy(),
  };
}
// ── acciones de la barra de herramientas
export function accion(v, que, arg) {
  const c = v.editor.chain().focus();
  switch (que) {
    case "p": return c.setParagraph().run();
    case "h": return c.toggleHeading({ level: arg }).run();
    case "b": return c.toggleBold().run();
    case "i": return c.toggleItalic().run();
    case "s": return c.toggleStrike().run();
    case "code": return c.toggleCode().run();
    case "ul": return c.toggleBulletList().run();
    case "ol": return c.toggleOrderedList().run();
    case "task": return c.toggleTaskList().run();
    case "cita": return c.toggleBlockquote().run();
    case "hr": return c.setHorizontalRule().run();
    case "deshacer": return c.undo().run();
    case "rehacer": return c.redo().run();
    case "tabla": return c.insertTable({ rows: 3, cols: 3, withHeaderRow: true }).run();
    case "fila": return c.addRowAfter().run();
    case "columnaTabla": return c.addColumnAfter().run();
    case "borrarFila": return c.deleteRow().run();
    case "borrarColumnaTabla": return c.deleteColumn().run();
    case "borrarTabla": return c.deleteTable().run();
    case "enlace": return c.insertContent({ type: "enlaceNota", attrs: { nota: arg.nota, texto: arg.texto || "" } }).run();
    case "imagen": return c.insertContent({ type: "image", attrs: { src: arg.src, nota: arg.nota || null } }).run();
    case "aviso": c.insertContent({ type: "aviso", attrs: { tipo: arg.tipo, titulo: arg.titulo || "" }, content: [{ type: "paragraph" }] }).run(); return dentroDelUltimo(v, "aviso");
    case "columnas": c.insertContent({ type: "columnas", content: Array.from({ length: arg }, () => ({ type: "columna", content: [{ type: "paragraph" }] })) }).run(); return dentroDelUltimo(v, "columnas");
  }
}
// tras insertar un bloque, el cursor va a su primer párrafo
function dentroDelUltimo(v, tipo) {
  const e = v.editor, hasta = e.state.selection.from;
  let pos = null;
  e.state.doc.nodesBetween(0, hasta, (n, p) => { if (n.type.name === tipo && p < hasta) pos = p; });
  if (pos === null) return;
  let dentro = pos + 1;
  e.state.doc.nodeAt(pos).descendants((n, p) => { if (dentro === pos + 1 && n.type.name === "paragraph") dentro = pos + 1 + p + 1; return dentro === pos + 1; });
  e.commands.setTextSelection(dentro);
}
// cambiar tipo o título de un aviso al pulsar su cabecera
export function datosAviso(v, el) {
  const pos = v.editor.view.posAtDOM(el, 0), $p = v.editor.state.doc.resolve(pos);
  for (let d = $p.depth; d > 0; d--) if ($p.node(d).type.name === "aviso") return { pos: $p.before(d), attrs: $p.node(d).attrs };
  return null;
}
export function cambiarAviso(v, pos, attrs) {
  const { tr } = v.editor.state, nodo = tr.doc.nodeAt(pos);
  if (nodo) v.editor.view.dispatch(tr.setNodeMarkup(pos, undefined, { ...nodo.attrs, ...attrs }));
}
export const activo = (v, que, arg) => {
  const e = v.editor;
  if (que === "h") return e.isActive("heading", { level: arg });
  const mapa = { b: "bold", i: "italic", s: "strike", code: "code", ul: "bulletList", ol: "orderedList", task: "taskList", cita: "blockquote", tabla: "table" };
  return mapa[que] ? e.isActive(mapa[que]) : false;
};
