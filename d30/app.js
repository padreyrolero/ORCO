// d30 privado — tiradas sobre las tablas traducidas y generadores de PNJ.

const POR_ID = Object.fromEntries(TABLAS.map((t) => [t.id, t]));
const d = (n) => 1 + Math.floor(Math.random() * n);
const $ = (sel) => document.querySelector(sel);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

// ───────── Lógica de tiradas ─────────
function enRango(r, n) {
  const [a, b] = r.split("-").map(Number);
  return n >= a && n <= (b || a);
}
function filaDe(parte, tirada) {
  const u = String(tirada % 10);
  for (const f of parte.filas) {
    const r = f[0];
    if (parte.clave === "u" && r === u) return f;
    if (parte.clave === "m5" && Number(r) === ((tirada - 1) % 5) + 1) return f;
    if ((parte.clave === "d30" || parte.clave === "d") && enRango(r, tirada)) return f;
  }
  return null;
}
// Resuelve [1=a, 2=b, 3=c] con una tirada extra
function resolver(texto) {
  return String(texto).replace(/\[((?:\d+=[^,\]]+,?\s*)+)\]/g, (m, dentro) => {
    const ops = dentro.split(/,\s*(?=\d+=)/).map((o) => o.replace(/^\d+=/, "").trim());
    const t = d(ops.length);
    return `${ops[t - 1]} ⟨1d${ops.length}: ${t}⟩`;
  });
}
function tirar(id, forzada) {
  const t = POR_ID[id];
  const tirada = forzada || d(t.dado || 30);
  const res = t.partes.map((p) => {
    const f = filaDe(p, tirada);
    return { parte: p, fila: f, valores: f ? f.slice(1).map(resolver) : ["—"] };
  });
  return { tabla: t, tirada, res };
}
const texto = (r, i = 0) => r.res[i].valores.join(", ");

// ───────── Vista de tablas ─────────
let tablaActual = null;
function pintarIndice() {
  const nav = $("#indice");
  nav.innerHTML = SECCIONES.map((s) => `
    <details ${s === "PNJ con clase" ? "open" : ""}><summary>${esc(s)}</summary>
      ${TABLAS.filter((t) => t.seccion === s).map((t) =>
        `<a href="#t/${encodeURIComponent(t.id)}" data-id="${esc(t.id)}">${esc(t.titulo)}</a>`).join("")}
    </details>`).join("");
}
function pintarTabla(id, resultado) {
  const t = POR_ID[id];
  if (!t) return;
  tablaActual = id;
  document.querySelectorAll("#indice a").forEach((a) => a.classList.toggle("activa", a.dataset.id === id));
  const marcadas = new Set();
  if (resultado) resultado.res.forEach((r) => r.fila && marcadas.add(r.fila));
  const dado = t.dado || 30;
  let h = `<h2>${esc(t.titulo)}</h2><p class="pag">${t.libro === "dm" ? "DM Companion" : "Sandbox"}, p. ${t.pagina}${t.dado ? ` · tira 1d${t.dado}` : ""}</p>`;
  if (t.nota) h += `<p class="nota">${esc(t.nota)}</p>`;
  if (!t.sinTirada) {
    h += `<div class="tirador"><button id="btn-tirar">🎲 Tirar 1d${dado}</button>
      <input id="manual" type="number" min="1" max="${dado}" placeholder="o tu tirada" inputmode="numeric"></div>`;
  }
  if (resultado) {
    h += `<div class="resultado"><span class="num">${resultado.tirada}</span><div>${resultado.res.map((r) =>
      `<p>${r.parte.nombre ? `<b>${esc(r.parte.nombre)}:</b> ` : ""}${esc(r.valores.join(" · "))}</p>`).join("")}</div></div>`;
  }
  for (const p of t.partes) {
    const etq = { d30: `1d${dado}`, u: "Unid.", d: "Dec.", m5: "Col." }[p.clave];
    h += `${p.nombre ? `<h3>${esc(p.nombre)}</h3>` : ""}<table><thead><tr>${t.sinTirada ? "" : `<th class="r">${etq}</th>`}${p.cols.map((c) => `<th>${esc(c)}</th>`).join("")}</tr></thead><tbody>`;
    for (const f of p.filas) {
      h += `<tr class="${marcadas.has(f) ? "marcada" : ""}">${t.sinTirada ? "" : `<td class="r">${esc(f[0])}</td>`}${f.slice(1).map((v) => `<td>${esc(v)}</td>`).join("")}</tr>`;
    }
    h += "</tbody></table>";
  }
  $("#tabla").innerHTML = h;
  const b = $("#btn-tirar");
  if (b) {
    b.onclick = () => pintarTabla(id, tirar(id));
    $("#manual").onchange = (e) => {
      const n = Number(e.target.value);
      if (n >= 1 && n <= dado) pintarTabla(id, tirar(id, n));
    };
  }
  if (resultado) $(".resultado").scrollIntoView({ block: "nearest", behavior: "smooth" });
}

