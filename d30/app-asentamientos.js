// Generadores de la fase 2: asentamientos, tabernas, tiendas y guardias.

const PARTICULAS = new Set(["de", "del", "la", "el", "los", "las", "y"]);
const titulo = (s) => s.split(" ").map((w, i) => (i > 0 && PARTICULAS.has(w.toLowerCase())) ? w.toLowerCase() : w.charAt(0).toUpperCase() + w.slice(1)).join(" ");
const elegir = (lista) => lista[d(lista.length) - 1];

// ───────── Nombre de taberna ─────────
function sustantivo(grupo) {
  const [w, g, pl] = elegir(TAB_SUS[grupo]).split("|");
  return { w, g, pl, art: g === "f" ? "la" : "el", artPl: g === "m" ? "los" : "las", de: g === "f" ? "de la" : "del" };
}
function nombreTaberna() {
  const t = d(30);
  const combo = TNG1[t - 1];
  let nombre;
  if (t <= 18) {
    const [ga, gs] = combo.split("/");
    const a = elegir(TAB_ADJ["TNG" + ga]);
    const s = sustantivo("TNG" + gs);
    if (a.startsWith("#")) nombre = `${s.artPl} ${a.slice(1)} ${s.pl}`;
    else if (a.startsWith("+")) nombre = `${s.art} ${s.w} ${a.slice(1)}`;
    else { const [m, f] = a.split("|"); nombre = `${s.art} ${s.w} ${s.g === "m" ? m : (f || m)}`; }
  } else if (t <= 27) {
    const [g1, g2] = combo.split("+");
    const a = sustantivo("TNG" + g1);
    let b; do { b = sustantivo("TNG" + g2); } while (b.w === a.w);
    nombre = `${a.art} ${a.w} y ${b.art} ${b.w}`;
  } else {
    const [g1, g2] = combo.split("'s ");
    const quien = sustantivo("TNG" + g1);
    const obj = sustantivo("TNG" + g2);
    nombre = `${obj.art} ${obj.w} ${quien.de} ${quien.w}`;
  }
  return titulo(nombre);
}

// ───────── Proveedores ─────────
function evaluarProveedor(cod) {
  let m;
  if ((m = cod.match(/^\[(\d+)-(\d+)\]$/))) return Number(m[1]) + d(Number(m[2]) - Number(m[1]) + 1) - 1;
  if ((m = cod.match(/^\((\d+)\)$/))) return 1 + (d(30) <= Number(m[1]) ? 1 : 0);
  if ((m = cod.match(/^1\/(\d+)$/))) return d(30) === 1 && d(30) <= 30 / Number(m[1]) ? 1 : 0;
  return d(30) <= Number(cod) ? 1 : 0;
}
function proveedores(iTipo, iTramo) {
  const hay = PROVEEDORES.map(([n, v]) => [n.replace("††", ""), evaluarProveedor(v[iTipo * 3 + iTramo])]).filter(([, k]) => k > 0);
  return hay.length ? hay.map(([n, k]) => (k > 1 ? `${n} ×${k}` : n)).join(" · ") : "ninguno";
}

