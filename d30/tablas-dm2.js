// DM Companion, lote 2 (vista y humanos): usa MONSTRUOS, ENCUENTROS y TABLA_AP de datos-dm2.js.

SECCIONES.push("DM: Monstruos");

// Humanos y semihumanos (p. 19). L = nivel del encuentro.
const HUMANOS = {
  "cleric":     { n: "clérigo", dg: "1d6/L", ca: "5", atq: "1 arma (1d6)", dist: "—", magia: "5 %", mv: "6", ts: "C:L", lider: null, tt: "K", notas: "conjuros", objetos: "C" },
  "dwarf":      { n: "enano", dg: "1d8", ca: "4", atq: "1 arma (1d8)", dist: "20 %", magia: "5 % por nivel", mv: "6", ts: "E:1", lider: 15, tt: "5M", notas: "+2 a la moral si su líder enano vive; por encima de nivel 5, el 25 % tiene el doble de PG", objetos: "D" },
  "dwarf, leader": { n: "líder enano", dg: "1d8/L", ca: "0", atq: "1 arma (1d8)", dist: "100 %", magia: "25 % por nivel", mv: "6", ts: "E:L", lider: null, tt: "5M", notas: "—", objetos: "D" },
  "elf":        { n: "elfo", dg: "1d6", ca: "5", atq: "1 arma (1d8)", dist: "50 % (con arco, y además espada)", magia: "5 % por nivel", mv: "12", ts: "E:1", lider: 12, tt: "N", notas: "+1 al ataque; conjuros; por encima de nivel 5, el 20 % con capa y botas élficas", objetos: "E" },
  "elf, leader": { n: "líder elfo", dg: "1d6/L", ca: "0", atq: "1 arma (1d8)", dist: "100 %", magia: "100 %", mv: "6", ts: "E:L", lider: null, tt: "N", notas: "+1 al ataque; lleva capa y botas élficas; conjuros", objetos: "E" },
  "fighter":    { n: "guerrero", dg: "1d8/L", ca: "2", atq: "1 arma (1d8)", dist: "—", magia: "5 % por nivel", mv: "6", ts: "G:L", lider: 5, tt: "J", notas: "—", objetos: "F" },
  "fighter, leader": { n: "líder guerrero", dg: "1d8/L+1", ca: "0", atq: "1 arma (1d8)", dist: "—", magia: "5 % por nivel", mv: "6", ts: "G:L", lider: null, tt: "J", notas: "—", objetos: "F" },
  "gnome":      { n: "gnomo", dg: "1d6", ca: "5", atq: "1 arma (1d6)", dist: "20 %", magia: "5 % por nivel", mv: "6", ts: "E:1", lider: 15, tt: "3M", notas: "—", objetos: "G" },
  "gnome, leader": { n: "líder gnomo", dg: "3d6", ca: "3", atq: "1 arma (1d6)", dist: "30 %", magia: "50 %", mv: "6", ts: "E:L", lider: null, tt: "3M", notas: "—", objetos: "G" },
  "halfling":   { n: "mediano", dg: "1d6/L", ca: "7", atq: "1 arma (1d6)", dist: "—", magia: "5 % por nivel", mv: "9", ts: "M:L (mediano)", lider: 5, tt: "K", notas: "bonificaciones de ladrón; su líder es como un líder guerrero humano", objetos: "G" },
  "magic-user": { n: "mago", dg: "1d4/L", ca: "9", atq: "1 arma (1d4)", dist: "—", magia: "5 % por nivel", mv: "12", ts: "M:L", lider: null, tt: "N", notas: "conjuros", objetos: "M" },
  "thief":      { n: "ladrón", dg: "1d4/L", ca: "7", atq: "1 arma (1d6)", dist: "10 %", magia: "5 % por nivel", mv: "12", ts: "L:L", lider: 3, tt: "M", notas: "ataque por la espalda (+4 al ataque, daño ×2)", objetos: "G" },
  "thief, leader": { n: "líder ladrón", dg: "1d4/L+1", ca: "4", atq: "1 arma (1d6)", dist: "100 %", magia: "10 % por nivel", mv: "12", ts: "L:L", lider: null, tt: "M", notas: "ataque por la espalda (+4 al ataque, daño ×2)", objetos: "G" },
};
const OBJ_HUMANOS = {
  C: ["maza +1", "pergamino (alzar a los muertos)", "placas +1", "pergamino (curar heridas graves)", "anillo de protección +1", "bastón de golpear (5 cargas)"],
  F: ["placas +1", "hacha de mano +1", "escudo +1", "espada +1", "poción de curación", "jabalinas de relámpago (4-6)"],
  D: ["cota de malla +1", "escudo +1", "martillo de guerra +1", "anillo +1 contra regeneradores", "ballesta +1 y 10 virotes +1", "hacha arrojadiza +1"],
  G: ["daga +1", "bolsa de contención", "cuerda de trepar", "espada +1", "botas élficas (a su talla)", "anillo de protección +1"],
  E: ["arco mágico +1 y 10 flechas +1", "escudo +1", "espada +1", "pergamino", "capa élfica", "botas élficas"],
  M: ["anillo de protección +1", "anillo de almacenar conjuros", "varita (de escarcha o de fuego, 4-6 cargas)", "poción de curación", "pergamino", "brazales de defensa"],
};
const NOMBRES_OBJ = { C: "clérigo", F: "guerrero", D: "enano", G: "gnomo, mediano y ladrón", E: "elfo", M: "mago" };