// ───────── Generadores ─────────
const ESCALAS = POR_ID["ESC"].partes[0].filas; // [r, A, B, C, D]
const CARACS = ["FUE", "INT", "SAB", "DES", "CON", "CAR"];
function mapaEscalas(id) {
  const m = {};
  for (const f of POR_ID[id].partes[0].filas) for (const k of f[1].split(" / ")) m[k.trim()] = f.slice(2);
  return m;
}
const ESC_CLASE = mapaEscalas("ESC-CLASE");
const ESC_RAZA = mapaEscalas("ESC-RAZA");

function caracteristicas(letras) {
  const lado = d(2) - 1; // para los pares A/B* y B/A*
  return letras.map((l, i) => {
    const letra = l.includes("/") ? l.replace("*", "").split("/")[lado] : l;
    const t = d(30);
    const v = ESCALAS[t - 1][1 + "ABCD".indexOf(letra)];
    return `${CARACS[i]} ${v}`;
  }).join(" · ");
}

const EQUIPO = { "guerrero": "EQ-GUE", "paladín": "EQ-GUE", "explorador": "EQ-EXP", "elfo": "EQ-EXP", "enano": "EQ-ENA",
  "mediano": "EQ-MED", "clérigo": "EQ-CLE", "druida": "EQ-DRU", "mago": "EQ-MAG", "ilusionista": "EQ-MAG",
  "ladrón": "EQ-LAD", "asesino": "EQ-LAD", "monje": "EQ-MON" };
const GRUPO_MAGIA = { "clérigo": "CLE", "druida": "CLE", "guerrero": "GUE", "paladín": "GUE", "explorador": "GUE",
  "enano": "GUE", "monje": "GUE", "mago": "MAG", "ilusionista": "MAG", "elfo": "MAG", "ladrón": "LAD", "asesino": "LAD", "mediano": "LAD" };
