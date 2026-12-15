// Generadores del DM Companion: encuentro de mazmorra, sala, trampa, veneno, tesoro protegido y moho/seta.

const FICHA_M = Object.fromEntries(MONSTRUOS.map((m) => [m.k, m]));

function numeroAparecido(ap) {
  if (/^\d+$/.test(ap)) return { n: Number(ap), txt: ap };
  const fila = TABLA_AP[ap];
  if (!fila) { const [a, b] = ap.split("-").map(Number); const n = a + d(b - a + 1) - 1; return { n, txt: `${ap} → ${n}` }; }
  let t = d(30); let v = fila.v[t - 1];
  let txt = `${ap} (1d30: ${t}`;
  if (v === "R2") { t = d(30); v = fila.r2[t - 1]; txt += `, R2: ${t}`; }
  return { n: Number(v), txt: `${txt}) → ${v}` };
}
function fichaTexto(m) {
  return `DG ${m.dg} · CA ${m.ca} · ${m.atq} · Mov. ${m.mv} · Salv. ${m.ts} · Tesoro ${m.tt}${m.notas && m.notas !== "—" ? ` · ${m.notas}` : ""}`;
}
function generarEncuentroMazmorra() {
  const nivel = Number($("#nivel-mazmorra").value);
  const cols = ENCUENTROS[nivel];
  const t1 = d(30);
  const iCol = cols.length === 2 ? (t1 <= 20 ? 0 : 1) : Math.floor((t1 - 1) / 10);
  const t2 = d(30);
  const [nombre, ap, clave, nivH] = cols[iCol][t2 - 1];
  const nCol = cols.length === 2 ? ["comunes", "poco comunes"][iCol] : `subgrupo ${"ABC"[iCol]}`;
  const num = numeroAparecido(ap);
  const lineas = [
    ["Encuentro", "ENC", () => `${nombre} (nivel ${nivel}, ${nCol}; 1d30: ${t1} y ${t2})`],
    ["Número", "AP", () => num.txt],
  ];
  if (clave && clave.startsWith("H:")) {
    const k = clave.slice(2);
    const h = HUMANOS[k];
    const L = nivH || 1;
    const sust = (s) => s.replace(/\bL\b\+1/g, `${L + 1}`).replace(/\/L/g, ` × ${L}`).replace(/:L\b/g, `:${L}`);
    lineas.push(["Ficha", "HUM", () => `${h.n}: DG ${sust(h.dg)} · CA ${h.ca} · ${h.atq} · Mov. ${h.mv} · Salv. ${sust(h.ts)} · Tesoro ${h.tt} (×${L})${h.notas !== "—" ? " · " + h.notas : ""}`]);
    if (h.lider && num.n >= h.lider && HUMANOS[k + ", leader"]) {
      const l = HUMANOS[k + ", leader"];
      lineas.push(["Líder", "HUM", () => `uno de ellos es ${l.n}: DG ${sust(l.dg)} · CA ${l.ca} · % objeto mágico ${l.magia}${l.notas !== "—" ? " · " + l.notas : ""}`]);
    }
    lineas.push(["Objetos mágicos", "OBJH", () => {
      const pct = h.magia.includes("por nivel") ? parseInt(h.magia) * L : parseInt(h.magia) || 0;
      const lista = OBJ_HUMANOS[h.objetos];
      const con = Array.from({ length: num.n }, () => d(100) <= pct).map((x, i) => x ? `n.º ${i + 1}: ${lista[Math.ceil(d(30) / 5) - 1]}` : null).filter(Boolean);
      return con.length ? `${con.join(" · ")} (${pct} % cada uno)` : `ninguno (${pct} % cada uno)`;
    }]);
  } else if (clave && FICHA_M[clave]) {
    lineas.push(["Ficha", "MONS", () => `${FICHA_M[clave].n}: ${fichaTexto(FICHA_M[clave])}`]);
  } else {
    lineas.push(["Ficha", "MONS", () => "el libro no trae ficha para este monstruo"]);
  }
  nuevaFicha(`Encuentro: ${num.n} ${nombre}`, lineas, lineas.length);
}