function generarAsentamiento() {
  const sel = $("#tipo-asent").value;
  const iTipo = sel === "azar" ? d(TIPOS_ASENT.length) - 1 : Number(sel);
  const tipo = TIPOS_ASENT[iTipo];
  const t = d(30);
  const iTramo = Math.floor((t - 1) / 10);
  const pob = tipo.pob(t);
  const tramo = ["pequeño", "mediano", "grande"][iTramo];
  const lineas = [
    ["Tipo y población", "PROV", () => `${tipo.nombre}: ${pob.toLocaleString("es-ES")} habitantes (${tipo.formula}, 1d30: ${t} → tramo ${tramo})`],
    ["Gobierno", "SBG1", () => { const r = tirar("SBG1"); return `${r.res[0].valores[0]}: ${r.res[0].valores[1]}`; }],
    ["Ante los forasteros", "SBG2", () => texto(tirar("SBG2"))],
    ["Economía", "SBG3", () => {
      const r = tirar("SBG3");
      const p = r.res[0].valores[0];
      let s = `${p.replace(/\*+/g, "")}; precios ${r.res[1].valores[0]}`;
      if (p.endsWith("**")) s += " (tira 1d3 cada día para los precios de ese día)";
      else if (p.endsWith("*")) s += " (tira 1d30 cada día: con 1, la economía se hunde)";
      return s;
    }],
    ["Problema", "SBG4", () => {
      const r = tirar("SBG4");
      const tipo = r.res[0].valores[0].replace(/\*+/g, "");
      const grado = r.res[1].valores[0].replace("†", "");
      let s = `${tipo} (${grado})`;
      if (/^(incendios|enfermedad)$/.test(tipo) && r.tirada <= 20) s += d(3) <= 2 ? "; se extenderá" : "; no se extenderá";
      if (tipo === "borrachos" && d(3) === 1) s += "; además, mendicidad";
      if (tipo === "basuras" && d(3) <= 2) s += `; con enfermedad (${["leve", "moderada", "grave"][d(3) - 1]})`;
      return s;
    }],
    ["Amenaza cercana", "SBG5", () => texto(tirar("SBG5"))],
    ["Proveedores", "PROV", () => proveedores(iTipo, iTramo)],
    ["Celebración próxima", "SECE", () => texto(tirar("SECE"))],
  ];
  ficha = { titulo: `Asentamiento: ${tipo.nombre.split(" (")[0]} de ${pob.toLocaleString("es-ES")} habitantes`,
    lineas: lineas.map(([e, id, fn], i) => ({ e, id, fn, v: fn(), fija: i === 0 })) };
  pintarFicha();
}

function generarTaberna() {
  const lineas = [
    ["Nombre", "TNG", () => nombreTaberna()],
    ["Edificio", "TVN1", () => { const r = tirar("TVN1"); return `${r.res[0].valores[0]}; ${r.res[1].valores[0]}`; }],
    ["Alojamiento", "TVN2", () => {
      const r = tirar("TVN2");
      const [cat, aloj] = r.res[0].valores;
      const extras = [];
      if (cat === "pobre" && d(3) === 1) extras.push("establo");
      if (cat === "normal") { if (d(3) <= 2) extras.push("establo"); if (d(3) === 1) extras.push("casa de baños"); }
      if (cat === "buena") { extras.push("establo"); if (d(3) <= 2) extras.push("casa de baños"); }
      return `${aloj} (${cat})${extras.length ? "; " + extras.join(" y ") : ""}`;
    }],
    ["Rasgo destacado", "TVN3", () => {
      const r = tirar("TVN3");
      let s = `${r.res[0].valores[0]}: ${r.res[0].valores[1]}`;
      if (r.tirada === 25) { const c = tirar("CLS1a"); s += ` (el retratado: ${c.res[0].valores.join(", ")})`; }
      return s;
    }],
    ["Es conocida por", "TVN4", () => { const r = tirar("TVN4"); return `${r.res[0].valores[0]}: ${r.res[0].valores[1]}`; }],
    ["Plato estrella", "TVN5", () => texto(tirar("TVN5"))],
    ["Tabernero (NPCB3 + NPCO4)", "NPCB3", () => `${texto(tirar("NPCB3"))} y ${texto(tirar("NPCO4"))}`],
  ];
  ficha = { titulo: "Taberna", lineas: lineas.map(([e, id, fn]) => ({ e, id, fn, v: fn() })) };
  ficha.titulo = `Taberna: ${ficha.lineas[0].v}`;
  pintarFicha();
}