const REGLAS_MAGIA = {
  CLE: [[], ["I"], ["I", "II"], ["Arma", "Armadura", "III"], ["Arma", "Armadura", "II", "IV"]],
  GUE: [[], ["I"], ["I", "II"], ["Arma", "Armadura", "III"], ["Arma", "Armadura", "IV"]],
  MAG: [[], ["I"], ["I", "II"], ["Arma*", "Anillo+1", "I", "III"], ["Arma*", "Anillo+1", "III", "IV"]],
  LAD: [[], ["I"], ["I", "II"], ["Arma", "Armadura", "III"], ["Arma", "Armadura", "IV"]],
};
function objetoMagico(nombre) {
  if (nombre === "Arma" || nombre === "Arma*") return `arma principal +1${nombre === "Arma*" ? " (solo la primera)" : ""}`;
  if (nombre === "Armadura") return "armadura (o escudo) +1; si no lleva, la mínima de su clase, +1";
  if (nombre === "Anillo+1") return "anillo de protección +1";
  if (!POR_ID[nombre]) return nombre;
  let r = tirar(nombre);
  let v = texto(r);
  const m = v.match(/tira 1d10 en (.+)$/);
  if (m) { r = tirar(m[1]); v = `${texto(r)} (${m[1]})`; }
  if (nombre === "Espadas") v = `espada ${resolver("[1=corta, 2=ancha, 3=larga]")}, ${v}`;
  return `${v} [${nombre}]`;
}
function magia(clase, nivel) {
  const g = GRUPO_MAGIA[clase] || "GUE";
  const tramo = nivel >= 10 ? 4 : nivel >= 7 ? 3 : nivel >= 4 ? 2 : 1;
  return REGLAS_MAGIA[g][tramo].map((c) => {
    if (!["I", "II", "III", "IV"].includes(c)) return objetoMagico(c);
    const r = tirar(`OM-${g}`);
    const col = ["I", "II", "III", "IV"].indexOf(c);
    return objetoMagico(r.res[0].valores[col]);
  });
}
function equipo(clase) {
  const id = EQUIPO[clase];
  if (!id) return "—";
  const r = tirar(id);
  const partes = r.res.map((x) => x.parte.cols.map((c, i) => `${c.toLowerCase()}: ${x.valores[i]}`).join(", "));
  let s = partes.join("; ");
  if (s.includes("no¹")) {
    s = s.replace("no¹", "no");
    if (d(2) === 2) s += `; segunda arma: ${texto(tirar("EQ-2A"))}`;
  }
  if (clase === "ladrón" || clase === "asesino") s += "; herramientas de ladrón";
  if (clase === "asesino" && d(2) === 2) s += "; escudo";
  return s;
}
function idioma(conjunto) {
  const fila = POR_ID["LNGA"].partes[0].filas.find((f) => f[1] === conjunto);
  if (!fila) return "—";
  const t = d(30);
  const sub = fila[2 + Math.floor((t - 1) / 10)];
  if (sub.startsWith("Humano")) return `un idioma humano extranjero, a elegir (1d30: ${t})`;
  const id = sub === "Moradores de las profundidades" ? "Profundidades" : sub;
  const u = t % 10;
  const f = POR_ID[id].partes[0].filas.find((x) => x[0] === String(u));
  return `${f[1]} (${sub}; 1d30: ${t})`;
}
function rasgosComunes(ctx, varon) {
  const l = [];
  l.push(["Aspecto", "NPCA", () => ["NPCA1", "NPCA2", "NPCA3"].map((i) => texto(tirar(i))).join(" · ")]);
  l.push(["Ojos y pelo", "NPCA", () => {
    const pelo = tirar("NPCA6");
    let s = `ojos ${texto(tirar("NPCA4"))} · pelo ${texto(tirar("NPCA5"))}, ${pelo.res[1].valores[0]}, ${pelo.res[0].valores[0]}`;
    if (varon && d(30) === 1) s += ` · ${resolver("[1=completamente calvo, 2=parcialmente calvo, 3=pelo ralo]")}`;
    return s;
  }]);
  if (varon) l.push(["Vello facial (opcional)", "NPCA7", () => { const r = tirar("NPCA7"); return `${r.res[0].valores[0]}, ${r.res[1].valores[0]}`; }]);
  l.push(["Motivación", "NPCB1", () => texto(tirar("NPCB1"))]);
  l.push(["Inspiración", "NPCB2", () => texto(tirar("NPCB2"))]);
  l.push(["Personalidad", "NPCB3", () => texto(tirar("NPCB3"))]);
  l.push(["Conducta peculiar", "NPCB4", () => texto(tirar("NPCB4"))]);
  l.push(["Mal hábito", "NPCB5", () => { const r = tirar("NPCB5"); return `${texto(r)} (${r.tirada % 2 ? "leve" : "extremo"})`; }]);
  l.push(["Carga", "NPCB6", () => { const r = tirar("NPCB6"); return `${texto(r)} (${r.tirada % 2 ? "ocasional" : "constante"})`; }]);
  l.push(["Padres", "NPCC1", () => texto(tirar("NPCC1"))]);
  l.push(["Familia", "NPCC2", () => texto(tirar("NPCC2"))]);
  l.push(["Vida personal", "NPCC3", () => texto(tirar("NPCC3"))]);
  l.push(["Excentricidad", "NPCC4", () => texto(tirar("NPCC4"))]);
  l.push(["Talento", "NPCC4T", () => texto(tirar("NPCC4T"))]);
  return l;
}