function generarSala() {
  nuevaFicha("Sala de mazmorra", [
    ["Construcción", "DFG1", () => {
      const r = tirar("DFG1");
      const [pas, luz] = r.res[0].valores;
      const extras = (pas.match(/†/g) || []).length;
      const rasgos = Array.from({ length: extras }, () => val("DFG2"));
      return `${pas.replace(/†+/, "")}; iluminación: ${luz}${rasgos.length ? "; rasgos: " + rasgos.join(", ") : ""}`;
    }],
    ["Puerta", "DFDT", () => { const p = val("DFDT"); return d(3) === 1 && !/cortina|vano|secreta|falsa|barrera|mágica/.test(p) ? `${p}; obstáculo: ${val("DFDO")}` : p; }],
    ["Rareza", "MDES", () => { const r = tirar("MDES"); return `${texto(r)} (${r.tirada % 2 ? "débil" : "fuerte"})`; }],
    ["Restos", "MDDA", () => `${val("MDDA")}; ${val("MDDB")}`],
    ["Fenómeno geológico (opcional)", "MDEG", () => val("MDEG")],
    ["Decoración especial (opcional)", "MDER", () => { const e = elegir(["MDET", "MDER", "MDEF"]); const r = tirar(e); return `${POR_ID[e].titulo.split(": ")[1]}: ${r.res.map((x) => x.valores[0]).join(", ")}`; }],
  ]);
}
function generarTrampa() {
  const r1 = tirar("RTG1");
  const tipo = r1.res[0].valores[0];
  const mod = r1.res[1].valores[0];
  const sub = (tipo.match(/RTG2[a-e]/) || [])[0];
  const lineas = [["Tipo", "RTG1", () => `${tipo.replace(/ \(RTG2.\)/, "")}; detectar / desactivar ${mod}`]];
  if (sub) lineas.push(["Trampa", sub, () => { const r = tirar(sub); return `${r.res[0].valores[0]}; ${r.res[1].valores[0]}`; }]);
  else lineas.push(["Trampa", "ENC", () => "invocación: tira en los encuentros del nivel de la mazmorra (resultados de clase, caóticos)"]);
  if (lineas[1] && sub === "RTG2b") { const f = lineas[1][2]; lineas[1][2] = () => { const v = f(); return v.includes("generador de venenos") ? `${v.replace(" (tira en el generador de venenos)", "")}; veneno: ${venenoTexto()}` : v; }; }
  nuevaFicha(`Trampa: ${tipo.replace(/ \(RTG2.\)/, "")}`, lineas, 1);
}
function venenoTexto() {
  const r = tirar("PG1");
  const efecto = r.res[0].valores[0], dur = r.res[1].valores[0];
  const p2 = tirar("PG2").res[0].valores[0];
  const unidad = dur.includes("turnos") ? "turnos" : dur.includes("días") ? "días" : "";
  let s = `${efecto.replace(/[*†]/g, "")}; ${dur}`;
  if (unidad) s += `: ${evaluarDados(p2.replace("turnos / días", unidad))}`;
  if (efecto.startsWith("muerte")) s += ` (${r.tirada <= 10 ? "retraso corto" : r.tirada <= 20 ? "retraso largo" : "inmediata"})`;
  return s;
}
function generarVeneno() { nuevaFicha("Veneno", [["Veneno", "PG", venenoTexto]]); }
function generarTesoroProtegido() {
  nuevaFicha("Tesoro protegido", [["Contenedor", "TCP1", () => val("TCP1")], ["Protección", "TCP2", () => val("TCP2")]]);
}
function generarMoho() {
  const seta = d(2) === 2;
  nuevaFicha(seta ? "Seta" : "Moho o limo", [
    ["Aspecto", seta ? "MSM1b" : "MSM1a", () => { const r = tirar(seta ? "MSM1b" : "MSM1a"); return seta ? `${r.res[0].valores[0]} (${r.res[0].valores[1]}), ${r.res[1].valores[0]}` : `${r.res[0].valores[0]}; ${r.res[1].valores[0]}`; }],
    ["Color", "MSM2", () => val("MSM2")],
    ["Efecto al tocarlo o comerlo", "MSM3", () => val("MSM3")],
  ]);
}

(function iniciarDM() {
  $("#nivel-mazmorra").innerHTML = Object.keys(ENCUENTROS).map((n) => `<option value="${n}">${n}</option>`).join("");
  const b = { "gen-encm": generarEncuentroMazmorra, "gen-sala": generarSala, "gen-trampa": generarTrampa, "gen-veneno": generarVeneno, "gen-tesorop": generarTesoroProtegido, "gen-moho": generarMoho };
  for (const [id, fn] of Object.entries(b)) $("#" + id).onclick = fn;
})();

