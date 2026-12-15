// Generadores de la fase 3: aventuras, ruinas, templos, caminos, cultos, lugares mágicos, peregrinos,
// castillos, heráldica, nobles, sabios, clima, desvío, caza y secuaces.

const val = (id, i = 0, j = 0) => tirar(id).res[i].valores[j];
const nuevaFicha = (titulo, lineas, fijas = 0) => {
  ficha = { titulo, lineas: lineas.map(([e, id, fn], i) => ({ e, id, fn, v: fn(), fija: i < fijas })) };
  pintarFicha();
};
// Evalúa expresiones de dados sencillas: "1d3x10' x 1d5x10'", "(1d30x10)+50'", "1d5+2 niveles"
function evaluarDados(txt) {
  return txt.replace(/\(?\d+d\d+(?:[x×]\d+)?\)?(?:\s*\+\s*\d+)?\)?(?:\s*[x×]\s*\d+)?/g, (expr) => {
    const limpio = expr.replace(/[()\s]/g, "");
    const m = limpio.match(/^(\d+)d(\d+)(?:[x×](\d+))?(?:\s*\+\s*(\d+))?(?:[x×](\d+))?$/);
    if (!m) return expr;
    let n = 0; for (let k = 0; k < Number(m[1]); k++) n += d(Number(m[2]));
    if (m[3]) n *= Number(m[3]);
    if (m[4]) n += Number(m[4]);
    if (m[5]) n *= Number(m[5]);
    return `${n}`;
  });
}
const piesAm = (s) => s.replace(/(\d+)'/g, (_, n) => `${n}' (${Math.round(Number(n) * 0.3)} m)`);

// ───────── Aventura ─────────
function generarAventura() {
  nuevaFicha("Semilla de aventura", [
    ["Detonante", "AG1", () => val("AG1")], ["Objetivo", "AG2", () => val("AG2")], ["Obstáculo", "AG3", () => val("AG3")],
    ["Lugar", "AG4", () => val("AG4")], ["Elemento del lugar", "AG5", () => val("AG5")], ["Fenómeno", "AG6", () => val("AG6")],
    ["Motivo del villano", "AG7", () => val("AG7")], ["Artefacto o reliquia", "AG8", () => val("AG8")], ["Tema", "AG9", () => val("AG9")],
    ["PNJ clave", "AG10", () => val("AG10")],
  ]);
}

// ───────── Ruina ─────────
function generarRuina() {
  let tipo;
  nuevaFicha("Ruina", [
    ["Tipo de ruina", "RG1", () => val("RG1")],
    ["Deterioro", "RG2", () => { const r = tirar("RG2"); return `${r.res[0].valores[0]} (${r.res[1].valores[0]})`; }],
    ["Habitantes", "RG3", () => { const r = tirar("RG3"); tipo = r.tirada % 10; return `${r.res[0].valores[0]}; ${r.res[1].valores[0]}`; }],
    ["Sugerencias por nivel", "RG-SUG", () => {
      const filas = POR_ID["RG-SUG"].partes[0].filas;
      const i = { 1: 0, 2: 2, 3: 4, 4: 5, 5: 6, 6: 7, 7: 8, 8: 9, 9: 10, 0: 11 }[tipo];
      return tipo === 2 ? filas.slice(1, 4).map((f) => `${f[1]}: ${f[2]}`).join(" · ") : filas[i][2];
    }],
  ]);
  ficha.titulo = `Ruina: ${ficha.lineas[0].v}`; pintarFicha();
}

// ───────── Templo ─────────
function generarTemplo() {
  const r = tirar("TG1");
  const [tipo, desc, tam] = r.res[0].valores;
  const lineas = [
    ["Tipo", "TG1", () => tipo], ["Descripción", "TG1", () => desc],
    ["Tamaño", "TG1", () => piesAm(evaluarDados(tam)) + (/\d+d\d+/.test(tam) ? ` (${tam})` : "")],
  ];
  if (r.tirada === 21) {
    lineas.push(["Templo clásico", "TG1a", () => val("TG1a")]);
    lineas.push(["Pronaos / ádyton", "TG1a", () => `${d(3) === 1 ? "con pronaos" : "sin pronaos"}; ${d(30) === 1 ? "con ádyton" : "sin ádyton"}`]);
  }
  lineas.push(["Estado (como ruina, opcional)", "RG2", () => { const x = tirar("RG2"); return `${x.res[0].valores[0]} (${x.res[1].valores[0]})`; }]);
  nuevaFicha(`Templo: ${tipo}`, lineas, 3);
}

// ───────── Encuentro de camino ─────────
const DENSIDADES = ["Densa", "Dispersa", "Frontera", "Poco poblada", "Desolada"];
function tesoroAtacantes(ventaja) {
  const cols = ventaja < 0 ? [0, 1, 2] : ventaja > 0 ? [2, 3, 4] : [1, 2, 3];
  const t = d(30);
  const col = cols[Math.floor((t - 1) / 10)];
  const fila = (t % 10) || 10;
  const filas = POR_ID["REAT"].partes[0].filas;
  const items = filas.slice(0, fila).map((f) => f[1 + col].replace(/^\+/, ""));
  return `${items.join(", ")} (columna ${"ABCDE"[col]}, hasta la fila ${fila % 10}; gemas y joyas a 100 po)`;
}
function generarCamino() {
  const dens = Number($("#densidad").value);
  const r = tirar("REPD");
  const tipo = r.res[dens].valores[0];
  const lineas = [["Encuentro", "REPD", () => `${tipo} (${DENSIDADES[dens].toLowerCase()}; 1d30: ${r.tirada})`]];
  const grupo = () => {
    const g = tirar("REAG");
    const tam = g.res[0].valores[0], niv = g.res[1].valores[0];
    const num = (s) => Number(s.replace("−", "-").replace("±", "")) || 0;
    return { txt: `tamaño ${tam} y nivel ${niv} respecto a los PJ`, ventaja: num(tam) + num(niv) };
  };
  if (tipo === "señal") lineas.push(["Señal", "REMS", () => { const x = tirar("REMS"); return `${x.res[0].valores[0]} (${x.res[1].valores[0]})`; }]);
  if (tipo === "restos") {
    lineas.push(["Restos de", "REHR1", () => { const x = tirar("REHR1"); return `${x.res[0].valores[1]} (${x.res[0].valores[0]})`; }]);
    lineas.push(["Estado", "REHR2", () => { const x = tirar("REHR2"); return `${x.res[0].valores[0]} (${x.res[1].valores[0]})`; }]);
  }
  if (tipo === "viajeros") lineas.push(["Viajeros", "RETN", () => val("RETN")]);
  if (tipo === "mercader") {
    lineas.push(["Mercader", "NPCO", () => {
      let o; do { o = tirar("NPCO1"); } while (!o.res[1].valores[0].startsWith("mercader"));
      const s = tirar("NPCO3");
      return `${o.res[0].valores[0]}; vende ${val("NPCO2a")}; ${s.res[0].valores[0]}, ${s.res[1].valores[0]}`;
    }]);
  }
  if (tipo === "hostil" || tipo === "ataque" || tipo === "emboscada") {
    const g = grupo();
    lineas.push(["Grupo", "REAG", () => g.txt + (tipo === "emboscada" ? "; ataque por sorpresa, la iniciativa es suya" : "")]);
    if (tipo === "hostil") lineas.push(["Reacción", "REHG", () => { const x = tirar("REHG"); return `${x.res[2].valores[0]} (${x.res[0].valores[0]}, moral ${x.res[1].valores[0]})`; }]);
    lineas.push(["Tesoro del grupo", "REAT", () => tesoroAtacantes(g.ventaja >= 2 ? 1 : g.ventaja <= -2 ? -1 : 0)]);
  }
  nuevaFicha(`Encuentro de camino: ${tipo}`, lineas, 1);
}

// ───────── Culto ─────────
function generarCulto() {
  const dios = val("CSS3");
  const nombre = () => {
    let a = val("CSS1"); if (a === "la Hermandad" && d(30) === 1) a = "la Hermandad de Mujeres";
    let b = val("CSS2"); if (b.startsWith("(según")) b = dios;
    const de = b.startsWith("el ") ? "del " + b.slice(3) : "de " + b;
    return (a + " " + de).replace(/^./, (c) => c.toUpperCase());
  };
  nuevaFicha("Culto", [
    ["Nombre", "CSS1", nombre], ["Adoran a", "CSS3", () => dios], ["Objetivo inmediato", "CSS4", () => val("CSS4")],
    ["Objetivo a largo plazo", "CSS4", () => d(30) <= 29 ? "la aniquilación total del mundo" : "otro, a criterio del DM"],
    ["Práctica extraña", "CSS5", () => val("CSS5")], ["Líder (PNJ con clase)", "CLS1", () => tirar("CLS1a").res[0].valores.join(", ")],
  ], 2);
  ficha.titulo = ficha.lineas[0].v; pintarFicha();
}

// ───────── Lugar mágico ─────────
function concordar(adj, g, pl) {
  if (g === "f") adj = adj.replace(/o$/, "a").replace(/or$/, "ora");
  if (pl) adj = /[aeiou]$/.test(adj) ? adj + "s" : adj + "es";
  return adj;
}
function generarLugarMagico() {
  const lugar = val("MPG1");
  const r = tirar("MPG2");
  const [nombre, don] = r.res[0].valores;
  const art = lugar.split(" ")[0];
  const g = art === "la" || art === "las" ? "f" : "m";
  const pl = art.endsWith("s");
  const sufijo = nombre.replace("… ", "");
  const completo = sufijo.startsWith("de") ? `${lugar} ${sufijo}` : `${lugar} ${concordar(sufijo, g, pl)}`;
  nuevaFicha(`Lugar mágico: ${completo}`, [["Nombre", "MPG", () => completo], ["Don", "MPG2", () => don]], 2);
}

// ───────── Peregrinos ─────────
function generarPeregrinos() {
  const p2 = tirar("PLG2");
  const num = Number(p2.res[0].valores[0].split(" ")[0]);
  const p1 = tirar("PLG1");
  const [al, mm, notas] = p1.res[0].valores;
  nuevaFicha(`Peregrinos: ${num}, ${al}`, [
    ["Grupo", "PLG2", () => `${num} peregrinos, ${p2.res[1].valores[0] === "sí" ? "montados" : "a pie"}`],
    ["Alineamiento", "PLG1", () => `${al}${notas !== "—" ? "; " + notas : ""}`],
    ["Monjes / magos", "PLG1", () => { const [m, g] = mm.split(" / "); return `${m === "S" ? "hay monjes" : "sin monjes"}; ${g === "S" ? "hay magos" : "sin magos"} (niveles con CLS2)`; }],
    ["Clérigos", "PLG3", () => { const x = tirar("PLG3").res[0].valores; return `un clérigo de nivel 8 con ayudantes de nivel 3 y 5; además ${x[0]} de nivel 2, ${x[1]} de nivel 4 y ${x[2]} de nivel 6`; }],
    ["Guerreros / ladrones", "PLG4", () => {
      const col = d(3) - 1; const t = d(30); const max = (num / 10) * 3;
      if (t > max) return `ninguno (1d30: ${t}, máximo ${max} para ${num} peregrinos)`;
      return `${tirar("PLG4", t).res[0].valores[col]} (columna ${"ABC"[col]}, 1d30: ${t})`;
    }],
  ], 3);
}

// ───────── Castillo y heráldica ─────────
function blason() {
  const campoT = d(6) <= 5 ? ((d(30) % 10) || 10) : d(30);
  const esmalte = (n) => POR_ID["HRLD2"].partes[0].filas[n - 1][2];
  const div = val("HRLD1");
  let otro; do { otro = (d(30) % 10) || 10; } while (otro === campoT);
  const partes = [`campo de ${esmalte(campoT)}`, div === "pleno (de un solo esmalte)" ? "pleno" : `${div} de ${esmalte(otro)}`];
  let mueble; do { mueble = (d(30) % 10) || 10; } while (mueble === campoT);
  partes.push(`${val("HRLD3")} de ${esmalte(mueble)}`);
  return partes.join("; ");
}
function generarCastillo() {
  const c1 = tirar("CK1");
  const [clase, nivel] = c1.res[0].valores;
  const col = clase.startsWith("guerrero") ? 0 : clase === "mago" ? 1 : clase === "clérigo" ? 2 : clase.startsWith("enano") ? 3 : clase.startsWith("elfo") ? 4 : 5;
  const clave = POR_ID["CK3-CLAVE"].partes[0].filas[col <= 2 ? (col === 1 ? 1 : 0) : { 3: 3, 4: 2, 5: 4 }[col]];
  nuevaFicha(`Castillo de un ${clase} de nivel ${nivel}`, [
    ["Señor", "CK1", () => `${clase}, nivel ${nivel}`],
    ["Patrulla", "CK2", () => tirar("CK2").res[col].valores[0]],
    ["Tipo y tamaño", "CK3", () => {
      const x = tirar("CK3");
      const rom = x.res[0].valores[0], letra = x.res[1].valores[0];
      const iR = ["I", "II", "III", "IV", "V", "VI"].indexOf(rom), iL = "ABCDE".indexOf(letra);
      const tipo = clave[2].split(" · ")[iR].slice(rom.length + 1).replace(/ \((?:tamaño|nº|niveles)[^)]*\)/, "");
      const tramos = clave[3].split("; ");
      let seg = tramos[0], unidad;
      if (col === 0 || col === 2) {
        unidad = ["niveles", "niveles", "anillos", "torres", "torres", "castillos"][iR];
        if (iR === 2 || iR === 5) seg = tramos[1].replace(/^[^:]+: /, "");
      } else if (col === 5) unidad = ["madrigueras", "madrigueras", "madrigueras y árboles", "madrigueras y árboles", "torres", "torres"][iR];
      else unidad = col === 4 ? "árboles" : "niveles";
      const expr = seg.split(" · ")[iL].match(/\d+d\d+(?:\+\d+)?/)[0];
      let n = Number(evaluarDados(expr));
      if (col === 5 && iR <= 1) n *= 2;
      return `${clave[1]}: ${resolver(evaluarDados(tipo))}; ${n} ${unidad} (tipo ${rom}, tamaño ${letra}: ${expr}${col === 5 && iR <= 1 ? " ×2" : ""})`;
    }],
    ["Construcción", "CK4", () => { const x = tirar("CK4"); return x.res[0].valores[1] === "—" ? x.res[0].valores[0] : `${x.res[0].valores[0]}; zona nueva ${x.res[0].valores[1]}`; }],
    ["Blasón", "HRLD", blason],
  ], 1);
}
function generarHeraldica() {
  nuevaFicha("Blasón", [
    ["Blasón", "HRLD", blason],
    ["Mueble alternativo", "HRLD3x", () => { const g = elegir(["HRLD3a", "HRLD3b", "HRLD3c", "HRLD3d", "HRLD3e", "HRLD3f", "HRLD3g"]); return `${val(g)} (${POR_ID[g].titulo.split(": ")[1]})`; }],
  ]);
}

// ───────── Noble y sabio ─────────
function generarNoble() {
  nuevaFicha("Noble", [
    ["Título", "NPCN1", () => val("NPCN1")],
    ["Parentesco con el rey", "NPCN2", () => { const x = tirar("NPCN2"); return x.tirada > 20 ? "amigo de la familia" : `${x.res[0].valores[0]} (${x.res[1].valores[0]})`; }],
    ["Personalidad", "NPCB3", () => `${val("NPCB3")}; motivación: ${val("NPCB1")}`],
    ["Oficial de su casa", "NPCH", () => { const x = tirar("NPCH").res[0].valores; return `${x[1]} (${x[2]})`; }],
    ["Preceptor de sus hijos", "NPCT", () => val("NPCT")],
    ["Otro empleado del castillo", "NPCJ", () => val("NPCJ")],
  ]);
  ficha.titulo = `Noble: ${ficha.lineas[0].v}`; pintarFicha();
}
const CAMPOS_SG = { "humanidad": 0, "semihumanos": 1, "humanoides y gigantes": 2, "fauna": 3, "flora": 4, "universo físico": 5, "lo sobrenatural y lo insólito": 6 };
const NOMBRES_CAMPO = { HU: "humanidad", SH: "semihumanos", HG: "humanoides y gigantes", FA: "fauna", FL: "flora", UF: "universo físico", SO: "lo sobrenatural y lo insólito" };
function generarSabio() {
  const [campo, nSec, nEsp] = tirar("SG1").res[0].valores;
  const iCampo = CAMPOS_SG[campo];
  const listas = POR_ID["SG3-LISTAS"].partes[0].filas;
  const lista = listas.find((f) => f[1].split(" / ").includes(campo) || f[1] === campo) || listas[0];
  nuevaFicha(`Sabio: ${campo}`, [
    ["Campo principal", "SG1", () => campo],
    ["Campos secundarios", "SG2", () => {
      const s = tirar("SG2").res[iCampo].valores[0].split("/");
      return s.slice(0, Number(nSec)).map((c) => NOMBRES_CAMPO[c]).join(" y ");
    }],
    ["Especialidades", "SG3", () => {
      let c; do { c = d(30); } while (c > 28);
      const set = SG3[d(30) - 1][Math.floor((c - 1) / 4)].split("/").slice(0, Number(nEsp));
      return set.map((x) => lista[1 + (x === "0" ? 10 : Number(x))]).join(", ");
    }],
    ["Características (sabio mago/clérigo)", "ESC-TIPO", () => caracteristicas(POR_ID["ESC-TIPO"].partes[0].filas.find((f) => f[1] === "sabio (mago/clérigo)").slice(2))],
  ], 1);
}

// ───────── Clima del día ─────────
function generarClima() {
  const c = $("#clima").value, t = $("#terreno").value, mes = Number($("#mes").value);
  const fila = (WTHR[c] || {})[t];
  if (!fila) { nuevaFicha("Clima", [["Aviso", "WTHR", () => `el libro no tiene datos de ${TERRENOS[t]} en clima ${CLIMAS[c]}`]], 1); return; }
  const [fF, clase] = fila[mes - 1].split("/");
  const verano = mes >= 4 && mes <= 9;
  const rangos = { tropical: verano ? [-10, 25] : [-20, 20], subtropical: verano ? [-15, 25] : [-20, 15], temperate: verano ? [-15, 25] : [-25, 15], subarctic: verano ? [-20, 20] : [-25, 15], arctic: verano ? [-20, 20] : [-30, 10] }[c];
  const vari = [-10, -5, 0, 5, 10][d(5) - 1];
  const media = Number(fF) + vari;
  const tipo = media >= 35 ? "lluvia" : media <= 25 ? "nieve" : "mixta";
  const tormenta = () => {
    if (clase === "–") return "sin precipitación apreciable (clase —)";
    const r = tirar("PREC");
    const p = r.res[["I", "II", "III", "IV", "V"].indexOf(clase)].valores[0];
    if (p === "sin precipitación") return `sin precipitación (clase ${clase}, 1d30: ${r.tirada})`;
    const letra = p[0];
    const celda = (tabla, forzada) => {
      const x = tirar(tabla, forzada).res[0].valores;
      const lluvia = tipo === "nieve" ? `nieve ${x[0].replace(/(\d+) mm/, (_, n) => Math.round(n * 2) + " mm")}` : `${tipo} ${x[0]}`;
      return `${lluvia}, viento ${x[1]}${x[2] !== "—" && tipo !== "nieve" ? ", granizo " + x[2] : ""}${x[3] !== "—" ? ", tornado " + x[3] : ""}`;
    };
    if (letra === "A") return `${p}: ${20 + d(10)} min; ${celda("SCN")}`;
    if (letra === "F") {
      const dur = 60 + d(30) * 10;
      return `${p}: ${Math.floor(dur / 60)} h ${dur % 60} min; primeros 10 min: ${celda("SCS", d(10))}; después, una tirada de SCS cada 10 min (1d10+10, luego 1d10+20; al final, 1d10)`;
    }
    const n = d(6) + 2;
    const tabla = letra === "B" || letra === "D" ? "SCN" : "SCS";
    const celdas = Array.from({ length: n }, (_, i) => `célula ${i + 1}: ${20 + d(10)} min, ${celda(tabla)}${letra === "B" || letra === "C" ? `, pausa ${Math.ceil(d(30) / 2)} min` : ""}`);
    return `${p}: ${n} células. ${celdas.join(" · ")}`;
  };
  nuevaFicha(`Clima: ${CLIMAS[c]}, ${TERRENOS[t]}, mes ${mes}`, [
    ["Temperatura media", "WTHR", () => `${aC(media)} °C (${media} °F)${vari ? `, con variación diaria de ${vari > 0 ? "+" : ""}${Math.round(vari * 5 / 9)} °C` : ""}`],
    ["Mínima y máxima", "WTHR-VAR", () => `${aC(media + rangos[0])} °C a ${aC(media + rangos[1])} °C`],
    ["Precipitación", "PREC", tormenta],
  ], 2);
}

// ───────── Desvío del rumbo ─────────
function generarDesvio() {
  const pen = Math.max(0, Number($("#penal").value) || 0);
  const bon = Math.max(0, Number($("#bonif").value) || 0);
  if (pen === 0) { nuevaFicha("Desvío del rumbo", [["Resultado", "OCD", () => "sin penalizaciones no hay desvío"]], 1); return; }
  const id = pen <= 3 ? "OCDa" : pen <= 7 ? "OCDb" : "OCDc";
  nuevaFicha("Desvío del rumbo", [["Desvío", id, () => {
    const t = d(30); const aj = t - bon;
    if (aj <= 0) return `mantienen el rumbo (1d30 ${t} − ${bon} = ${aj}; tabla ${id})`;
    return `${tirar(id, aj).res[0].valores[0]} (1d30 ${t} − ${bon} = ${aj}; tabla ${id})`;
  }]]);
}

// ───────── Caza y forrajeo ─────────
function generarCaza() {
  const c = $("#clima").value, t = $("#terreno").value;
  const mes = Number($("#mes").value);
  const iEst = mes <= 3 ? 3 : mes <= 6 ? 0 : mes <= 9 ? 1 : 2; // libro: 1-3 invierno, 4-6 primavera, 7-9 verano, 10-12 otoño
  const fila = (CAZA.FHC[c] || {})[t];
  if (!fila) { nuevaFicha("Caza y forrajeo", [["Aviso", "FHC", () => `el libro no tiene datos de ${TERRENOS[t]} en clima ${CLIMAS[c]}`]], 1); return; }
  const n = Math.max(1, Number($("#cazadores").value) || 1);
  const pericia = $("#pericia").checked;
  const [forr, caza] = [fila[iEst * 2], Number(fila[iEst * 2 + 1])];
  const [pEnc, pSeg] = forr.split("/").map(Number);
  nuevaFicha(`Caza y forrajeo: ${CLIMAS[c]}, ${TERRENOS[t]}, ${["primavera", "verano", "otoño", "invierno"][iEst]}`, [
    ["Forrajeo (1 personaje)", "FHC", () => {
      const intentos = pericia ? 4 : 2;
      for (let k = 1; k <= intentos; k++) {
        const a = d(30);
        if (a <= pEnc) { const b = d(30); return `encuentra raciones para 1 día en el intento ${k} (${a} ≤ ${pEnc}); ${b <= pSeg ? "son seguras" : "¡no son seguras ni nutritivas!"} (${b} frente a ${pSeg})`; }
      }
      return `no encuentra nada en ${intentos} intentos (necesitaba ${pEnc} o menos)`;
    }],
    ["Caza (4 turnos)", "HNT", () => {
      const obj = caza - 3 * (n - 1) + (pericia ? 3 : 0);
      const tiradas = Array.from({ length: n }, () => d(30));
      if (!tiradas.some((x) => x <= obj)) return `no encuentran presas (${tiradas.join(", ")} frente a ${obj} o menos)`;
      const h1 = tirar("HNT1").res[0].valores;
      const [lo, hi] = h1[1].split("-").map(Number);
      const presas = lo + d(hi - lo + 1) - 1;
      const col = Math.min(n, 4) - 1;
      const a = Number(tirar("HNT2").res[0].valores[col]), b = Number(tirar("HNT2").res[0].valores[col]);
      return `presa ${h1[0]}: ${presas} a ${h1[2]}; gastan ${Math.max(a, b)} proyectiles y abaten ${Math.min(Math.min(a, b), presas)}`;
    }],
  ]);
}

// ───────── Reclutar secuaces ─────────
function generarReclutamiento() {
  const mod = Math.max(-12, Math.min(12, Number($("#mod-recl").value) || 0));
  const t = d(30);
  const v = HHRR[t - 1][mod + 12];
  const n = v === "—" ? 0 : Number(v);
  const respuestas = () => {
    if (!n) return "nadie";
    return Array.from({ length: n }, (_, i) => {
      let r, txt = "";
      do { r = d(30); } while (r >= 9 && r <= 22);
      if (r <= 8) txt = r === 1 ? "rechaza (y −3 a las siguientes reacciones en la zona)" : "rechaza";
      else if (r === 30) txt = "acepta con entusiasmo (+3 a la moral)";
      else { const l = tirar("LMM").res[0].valores[0]; txt = `acepta; lealtad: ${l}`; }
      return `candidato ${i + 1}: ${txt}`;
    }).join(" · ");
  };
  nuevaFicha(`Reclutamiento (condiciones ${mod >= 0 ? "+" : ""}${mod})`, [
    ["Candidatos", "HHRR", () => `${n || "ninguno"} (1d30: ${t}, columna ${mod >= 0 ? "+" : ""}${mod})`],
    ["Respuestas (sin Carisma)", "RRXa", respuestas],
  ], 1);
}

(function iniciarMundo() {
  $("#clima").innerHTML = Object.entries(CLIMAS).map(([k, v]) => `<option value="${k}"${k === "temperate" ? " selected" : ""}>${v}</option>`).join("");
  $("#terreno").innerHTML = Object.entries(TERRENOS).map(([k, v]) => `<option value="${k}"${k === "forest" ? " selected" : ""}>${v}</option>`).join("");
  $("#mes").innerHTML = MESES.map((m, i) => `<option value="${i + 1}"${i === 10 ? " selected" : ""}>${m}</option>`).join("");
  $("#densidad").innerHTML = DENSIDADES.map((x, i) => `<option value="${i}"${i === 2 ? " selected" : ""}>${x.toLowerCase()}</option>`).join("");
  const b = { "gen-aventura": generarAventura, "gen-ruina": generarRuina, "gen-templo": generarTemplo, "gen-camino": generarCamino,
    "gen-culto": generarCulto, "gen-lugar": generarLugarMagico, "gen-peregrinos": generarPeregrinos, "gen-castillo": generarCastillo,
    "gen-heraldica": generarHeraldica, "gen-noble": generarNoble, "gen-sabio": generarSabio, "gen-clima": generarClima,
    "gen-desvio": generarDesvio, "gen-caza": generarCaza, "gen-recl": generarReclutamiento };
  for (const [id, fn] of Object.entries(b)) $("#" + id).onclick = fn;
})();