let ficha = null; // { titulo, lineas: [[etiqueta, idTabla, fn, valor]] }

function generarConClase() {
  const ed = $("#edicion").value;
  const base = Math.max(1, Number($("#nivel-base").value) || 1);
  let clase, raza, extra = "";
  if (ed === "BX") {
    clase = texto(tirar("CLS1b"));
    raza = ["enano", "elfo", "mediano"].includes(clase) ? clase : "humano";
  } else {
    let r = tirar("CLS1a");
    if (r.tirada >= 28) {
      if (ed === "Oe") { do { r = tirar("CLS1a"); } while (r.tirada >= 28); }
      else { r = tirar("CLS1ax"); extra = " (CLS1ax)"; }
    }
    [clase, raza] = r.res[0].valores;
  }
  const c2 = tirar("CLS2");
  let [alin, sexo, adj] = c2.res[0].valores;
  if (ed === "1e") {
    const sec = ["bueno", "neutral", "maligno"][d(3) - 1];
    alin = alin === "neutral" && sec === "neutral" ? "neutral auténtico" : `${alin} ${sec}`;
  }
  const desp = { "−2": 0, "−1": 1, "±0": 2, "+1": 3, "+2": 4 }[adj];
  const nivel = base + desp;
  const clasePrincipal = clase.replace(/ ⟨.*⟩/, "").split("/")[0].trim();
  const multi = clase.includes("/") ? ` · para cada clase adicional, ajuste ${["−2","−1","±0","+1","+2"][d(5) - 1]}` : "";
  const ctx = { clase: clasePrincipal };
  const lineas = [
    ["Clase y raza", "CLS1", () => `${clase}, ${raza}${extra}`],
    ["Alineamiento y sexo", "CLS2", () => `${alin}, ${sexo}`],
    ["Nivel", "CLS2", () => `${nivel} (${adj} sobre el tramo ${base}-${base + 4})${multi}`],
    ["Características", "ESC", () => caracteristicas(ESC_CLASE[ctx.clase] || ["C","C","C","C","C","C"])],
    ["Equipo", "EQ", () => equipo(ctx.clase)],
    ["Objetos mágicos", "OM", () => magia(ctx.clase, nivel).join(" · ") || "ninguno"],
    ["Idioma extra", "LNGA", () => idioma({ enano: "guerrero", elfo: "mago", mediano: "ladrón", monje: "guerrero" }[ctx.clase] || ctx.clase)],
    ...rasgosComunes(ctx, sexo === "varón"),
  ];
  const fijas = 3; // clase, alineamiento y nivel no se vuelven a tirar por separado
  ficha = { titulo: `PNJ: ${clase.replace(/ ⟨.*⟩/, "")}, ${raza.replace(/ ⟨.*⟩/, "")}, nivel ${nivel}`,
    lineas: lineas.map(([e, id, fn], i) => ({ e, id, fn, v: fn(), fija: i < fijas })) };
  pintarFicha();
}

function generarOficio() {
  const o1 = tirar("NPCO1");
  const [raza, sexo] = o1.res[0].valores[0].split(", ");
  const tipo = o1.res[1].valores[0];
  const sub = tipo.match(/NPCO2[abc]/)[0];
  const oficio = texto(tirar(sub));
  const etiqueta = sub === "NPCO2a" ? `mercader de ${oficio}` : oficio;
  const ctx = {};
  const lineas = [
    ["Raza y sexo", "NPCO1", () => `${raza}, ${sexo}`],
    ["Oficio", sub, () => etiqueta],
    ["Situación y calidad", "NPCO3", () => { const r = tirar("NPCO3"); return `${r.res[0].valores[0]} · ${r.res[1].valores[0]}`; }],
    ["Talante", "NPCO4", () => texto(tirar("NPCO4"))],
    ["Características", "ESC", () => caracteristicas(ESC_RAZA[`${raza}, ${sexo}`] || ["C","C","C","C","C","C"])],
    ["Idioma extra", "LNGA", () => idioma(sub === "NPCO2a" ? "tabernero / mercader" : "humanoide común")],
    ...rasgosComunes(ctx, sexo === "varón"),
  ];
  ficha = { titulo: `PNJ: ${etiqueta}, ${raza}, ${sexo}`,
    lineas: lineas.map(([e, id, fn], i) => ({ e, id, fn, v: fn(), fija: i < 2 })) };
  pintarFicha();
}