// ───────── Tesoros y objetos mágicos ─────────
function objetoMagicoDM(clase) {
  const elegirClase = (sin) => elegir(["armas", "pergamino", "pocion", "invocacion", "variado"].filter((c) => c !== sin));
  const c = { a: elegirClase(), "†": "armas", p: "pocion", s: "pergamino", x: elegirClase("armas"), z: "variado", m: "mapa" }[clase] || clase;
  if (c === "mapa") return "un mapa (del tesoro o del lugar, a criterio del DM)";
  if (c === "armas") {
    const w2 = tirar("WAP2");
    const contra = d(3) === 1 ? val("WAP2a") : w2.res[0].valores[0];
    return `${val("WAP1")} ${w2.res[1].valores[0]} contra ${contra}; ${val("WAP3")}; ${val("WAP4")}`;
  }
  if (c === "pergamino") {
    const s1 = tirar("SCR1");
    const estuche = s1.res[0].valores[0], tipo = s1.res[1].valores[0];
    let conj;
    if (tipo.includes("SCR2a")) { const r = tirar("SCR2a"); conj = r.res[0].valores[d(2) - 1]; }
    else conj = val(tipo.includes("SCR2b") ? "SCR2b" : "SCR2c");
    let s = `pergamino ${tipo.replace(/ \(SCR2.\)/, "")}: ${conj}; estuche ${estuche.replace("*", "")}`;
    if (estuche.includes("protegido")) { const p = tirar("SCR1a"); s += ` (si se lee mal: ${p.res[0].valores[0]}, ${p.res[1].valores[0]})`; }
    return s;
  }
  if (c === "pocion") {
    const p1 = tirar("PTN1");
    let ef = val("PTN6a"); if (ef.startsWith("control")) ef = `control de ${val("WAP2a")}`;
    return `poción de ${ef}: ${p1.res[0].valores[0]}, ${p1.res[1].valores[0]} uso(s); ${val("PTN4")}, ${val("PTN5")}; sabe ${val("PTN2")} y huele ${val("PTN3")}`;
  }
  if (c === "invocacion") {
    const s1 = tirar("SCC1");
    return `${s1.res[0].valores[0]}: ${val(s1.res[0].valores[1])}`;
  }
  const t = elegir(["MMIA", "MMIB"]);
  const r = tirar(t).res[0].valores;
  return `${r[0]} (${r[1]}): ${r[3]}`;
}
function generarTesoroDM() {
  const tipo = $("#tipo-tesoro").value;
  const lineas = [];
  if ("JKLMN".includes(tipo)) {
    const fila = TESORO.individual[tipo];
    const metal = { copper: "cobre", silver: "plata", electrum: "electro", gold: "oro", platinum: "platino" }[fila.metal];
    lineas.push(["Monedas", "TES-IND", () => {
      let t = d(30), v = fila.v[t - 1], txt = `1d30: ${t}`;
      if (v === "R2") { t = d(30); v = TESORO.individual[`R2(${tipo})`].v[t - 1]; txt += `, R2: ${t}`; }
      return `${v} piezas de ${metal} (${txt})`;
    }]);
  } else {
    for (const [k, ab, mult] of MONEDAS) if (TESORO[k][tipo]) lineas.push([`Piezas de ${k}`, `TES-${k}`, () => {
      const t = d(30); const v = TESORO[k][tipo][t - 1];
      return !v || isNaN(parseFloat(v)) ? `ninguna (1d30: ${t})` : `${Math.round(parseFloat(v) * mult).toLocaleString("es-ES")} ${ab} (1d30: ${t})`;
    }]);
    for (const [k, id] of [["gemas", "TES-GEMAS"], ["joyas", "TES-JOYAS"]]) if (TESORO[k][tipo]) lineas.push([k[0].toUpperCase() + k.slice(1), id, () => {
      const t = d(30); const v = TESORO[k][tipo][t - 1];
      return !v || v === "–" ? `ninguna (1d30: ${t})` : `${v} (1d30: ${t})`;
    }]);
    if (TESORO.magia.filas[tipo]) lineas.push(["Objetos mágicos", "TES-MAGIA", () => {
      const t = d(30); const cel = TESORO.magia.filas[tipo][Math.min(t, 27) - 1];
      if (cel === "–") return `ninguno (1d30: ${t})`;
      const items = [];
      for (const parte of cel.split(",")) {
        const [cl, n] = parte.split("^");
        const veces = Number(n) || 1;
        for (let i = 0; i < veces; i++) {
          if (cl === "e") for (const c of ["pergamino", "pocion", "invocacion", "variado"]) items.push(objetoMagicoDM(c));
          else items.push(objetoMagicoDM(cl));
        }
      }
      return `${cel.replace(/\^/g, "×")} (1d30: ${t}) → ${items.join(" · ")}`;
    }]);
  }
  nuevaFicha(`Tesoro de tipo ${tipo}`, lineas);
}
function generarObjetoMagico() {
  const c = $("#clase-objeto").value;
  nuevaFicha("Objeto mágico", [["Objeto", "WAP1", () => objetoMagicoDM(c)]]);
}
(function iniciarTesoros() {
  $("#tipo-tesoro").innerHTML = TIPOS_TESORO.concat(["J", "K", "L", "M", "N"]).filter((v, i, a) => a.indexOf(v) === i).sort().map((t) => `<option value="${t}">${t}</option>`).join("");
  $("#gen-tesoro").onclick = generarTesoroDM;
  $("#gen-objeto").onclick = generarObjetoMagico;
})();