function generarTienda() {
  const shs = tirar("SHS");
  const precio = shs.res[0].valores[0];
  const [exist, cur] = shs.res[1].valores;
  const col = ["75 %", "90 %", "100 %", "125 %", "150 %"].indexOf(precio);
  const shk = tirar("SHK");
  const [actitud, mod] = shk.res[0].valores;
  const regateo = shk.res[0].valores[2 + col];
  const lineas = [
    ["Interior", "SHI", () => texto(tirar("SHI"))],
    ["Precios", "SHS", () => `${precio} del estándar`],
    ["Existencias", "SHS", () => `${exist} (común / poco común / raro: ${cur} entre 30)`],
    ["Tendero", "SHK", () => `${actitud} (reacción ${mod}); regateando acepta hasta el ${regateo} del estándar`],
    ["Reacción ante los PJ", "SHR", () => {
      const base = d(30);
      const n = Number(mod.replace("−", "-").replace("±", "")) || 0;
      const total = base + n;
      const f = POR_ID["SHR"].partes[0].filas.find((x) => enRango(x[0], Math.min(30, Math.max(1, total))));
      return `1d30 ${base} ${n >= 0 ? "+" : "−"} ${Math.abs(n)} = ${total} (sin Carisma): ${f[1]}`;
    }],
  ];
  ficha = { titulo: `Tienda (${actitud}, precios al ${precio})`,
    lineas: lineas.map(([e, id, fn], i) => ({ e, id, fn, v: fn(), fija: i > 0 && i < 4 })) };
  pintarFicha();
}

function generarGuardia() {
  const tipo = $("#tipo-guardia").value;
  const armas = () => { const r = tirar("ARMAS-G"); return `${r.res[0].valores[0]}${r.res[1].valores[0] !== "ninguna" ? " y " + r.res[1].valores[0] : ""}`; };
  let lineas, nombre;
  if (tipo === "guardia") {
    nombre = "Guardia de la ciudad";
    lineas = [
      ["Oficiales", "CG", () => tirar("CG").res[0].valores[0]],
      ["Tropa", "CG", () => tirar("CG").res[1].valores[0]],
      ["Equipo", "CG-REGLAS", () => `cota de malla${d(2) === 2 ? ", escudo" : ""}; armas: ${armas()} (todo el grupo)`],
    ];
  } else if (tipo === "dia" || tipo === "noche") {
    nombre = tipo === "dia" ? "Ronda de día" : "Ronda de noche";
    const parte = tipo === "dia" ? 0 : 1;
    lineas = [
      ["Composición", "CW", () => tirar("CW").res[parte].valores[0]],
      ["Equipo", "CG-REGLAS", () => `cota de malla${d(2) === 2 ? ", escudo" : ""}; armas: ${armas()} (todo el grupo)`],
    ];
  } else {
    nombre = "Patrulla fronteriza";
    lineas = [
      ["Tropa", "BP", () => tirar("BP").res[0].valores[0]],
      ["Guerreros adicionales", "BP", () => tirar("BP").res[1].valores[0]],
      ["¿Exploradores?", "CG-REGLAS", () => d(3) === 1 ? "sí: los guerreros de nivel 2+ son exploradores" : "no"],
      ["Guerreros", "CG-REGLAS", () => "placas, escudo, espada larga, mangual y lanza de caballería"],
      ["Hombres de armas", "CG-REGLAS", () => {
        const arm = d(2) === 1 ? "cota de malla" : "cuero";
        const esc = d(2) === 2 ? ", escudo" : "";
        return d(3) === 1 ? `${arm}${esc}; caballos ligeros y armados como los guerreros` : `${arm}${esc}; armas: ${armas()}`;
      }],
    ];
  }
  ficha = { titulo: nombre, lineas: lineas.map(([e, id, fn]) => ({ e, id, fn, v: fn(), fija: e === "Guerreros" })) };
  pintarFicha();
}

(function iniciar() {
  const sel = $("#tipo-asent");
  sel.innerHTML = `<option value="azar">al azar</option>` + TIPOS_ASENT.map((t, i) => `<option value="${i}">${t.nombre}</option>`).join("");
  $("#gen-asent").onclick = generarAsentamiento;
  $("#gen-taberna").onclick = generarTaberna;
  $("#gen-tienda").onclick = generarTienda;
  $("#gen-guardia").onclick = generarGuardia;
})();