function pintarFicha() {
  if (!ficha) return;
  // O.R.C.O. lee la ficha generada para guardarla como PNJ del mundo (PNJ rápido de la Mesa)
  window.d30Ficha = { gen: d30Gen, titulo: ficha.titulo, lineas: ficha.lineas.map((l) => ({ e: l.e, v: l.v })) };
  try { if (window.parent !== window && window.parent.d30Cambio) window.parent.d30Cambio(window.d30Ficha); } catch (e) {}
  $("#ficha").innerHTML = `<h2>${esc(ficha.titulo)}</h2><dl>${ficha.lineas.map((l, i) => `
    <dt>${esc(l.e)}${l.fija ? "" : ` <button class="re" data-i="${i}" title="Volver a tirar esta línea">↻</button>`}</dt>
    <dd>${esc(l.v)}</dd>`).join("")}</dl>
    <div class="acciones"><button id="copiar">📋 Copiar como texto</button></div>`;
  document.querySelectorAll("#ficha .re").forEach((b) => (b.onclick = () => {
    const l = ficha.lineas[Number(b.dataset.i)];
    l.v = l.fn();
    pintarFicha();
  }));
  $("#copiar").onclick = copiarFicha;
  if (!ficha.visto) { ficha.visto = true; $("#ficha").scrollIntoView({ behavior: "smooth", block: "start" }); }
}
function copiarFicha() {
  const txt = `## ${ficha.titulo}\n` + ficha.lineas.map((l) => `- **${l.e}:** ${l.v}`).join("\n") + "\n";
  const hecho = () => { $("#copiar").textContent = "✅ Copiado"; setTimeout(() => ($("#copiar").textContent = "📋 Copiar como texto"), 1500); };
  if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(txt).then(hecho);
  else {
    const ta = document.createElement("textarea");
    ta.value = txt; document.body.appendChild(ta); ta.select(); document.execCommand("copy"); ta.remove(); hecho();
  }
}

// Qué generador hizo la ficha («gen-asent», «gen-clima»…): O.R.C.O. decide con ello dónde se guarda
let d30Gen = "";
document.addEventListener("click", (e) => { const b = e.target.closest("button[id^='gen-']"); if (b) d30Gen = b.id; }, true);

// ───────── Navegación ─────────
function mostrar(vista) {
  document.querySelectorAll(".vista").forEach((v) => (v.hidden = v.id !== `v-${vista}`));
  document.querySelectorAll("header nav a").forEach((a) => a.classList.toggle("activa", a.dataset.v === vista));
}
function ruta() {
  const h = decodeURIComponent(location.hash.slice(1));
  if (h.startsWith("t/")) { mostrar("tablas"); pintarTabla(h.slice(2)); }
  else if (h === "tablas") { mostrar("tablas"); if (!tablaActual) pintarTabla(TABLAS[0].id); }
  else mostrar("generar");
}
pintarIndice();
$("#gen-clase").onclick = generarConClase;
$("#gen-oficio").onclick = generarOficio;
try { const ed = localStorage.getItem("d30-edicion"); if (ed) $("#edicion").value = ed; } catch (e) {}
$("#edicion").onchange = (e) => { try { localStorage.setItem("d30-edicion", e.target.value); } catch (er) {} };
window.addEventListener("hashchange", ruta);
ruta();