TABLAS.push(
{ id: "AP", titulo: "Número de criaturas (resultados en campana)", seccion: "DM: Monstruos", pagina: 14, libro: "dm", sinTirada: true,
  nota: "Busca el rango #AP del encuentro y tira 1d30 en su fila (en lugar del dado indicado). «R2» = tira otra vez en la fila de debajo. El generador «Encuentro de mazmorra» lo hace por ti.",
  partes: [{ clave: "d30", cols: ["#AP", "Sustituye a"].concat(Array.from({ length: 30 }, (_, i) => String(i + 1))), filas: Object.entries(TABLA_AP).flatMap(([k, v]) => [["", k, v.dado, ...v.v]].concat(v.r2 ? [["", "↳ R2", "", ...v.r2]] : [])) }] },
...Object.entries(ENCUENTROS).map(([nivel, cols]) => ({
  id: `ENC${nivel}`, titulo: `Encuentros de nivel ${nivel}`, seccion: "DM: Monstruos", pagina: Number(nivel) <= 3 ? 15 : Number(nivel) <= 5 ? 16 : Number(nivel) <= 7 ? 17 : 18, libro: "dm",
  nota: cols.length === 2 ? "Primero 1d30 para la columna: 1-20 comunes, 21-30 poco comunes. Después 1d30 en esa columna. #AP = número de criaturas (usa la tabla de campana)." : "Primero 1d30 para la columna: 1-10 subgrupo A, 11-20 subgrupo B, 21-30 subgrupo C. Después 1d30 en esa columna. #AP = número de criaturas (usa la tabla de campana).",
  partes: cols.map((c, i) => ({ nombre: cols.length === 2 ? ["Comunes (1-20)", "Poco comunes (21-30)"][i] : [`Subgrupo A (1-10)`, `Subgrupo B (11-20)`, `Subgrupo C (21-30)`][i], clave: "d30", cols: ["Monstruo", "#AP"], filas: c.map((f, j) => [String(j + 1), f[0], f[1]]) })),
})),
{ id: "MONS", titulo: "Fichas de monstruos", seccion: "DM: Monstruos", pagina: 20, libro: "dm", sinTirada: true,
  nota: "DG = dados de golpe (d8 salvo que se indique); PG = puntos de golpe fijos. Movimiento: «/n» volando, «//n» nadando. Salvación como clase y nivel (G = guerrero, M = mago, C = clérigo, E = enano, NM = hombre normal). Tesoro: tipo de tesoro de 1e en la guarida; entre paréntesis, el individual fuera de ella; un número delante multiplica el tipo.",
  partes: [{ clave: "d30", cols: ["Monstruo", "DG", "CA", "Ataques", "Mov.", "Salv.", "Tesoro", "Notas"], filas: MONSTRUOS.map((m) => ["", m.n, m.dg, m.ca, m.atq, m.mv, m.ts, m.tt, m.notas]) }] },
{ id: "HUM", titulo: "Humanos y semihumanos", seccion: "DM: Monstruos", pagina: 19, libro: "dm", sinTirada: true,
  nota: "L = nivel indicado en el encuentro (p. ej., «ladrón de nivel 1»). Líder: si aparecen al menos tantos, uno es líder. % a distancia: proporción con arma a distancia además de la normal. % objeto mágico: posibilidad de cada uno (tira en la tabla de su clase). Tesoro: individual fuera de la guarida, multiplicado por el nivel.",
  partes: [{ clave: "d30", cols: ["Tipo", "DG", "CA", "Ataques", "% a distancia", "% objeto mágico", "Mov.", "Salv.", "Líder si ≥", "Tesoro", "Notas"], filas: Object.values(HUMANOS).map((h) => ["", h.n, h.dg, h.ca, h.atq, h.dist, h.magia, h.mv, h.ts, h.lider ? String(h.lider) : "—", h.tt, h.notas]) }] },
...Object.entries(OBJ_HUMANOS).map(([k, l]) => ({ id: `OBJH-${k}`, titulo: `Objetos mágicos típicos: ${NOMBRES_OBJ[k]}`, seccion: "DM: Monstruos", pagina: 19, libro: "dm",
  nota: "Por encima de nivel 5, las bonificaciones pueden subir a +2.",
  partes: [{ clave: "d30", cols: ["Objeto"], filas: l.map((o, i) => [`${i * 5 + 1}-${i * 5 + 5}`, o]) }] })),
);
