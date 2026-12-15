// Tablas traducidas del d30 Sandbox Companion (New Big Dragon Games, OGL 1.0a).
// Uso privado. Formato de cada tabla:
//   { id, titulo, seccion, pagina, nota, partes: [ { nombre, clave, cols, filas } ] }
// clave: "d30" (rango sobre la tirada), "u" (cifra de las unidades; 0 = 10, 20 o 30),
//        "d" (decenas: rangos 1-10 / 11-20 / 21-30), "m5" (columna (tirada-1)%5+1).
// Los textos con [1=a, 2=b] se resuelven solos con una tirada extra.

const U = ["1","2","3","4","5","6","7","8","9","0"];
const D = ["1-10","11-20","21-30"];
const n30 = (vals) => vals.map((v, i) => [String(i + 1)].concat(Array.isArray(v) ? v : [v]));
const nU = (vals) => vals.map((v, i) => [U[i]].concat(Array.isArray(v) ? v : [v]));
const nD = (vals) => vals.map((v, i) => [D[i]].concat(Array.isArray(v) ? v : [v]));

const SECCIONES = [
  "PNJ con clase",
  "Oficios",
  "Rasgos físicos",
  "Personalidad y conducta",
  "Trasfondo",
  "Idiomas",
];

const TABLAS = [
// ───────────────────────── PNJ con clase (p. 38) ─────────────────────────
{ id: "CLS1a", titulo: "CLS1a: Clase y raza (Oe/1e)", seccion: "PNJ con clase", pagina: 38,
  nota: "Para reglas tipo Oe/1e. Con 28-30: en 1e tira en CLS1ax; en Oe, repite.",
  partes: [{ clave: "d30", cols: ["Clase", "Raza"], filas: n30([
    ["clérigo","humano"],["clérigo","humano"],["druida","elfo"],["druida","humano"],["druida","humano"],
    ["guerrero","enano"],["guerrero","elfo"],["guerrero","mediano"],["guerrero","humano"],["guerrero","humano"],
    ["paladín","humano"],["explorador","humano"],["mago","elfo"],["mago","humano"],["mago","humano"],
    ["ilusionista","humano"],["ladrón","enano"],["ladrón","elfo"],["ladrón","mediano"],["ladrón","humano"],
    ["ladrón","humano"],["asesino","enano"],["asesino","elfo"],["asesino","mediano"],["asesino","humano"],
    ["asesino","humano"],["monje","humano"],
    ["tira en CLS1ax (1e) o repite (Oe)","—"],["tira en CLS1ax (1e) o repite (Oe)","—"],["tira en CLS1ax (1e) o repite (Oe)","—"],
  ]) }] },
{ id: "CLS1b", titulo: "CLS1b: Clase (BX)", seccion: "PNJ con clase", pagina: 38,
  nota: "Para reglas tipo BX, donde enano, elfo y mediano son clases.",
  partes: [{ clave: "d30", cols: ["Clase"], filas: [
    ["1-4","clérigo"],["5-8","enano"],["9-12","elfo"],["13-18","guerrero"],
    ["19-22","mediano"],["23-26","mago"],["27-30","ladrón"],
  ] }] },
{ id: "CLS1ax", titulo: "CLS1ax: Multiclase y razas propias de 1e", seccion: "PNJ con clase", pagina: 38,
  nota: "Multiclase: usa el resultado de nivel de CLS2 para la primera clase; para cada clase adicional tira 1d5 de ajuste (1 = −2, 2 = −1, 3 = ±0, 4 = +1, 5 = +2).",
  partes: [{ clave: "d30", cols: ["Clase", "Raza"], filas: n30([
    ["clérigo","semielfo"],["clérigo","semiorco"],["clérigo/guerrero","semielfo"],["clérigo/guerrero","semiorco"],
    ["[1=clérigo/guerrero/mago, 2=clérigo/explorador, 3=clérigo/mago]","semielfo"],
    ["[1=clérigo/ladrón, 2=clérigo/asesino]","semiorco"],
    ["druida","semielfo"],["guerrero","semielfo"],["guerrero","gnomo"],["guerrero","semiorco"],
    ["guerrero/mago","elfo"],["guerrero/mago","semielfo"],["guerrero/ilusionista","gnomo"],
    ["guerrero/ladrón","enano"],["guerrero/ladrón","elfo"],["guerrero/ladrón","gnomo"],["guerrero/ladrón","semielfo"],
    ["guerrero/ladrón","mediano"],["[1=guerrero/ladrón, 2=guerrero/asesino]","semiorco"],
    ["guerrero/mago/ladrón","[1=elfo, 2=semielfo]"],["explorador","semielfo"],["mago","semielfo"],
    ["mago/ladrón","elfo"],["mago/ladrón","semielfo"],["ilusionista","gnomo"],["ilusionista/ladrón","gnomo"],
    ["ladrón","gnomo"],["ladrón","semielfo"],["ladrón","semiorco"],["asesino","[1=gnomo, 2=semielfo, 3=semiorco]"],
  ]) }] },
{ id: "CLS2", titulo: "CLS2: Alineamiento, sexo y nivel", seccion: "PNJ con clase", pagina: 38,
  nota: "Nivel: elige un tramo de 5 niveles adecuado a la campaña o al encuentro; −2 = el 1.º de esos 5 niveles, −1 = el 2.º, ±0 = el 3.º, +1 = el 4.º, +2 = el 5.º. En 1e, tira además 1d3 para el matiz del alineamiento [1=/bueno, 2=/neutral, 3=/maligno] y ajústalo a la clase si hace falta.",
  partes: [{ clave: "d30", cols: ["Alineamiento", "Sexo", "Nivel"], filas: Array.from({ length: 30 }, (_, i) => {
    const r = i + 1;
    const al = ["caótico", "legal", "neutral"][r % 3];
    const sexo = r <= 15 ? "varón" : "mujer";
    const adj = ["−2", "−1", "±0", "+1", "+2"][Math.floor(((r - 1) % 15) / 3)];
    return [String(r), al, sexo, adj];
  }) }] },

// ───────────────────── Características (p. 39) ─────────────────────
{ id: "ESC", titulo: "Escalas de generación de características", seccion: "PNJ con clase", pagina: 39,
  nota: "Tira 1d30 por cada característica y busca el resultado en la escala (A/B/C/D) que le corresponda según la clase, el tipo de PNJ o la raza y el sexo (tablas siguientes).",
  partes: [{ clave: "d30", cols: ["A (excepcional)", "B (por encima de la media)", "C (media)", "D (por debajo de la media)"], filas: Array.from({ length: 30 }, (_, i) => {
    const A = [15,15,15,15,15,15,15,15,15,15,16,16,16,16,16,16,16,16,16,17,17,17,17,17,17,17,18,18,18,18];
    const B = [13,13,13,13,13,13,13,13,13,13,13,13,14,14,14,14,14,14,14,14,14,14,14,14,15,15,15,15,15,15];
    const C = [9,9,9,9,9,9,9,10,10,10,10,10,10,10,11,11,11,11,11,11,11,12,12,12,12,12,12,13,13,13];
    const Dd = [7,7,7,7,7,7,7,8,8,8,8,8,8,8,9,9,9,9,9,9,9,10,10,10,10,10,10,10,10,10];
    return [String(i + 1), A[i], B[i], C[i], Dd[i]].map(String);
  }) }] },
{ id: "ESC-CLASE", titulo: "Escala por clase (incluye las «razas-clase» de BX)", seccion: "PNJ con clase", pagina: 39, sinTirada: true,
  nota: "* Si usas la letra más alta en una característica, usa la más baja en la otra, y al revés.",
  partes: [{ clave: "d30", cols: ["Clase", "FUE", "INT", "SAB", "DES", "CON", "CAR"], filas: [
    ["", "clérigo","A/B*","C","A","B","B/A*","C"],
    ["", "druida","B","C","A","B","C","A"],
    ["", "guerrero / enano","A","C","B","B/A*","A/B*","C"],
    ["", "paladín / elfo","A","A","B","B/C*","C/B*","C"],
    ["", "explorador","B","B","A","C","A","C"],
    ["", "mago","B","A","C","A","B","C"],
    ["", "ilusionista","C","A","C","A","B","B"],
    ["", "ladrón / mediano","B","A","C","A","C","B"],
    ["", "asesino","A","A","C","A","C","C"],
    ["", "monje","A","C","A","A","B","C"],
  ] }] },
{ id: "ESC-TIPO", titulo: "Escala por tipo de PNJ (todos humanos)", seccion: "PNJ con clase", pagina: 39, sinTirada: true,
  partes: [{ clave: "d30", cols: ["Tipo", "FUE", "INT", "SAB", "DES", "CON", "CAR"], filas: [
    ["", "alquimista","D","A","B","A","C","C"],
    ["", "herrero","A","B","C","B","A","B"],
    ["", "capitán/navegante","C","B","A","C","C","B"],
    ["", "hombre de armas","B","C","C","B","B","C"],
    ["", "maestro mercader","C","C","B","C","D","A"],
    ["", "marinero","B","B","B","B","B","D"],
    ["", "sabio (clérigo)","C","A","B","B","B","C"],
    ["", "sabio (mago)","C","A","A","B","B","C"],
    ["", "sabio (mago/clérigo)","C","A","A","B","B","C"],
    ["", "espía","C","A","B","A","B","A"],
  ] }] },
{ id: "ESC-RAZA", titulo: "Escala por raza y sexo", seccion: "PNJ con clase", pagina: 39, sinTirada: true,
  partes: [{ clave: "d30", cols: ["Raza, sexo", "FUE", "INT", "SAB", "DES", "CON", "CAR"], filas: [
    ["", "enano, mujer","B","C","C","B","C","B"],
    ["", "enano, varón","A","C","C","B","A","C"],
    ["", "humano, mujer","C","C","C","C","D","C"],
    ["", "humano, varón","B","C","C","C","C","C"],
    ["", "elfo, mujer","D","B","B","C","A","B"],
    ["", "elfo, varón","C","B","B","A","B","B"],
    ["", "semielfo, mujer","C","B","C","A","B","B"],
    ["", "semielfo, varón","B","B","C","A","C","B"],
    ["", "mediano, mujer","D","C","D","B","C","C"],
    ["", "mediano, varón","C","C","B","B","C","C"],
  ] }] },

// ───────────────────── Equipo rápido (p. 40) ─────────────────────
{ id: "EQ-GUE", titulo: "Equipo: guerrero / paladín", seccion: "PNJ con clase", pagina: 40,
  nota: "Unidades: arma y escudo. Decenas: armadura. ¹ Un guerrero sin escudo tiene un 50 % de tener una segunda arma: tira en «Segunda arma».",
  partes: [
    { nombre: "Arma y escudo", clave: "u", cols: ["Arma", "Escudo"], filas: nU([
      ["hacha de batalla","no¹"],["martillo de guerra","no¹"],["espada ancha","no¹"],["espada larga","no¹"],
      ["espadón (a dos manos)","no¹"],["arma de asta a dos manos","no¹"],["hacha de batalla","sí"],
      ["martillo de guerra","sí"],["espada ancha","sí"],["espada larga","sí"]]) },
    { nombre: "Armadura", clave: "d", cols: ["Armadura"], filas: nD(["cuero","cota de malla","armadura de placas"]) },
  ] },
{ id: "EQ-EXP", titulo: "Equipo: explorador / elfo (BX)", seccion: "PNJ con clase", pagina: 40,
  partes: [
    { nombre: "Arma y escudo", clave: "u", cols: ["Arma", "Escudo"], filas: nU([
      ["arco largo","no"],["arco corto","no"],["daga","no"],["espada corta","no"],["espada larga","no"],
      ["arco largo","sí"],["arco corto","sí"],["daga","sí"],["espada corta","sí"],["espada larga","sí"]]) },
    { nombre: "Armadura", clave: "d", cols: ["Armadura"], filas: nD(["cuero","cota de malla","armadura de placas"]) },
  ] },
{ id: "EQ-ENA", titulo: "Equipo: enano (BX)", seccion: "PNJ con clase", pagina: 40,
  partes: [
    { nombre: "Arma y escudo", clave: "u", cols: ["Arma", "Escudo"], filas: nU([
      ["hacha de mano","no"],["hacha arrojadiza","no"],["martillo de guerra","no"],["maza","no"],["espada","no"],
      ["hacha de mano","sí"],["hacha arrojadiza","sí"],["martillo de guerra","sí"],["maza","sí"],["espada","sí"]]) },
    { nombre: "Armadura", clave: "d", cols: ["Armadura"], filas: nD(["cuero","cota de malla","armadura de placas"]) },
  ] },
{ id: "EQ-MED", titulo: "Equipo: mediano (BX)", seccion: "PNJ con clase", pagina: 40,
  partes: [
    { nombre: "Arma y escudo", clave: "u", cols: ["Arma", "Escudo"], filas: nU([
      ["hacha de mano","no"],["arco corto","no"],["ballesta","no"],["daga","no"],["maza","no"],
      ["espada (corta)","no"],["hacha de mano","sí"],["daga","sí"],["maza","sí"],["espada (corta)","sí"]]) },
    { nombre: "Armadura", clave: "d", cols: ["Armadura"], filas: nD(["cuero","cota de malla","armadura de placas"]) },
  ] },
{ id: "EQ-2A", titulo: "Equipo: segunda arma", seccion: "PNJ con clase", pagina: 40,
  nota: "Solo cuando se indique (guerrero sin escudo, 50 %). Se usan las decenas.",
  partes: [{ clave: "d", cols: ["Segunda arma"], filas: nD(["arco corto","arco largo","ballesta"]) }] },
{ id: "EQ-CLE", titulo: "Equipo: clérigo", seccion: "PNJ con clase", pagina: 40,
  partes: [
    { nombre: "Arma y armadura", clave: "u", cols: ["Arma", "Armadura"], filas: nU([
      ["garrote","cuero"],["maza","cuero"],["martillo","cuero"],["garrote","cota de malla"],["maza","cota de malla"],
      ["martillo","cota de malla"],["garrote","placas"],["maza","placas"],["martillo","placas"],["honda","cuero"]]) },
    { nombre: "Complemento", clave: "d", cols: ["Complemento"], filas: nD(["escudo","símbolo sagrado","agua bendita"]) },
  ] },
{ id: "EQ-DRU", titulo: "Equipo: druida", seccion: "PNJ con clase", pagina: 40,
  nota: "Solo se usan las unidades.",
  partes: [{ nombre: "Arma y armadura", clave: "u", cols: ["Arma", "Armadura"], filas: nU([
    ["garrote","ninguna"],["daga","ninguna"],["martillo","ninguna"],["lanza","ninguna"],["bastón","ninguna"],
    ["garrote","cuero"],["daga","cuero"],["martillo","cuero"],["lanza","cuero"],["bastón","cuero"]]) }] },
{ id: "EQ-MAG", titulo: "Equipo: mago / ilusionista", seccion: "PNJ con clase", pagina: 40,
  partes: [
    { nombre: "Arma", clave: "u", cols: ["Arma"], filas: nU([
      "bastón bo","daga","bastón jo","daga + bastón bo","daga + bastón jo","daga + dardos","bastón bo + dardos",
      "bastón jo + dardos","daga + bastón bo + dardos","daga + bastón jo + dardos"]) },
    { nombre: "Otros", clave: "d", cols: ["Otros"], filas: nD(["pergamino","pluma y tinta","pergamino, pluma y tinta"]) },
  ] },
{ id: "EQ-LAD", titulo: "Equipo: ladrón / asesino", seccion: "PNJ con clase", pagina: 40,
  nota: "Todos los ladrones llevan herramientas de ladrón. Un asesino tiene además un 50 % de llevar escudo.",
  partes: [
    { nombre: "Arma y armadura", clave: "u", cols: ["Arma", "Armadura"], filas: nU([
      ["garrote","ninguna"],["daga","ninguna"],["espada ancha","ninguna"],["espada corta","ninguna"],["espada larga","ninguna"],
      ["garrote","cuero"],["daga","cuero"],["espada ancha","cuero"],["espada corta","cuero"],["espada larga","cuero"]]) },
    { nombre: "Otros", clave: "d", cols: ["Otros"], filas: nD(["dardos","veneno","dardos + veneno"]) },
  ] },
{ id: "EQ-MON", titulo: "Equipo: monje", seccion: "PNJ con clase", pagina: 40,
  nota: "Solo se usan las unidades.",
  partes: [{ nombre: "Arma", clave: "u", cols: ["Arma"], filas: nU([
    "bastón bo","garrote","ballesta","daga","hacha de mano","jabalina","bastón jo","arma de asta","lanza","bastón"]) }] },

// ───────────────────── Objetos mágicos (p. 41) ─────────────────────
{ id: "OM-REGLAS", titulo: "Objetos mágicos: qué tirar según clase y nivel", seccion: "PNJ con clase", pagina: 41, sinTirada: true,
  nota: "ARMA: convierte el arma principal del PNJ en +1. ARMADURA: convierte su armadura (o escudo) en +1; si no llevaba armadura, recibe la mínima permitida a su clase, +1. Las columnas I-IV se tiran con 1d30 (decenas); el resultado remite a una subtabla de 1d10.",
  partes: [{ clave: "d30", cols: ["Grupo", "Niveles 1-3", "Niveles 4-6", "Niveles 7-9", "Niveles 10+"], filas: [
    ["", "Clérigos","1 tirada en I","1 en I y 1 en II","Arma + Armadura + 1 en III","Arma + Armadura + 1 en II y 1 en IV"],
    ["", "Guerreros / enanos","1 tirada en I","1 en I y 1 en II","Arma + Armadura + 1 en III","Arma + Armadura + 1 en IV"],
    ["", "Magos / elfos","1 tirada en I","1 en I y 1 en II","Arma(M) + Anillo(P) + 1 en I y 1 en III","Arma(M) + Anillo(P) + 1 en III y 1 en IV"],
    ["", "Ladrones / medianos","1 tirada en I","1 en I y 1 en II","Arma + Armadura + 1 en III","Arma + Armadura + 1 en IV"],
  ] }] },
{ id: "OM-CLE", titulo: "Objetos mágicos: columnas de clérigos", seccion: "PNJ con clase", pagina: 41,
  partes: [{ clave: "d", cols: ["I", "II", "III", "IV"], filas: nD([
    ["Arma","Varios I","Varios II","Varios II"],["Armadura","Pociones I","Pociones II","Pociones II"],["Varios I","Anillos I","Clérigo","Clérigo"]]) }] },
{ id: "OM-GUE", titulo: "Objetos mágicos: columnas de guerreros / enanos", seccion: "PNJ con clase", pagina: 41,
  partes: [{ clave: "d", cols: ["I", "II", "III", "IV"], filas: nD([
    ["Arma","Varios I","Pociones I","Pociones II"],["Armadura","Anillos I","Anillos I","Anillos II"],["Varios I","Pociones I","Guerrero","Guerrero"]]) }] },
{ id: "OM-MAG", titulo: "Objetos mágicos: columnas de magos / elfos", seccion: "PNJ con clase", pagina: 41,
  nota: "M = solo la primera arma, si tiene más de una. P = anillo de protección +1.",
  partes: [{ clave: "d", cols: ["I", "II", "III", "IV"], filas: nD([
    ["Varios I","Anillos I","Varios II","Varios II"],["Anillos I","Pociones I","Pociones II","Anillos II"],["Pociones I","Varitas I","Varitas I","Varitas II"]]) }] },
{ id: "OM-LAD", titulo: "Objetos mágicos: columnas de ladrones / medianos", seccion: "PNJ con clase", pagina: 41,
  partes: [{ clave: "d", cols: ["I", "II", "III", "IV"], filas: nD([
    ["Arma","Varios I","Varios II","Varios II"],["Armadura","Pociones I","Espadas","Espadas"],["Varios I","Anillos I","Pociones I","Pociones II"]]) }] },
{ id: "Anillos I", titulo: "Anillos I", seccion: "PNJ con clase", pagina: 41, dado: 10,
  partes: [{ clave: "u", cols: ["Anillo"], filas: nU(["control de animales","caída de pluma","resistencia al fuego","acción libre","invisibilidad","protección +1","natación","telequinesis","calor","caminar sobre las aguas"]) }] },
{ id: "Anillos II", titulo: "Anillos II", seccion: "PNJ con clase", pagina: 41, dado: 10,
  partes: [{ clave: "u", cols: ["Anillo"], filas: nU(["control de plantas","control de humanos","control de muertos vivientes","invocación de djinn","invisibilidad","protección +1, radio de 1,5 m (5')","regeneración","almacenar conjuros","devolver conjuros","visión de rayos X"]) }] },
{ id: "Varitas I", titulo: "Varitas I", seccion: "PNJ con clase", pagina: 41, dado: 10,
  partes: [{ clave: "u", cols: ["Varita"], filas: nU(["hechizar (persona)","miedo","ilusión","proyectiles mágicos","telarañas","detección de trampas","detección de enemigos","detección de magia","detección de metales","detección de puertas secretas"]) }] },
{ id: "Varitas II", titulo: "Varitas II", seccion: "PNJ con clase", pagina: 41, dado: 10,
  nota: "* Izquierda de la barra = BX; derecha = 1e.",
  partes: [{ clave: "u", cols: ["Varita"], filas: nU(["frío/escarcha*","hechizar (monstruo)","bolas de fuego/fuego*","ilusión","relámpagos","negación","parálisis","polimorfismo","(bastón de) golpear","(anillo de) almacenar conjuros"]) }] },
{ id: "Pociones I", titulo: "Pociones I", seccion: "PNJ con clase", pagina: 41, dado: 10,
  partes: [{ clave: "u", cols: ["Poción"], filas: nU(["disminución","trepar","resistencia al frío","PES (percepción extrasensorial)","resistencia al fuego","forma gaseosa","crecimiento","curación","invisibilidad","levitación"]) }] },
{ id: "Pociones II", titulo: "Pociones II", seccion: "PNJ con clase", pagina: 41, dado: 10,
  partes: [{ clave: "u", cols: ["Poción"], filas: nU(["clariaudiencia","clarividencia","control de animales","control de personas","control de muertos vivientes","fuerza de gigante","heroísmo","invulnerabilidad","polimorfismo propio","velocidad"]) }] },
{ id: "Varios I", titulo: "Varios I", seccion: "PNJ con clase", pagina: 41, dado: 10,
  partes: [{ clave: "u", cols: ["Objeto"], filas: nU(["bolsa de contención","brazales de defensa (CA 8)","broche escudo","escoba voladora","botas élficas","capa élfica","anillo de protección +1","cuerda de trepar","tira 1d10 en Pociones I","tira 1d10 en Anillos I"]) }] },
{ id: "Varios II", titulo: "Varios II", seccion: "PNJ con clase", pagina: 41, dado: 10,
  partes: [{ clave: "u", cols: ["Objeto"], filas: nU(["amuleto contra el espionaje (contra bolas de cristal y PES)","brazales de defensa (CA 7)","botas de levitación","botas de velocidad","capa y botas élficas","capa de desplazamiento","alfombra voladora","yelmo de lectura (idiomas y magia)","cuerno de la destrucción","medallón de PES"]) }] },
{ id: "Espadas", titulo: "Espadas", seccion: "PNJ con clase", pagina: 41, dado: 10,
  nota: "Tira 1d3 para el tipo [1=corta, 2=ancha, 3=larga]; los medianos, siempre corta; los enanos pueden cambiarla por un hacha del mismo tipo.",
  partes: [{ clave: "u", cols: ["Espada"], filas: nU(["+1, +2 contra licántropos","+1, +2 contra dragones","+1, +2 contra criaturas encantadas","+1, +2 contra regeneradores","+1, +2 contra lanzadores de conjuros","+1, +2 contra muertos vivientes","+1, llameante","+1, luz (radio de 9 m / 30')","+1, localizar objetos","+2"]) }] },
{ id: "Guerrero", titulo: "Objetos de guerrero", seccion: "PNJ con clase", pagina: 41, dado: 10,
  partes: [{ clave: "u", cols: ["Objeto"], filas: nU(["botas de velocidad","botas de levitación","guanteletes de fuerza de ogro","cinturón de fuerza de gigante","capa y botas élficas","yelmo de telepatía","cuerno de la destrucción","anillo de protección +2","anillo de regeneración","brazales de defensa (CA 7)"]) }] },
{ id: "Clérigo", titulo: "Objetos de clérigo", seccion: "PNJ con clase", pagina: 41, dado: 10,
  partes: [{ clave: "u", cols: ["Objeto"], filas: nU(["bastón de curación","bastón serpiente","bastón de mando","bastón de sanación","bastón de golpear","bastón de expulsar (muertos vivientes)","maza de disrupción","honda certera","anillo de regeneración","anillo de almacenar conjuros (solo conjuros de clérigo)"]) }] },

// ───────────────────── Oficios (p. 42) ─────────────────────
{ id: "NPCO1", titulo: "NPCO1: Raza, sexo y tipo de oficio", seccion: "Oficios", pagina: 42,
  partes: [
    { nombre: "Raza y sexo", clave: "u", cols: ["Raza, sexo"], filas: nU(["enano, mujer","enano, varón","humano, mujer","humano, varón","elfo, mujer","elfo, varón","semielfo, mujer","semielfo, varón","mediano, mujer","mediano, varón"]) },
    { nombre: "Tipo de oficio", clave: "d", cols: ["Oficio"], filas: nD(["mercader (tira en NPCO2a)","artesano (tira en NPCO2b)","otros (tira en NPCO2c)"]) },
  ] },
{ id: "NPCO2a", titulo: "NPCO2a: Mercader de…", seccion: "Oficios", pagina: 42,
  partes: [{ clave: "d30", cols: ["Mercancía"], filas: n30(["antigüedades","armaduras","objetos de arte","cerveza","poleas y aparejos","libros","materiales de construcción","ropa","pienso y semillas","comestibles","muebles","joyas","artículos de cuero","ganado menor","rarezas","perfumes y jabones","artículos personales","gemas y metales preciosos","cuerdas","alfombras y tapices","especias","herramientas","antorchas y lámparas","armas","vino","armas mágicas","armaduras mágicas","objetos mágicos (en general)","pergaminos","pociones"]) }] },
{ id: "NPCO2b", titulo: "NPCO2b: Artesano / oficio", seccion: "Oficios", pagina: 42,
  partes: [{ clave: "d30", cols: ["Oficio"], filas: n30(["contable","arquitecto","armero","constructor de barcas","fabricante de botas","fabricante de arcos","carpintero","alfombrero","tallista","zapatero remendón","tonelero","flechero","vidriero","orfebre","sombrerero","joyero","lamparero","marroquinero","cantero","minero","metalista","alfarero","cordelero","talabartero","herrero","sastre","curtidor","tejedor","ruedero","vinatero"]) }] },
{ id: "NPCO2c", titulo: "NPCO2c: Otros oficios", seccion: "Oficios", pagina: 42,
  partes: [{ clave: "d30", cols: ["Oficio"], filas: n30(["actor","alquimista","domador de animales","asesino","artista","astrólogo","escritor","panadero","barbero","mendigo","carnicero","artista de circo","cocinero","bailarín","pescador","adivino","intérprete","mercenario","mensajero","juglar","orador","poeta","político","titiritero","sabio","marinero","escultor","maestro","trampero","enterrador"]) }] },
{ id: "NPCO3", titulo: "NPCO3: Situación laboral y calidad", seccion: "Oficios", pagina: 42,
  partes: [
    { nombre: "Situación", clave: "u", cols: ["Situación"], filas: nU(["vive y trabaja cerca","nómada / temporero","busca mercancía o trabajo","le encanta lo que hace","está aburrido de su trabajo","odia lo que hace","lleva mucho tiempo en ello","es nuevo en el oficio","uno más en una larga lista de oficios distintos","su familia lleva generaciones dedicándose a esto"]) },
    { nombre: "Oferta / habilidad", clave: "d", cols: ["Oferta / habilidad"], filas: nD(["poco género / flojo","género corriente / normal","bien surtido / maestro"]) },
  ] },
{ id: "NPCO4", titulo: "NPCO4: Talante", seccion: "Oficios", pagina: 42,
  partes: [{ clave: "d30", cols: ["Talante"], filas: n30(["aspirante","acaparador","aventurero","ambicioso","cuidadoso","intrigante","codicioso","embustero","destructivo","desapasionado","emprendedor","generoso","avaro","servicial","humanitario","impetuoso","curioso","lógico","lujurioso","malicioso","complaciente","filántropo","protector","temerario","maquinador","astuto","arribista","traicionero","rastrero","vengativo"]) }] },

// ───────────────────── Rasgos físicos (p. 46) ─────────────────────
{ id: "NPCA1", titulo: "NPCA1: Cuerpo", seccion: "Rasgos físicos", pagina: 46,
  partes: [{ clave: "d30", cols: ["Cuerpo"], filas: n30(["pecho de barril","fornido","grandote","musculoso","atlético","cuello de toro","corpulento","desgarbado como un potro","compacto","rellenito","larguirucho","de complexión pesada","robusto","hercúleo","recio","desmadejado","barrigón","con forma de pera","pecho de pichón","menudo","sólido","escultural","achaparrado","encorvado","fornido y alto","fibroso","rechoncho","bien formado","ancho","esbelto"]) }] },
{ id: "NPCA2", titulo: "NPCA2: Piel", seccion: "Rasgos físicos", pagina: 46,
  partes: [{ clave: "d30", cols: ["Piel"], filas: n30(["alabastro","ámbar","beis claro","beis medio","beis oscuro","beis dorado","bizcocho","bronce claro","bronce medio","bronce oscuro","castaña","cacao claro","cacao medio","cacao oscuro","dorada clara","dorada media","dorada oscura","miel clara","miel media","miel oscura","blanco lechoso","porcelana","sonrosada","rubicunda","rojiza","bronceada clara","bronceada media","bronceada oscura","bronceada dorada","leonada"]) }] },
{ id: "NPCA3", titulo: "NPCA3: Cara", seccion: "Rasgos físicos", pagina: 46,
  partes: [{ clave: "d30", cols: ["Cara"], filas: n30(["cara de niño","rasgos ásperos","cara lozana","cara redonda","ceño surcado","bien parecido","guapo","cara afilada","cara curtida","rostro esculpido","barbilla partida","barbilla huidiza","mofletes","hoyuelos","ojos almendrados","ojos saltones","ojos redondos","ojos rasgados","rasgos cincelados","rasgos finos","rasgos estrechos","rasgos extraños","rasgos débiles","labios carnosos","labios gruesos","labios finos","nariz ganchuda","nariz larga","nariz chata","nariz respingona"]) }] },
{ id: "NPCA4", titulo: "NPCA4: Color de ojos", seccion: "Rasgos físicos", pagina: 46,
  partes: [{ clave: "d30", cols: ["Ojos"], filas: n30(["amatista","aguamarina brillante","aguamarina media","aguamarina oscura","azul claro","azul medio","azul profundo","azul zafiro","azul acero","marrón oscuro","marrón medio","marrón claro","marrón castaño","verde claro","verde medio","verde oscuro","verde jade","gris perla","gris claro","gris medio","miel claro","miel medio","avellana pardo","avellana verdoso","azul vincapervinca","lavanda","rosa","ciruela","violeta claro","violeta oscuro"]) }] },
{ id: "NPCA5", titulo: "NPCA5: Color de pelo", seccion: "Rasgos físicos", pagina: 46,
  partes: [{ clave: "d30", cols: ["Pelo"], filas: n30(["negro","negro suave","castaño oscuro","castaño rojizo oscuro","castaño ceniza oscuro","castaño medio","castaño rojizo medio","castaño ceniza medio","castaño dorado claro","rubio dorado oscuro","castaño rojizo claro","rubio trigo","rubio miel","castaño ceniza claro","rubio claro","rubio dorado","rubio claro","rubio fresa","rubio cobrizo claro","cobrizo claro","cobrizo medio","castaño cobre brillante","caoba","castaño cobre","cobrizo oscuro","vino oscuro","mezcla: rubio y ceniza","mezcla: rubio y cobre","mezcla: castaño y cobrizo","mezcla: vino y castaño oscuro"]) }] },
{ id: "NPCA6", titulo: "NPCA6: Largo y aspecto del pelo", seccion: "Rasgos físicos", pagina: 46,
  nota: "Hay 1 posibilidad entre 30 de que un varón sea calvo o se esté quedando calvo: tira 1d3 [1=completamente calvo, 2=parcialmente calvo, 3=pelo ralo / se le ve el cuero cabelludo].",
  partes: [
    { nombre: "Largo", clave: "m5", cols: ["Largo"], filas: [["1","rapado"],["2","por encima de las orejas"],["3","hasta la barbilla"],["4","hasta el cuello"],["5","largo"]] },
    { nombre: "Aspecto", clave: "d30", cols: ["Aspecto"], filas: [["1-5","liso"],["6-10","rizado"],["11-15","ondulado"],["16-20","espeso"],["21-25","alborotado"],["26-30","enmarañado"]] },
  ] },
{ id: "NPCA7", titulo: "NPCA7: Vello facial (solo varones, opcional)", seccion: "Rasgos físicos", pagina: 46,
  nota: "Posibilidad entre 30 de tener vello facial, a criterio del DM.",
  partes: [
    { nombre: "Tipo", clave: "u", cols: ["Tipo"], filas: nU(["bigote","perilla","barba van dyke","mosca (bajo el labio)","barba de collar","barba en el cuello","barba ahorquillada","barba completa","patillas","patillas de chuleta"]) },
    { nombre: "Cuidado", clave: "d", cols: ["Cuidado"], filas: nD(["descuidado (desaliñado)","pobre (de varios días o largo)","bueno (arreglado)"]) },
  ] },

// ───────────────────── Personalidad y conducta (p. 47) ─────────────────────
{ id: "NPCB1", titulo: "NPCB1: Motivación", seccion: "Personalidad y conducta", pagina: 47,
  nota: "Se puede ajustar según el resultado de NPCB2.",
  partes: [{ clave: "d30", cols: ["Motivación"], filas: n30(["huir del pasado","eludir un deber","eludir una responsabilidad","deber, en general","deber con un grupo","deber con un familiar","meta personal","meta por otro","gloria","codicia","honor","impresionar a alguien","conocimiento, en general","conocimiento concreto","huida (está huyendo)","psicópata","persecución (va tras algo o alguien)","redención","ganarse una reputación","proteger su reputación","rivalidad","buscar un objeto perdido","resolver un misterio o pregunta","enseñar / ser mentor","buscar emociones","defender el bien","implicación no deseada","venganza","vagabundo","ganarse un amor"]) }] },
{ id: "NPCB2", titulo: "NPCB2: Inspiración personal", seccion: "Personalidad y conducta", pagina: 47,
  nota: "Mentor: 2 de cada 3 veces el mentor ha muerto. Pariente lejano: tira 1d6 para el número de generaciones de distancia (2 = la generación de sus padres).",
  partes: [{ clave: "d30", cols: ["Inspiración"], filas: n30(["los logros de una figura clave","un reto superado (en el pasado)","un pacto o promesa","un suceso presenciado en la infancia","un suceso presenciado en la adolescencia","un suceso presenciado hace poco","el ejemplo de otros (en general)","un amigo o conocido","un gran líder","un mentor de la infancia","un mentor de la adolescencia","un mentor actual","escritos o creencias filosóficas","una profecía","un pariente lejano de su generación","un pariente lejano de una generación anterior","un pariente cercano de su generación","un pariente cercano de una generación anterior","escritos o creencias religiosas","sentido del destino","«señales» casuales (que siguen llegando)","historias de leyenda (en general)","historias de un héroe concreto","visiones simbólicas en la infancia","visiones simbólicas en la adolescencia","visiones simbólicas actuales","visiones de una deidad o espíritu en la infancia","visiones de una deidad o espíritu en la adolescencia","visiones de una deidad o espíritu actuales","visiones de su mentor (fallecido), actuales"]) }] },
{ id: "NPCB3", titulo: "NPCB3: Personalidad", seccion: "Personalidad y conducta", pagina: 47,
  partes: [{ clave: "d30", cols: ["Personalidad"], filas: n30(["ansioso","arrogante","austero","indiferente","fanfarrón","tranquilo","alegre","confuso","considerado","angustiado","efervescente","elocuente","enérgico","fantasioso","inquieto","sombrío","jovial","parlanchín","manso","variable","misterioso","educado","remilgado","relajado","serio","raro / afectado","suspicaz","antipático","ausente","retraído"]) }] },
{ id: "NPCB4", titulo: "NPCB4: Conducta peculiar", seccion: "Personalidad y conducta", pagina: 47,
  partes: [{ clave: "d30", cols: ["Conducta"], filas: n30(["alérgico a todo","claustrofóbico","torpe","dice siempre la verdad, compulsivamente","miedo a los pájaros","miedo a la sangre","miedo a los bichos","miedo a la oscuridad","miedo al fuego","miedo a la magia","miedo a las serpientes","miedo al agua","adicto al juego","avaricioso / codicioso","insomne","sabelotodo","sin empatía","cotilla","obsesivo-compulsivo","acaparador de trastos","paranoico","mentiroso patológico","pirómano","fanático religioso","tartamudo","suicida","supersticioso","adicto a alguna sustancia","soñador poco realista","se queda en blanco"]) }] },
{ id: "NPCB5", titulo: "NPCB5: Malos hábitos", seccion: "Personalidad y conducta", pagina: 47,
  nota: "Impar = leve; par = extremo.",
  partes: [{ clave: "d30", cols: ["Mal hábito"], filas: [
    ["1-2","malos modales"],["3-4","mal genio"],["5-6","prejuicios"],["7-8","cinismo"],["9-10","desconfianza"],["11-12","envidia"],
    ["13-14","culpabilizar a otros"],["15-16","ingratitud"],["17-18","insensibilidad"],["19-20","celos"],["21-22","manipulación"],
    ["23-24","negatividad"],["25-26","prejuicio contra un grupo (p. ej., los elfos)"],["27-28","orgullo"],["29-30","entrometimiento"]] }] },
{ id: "NPCB6", titulo: "NPCB6: Cargas", seccion: "Personalidad y conducta", pagina: 47,
  nota: "Impar = ocasional; par = constante.",
  partes: [{ clave: "d30", cols: ["Carga"], filas: [
    ["1-2","ansiedad"],["3-4","miedo, impotencia"],["5-6","miedo, al fracaso"],["7-8","culpa, en general"],["9-10","culpa, por una mala acción pasada"],
    ["11-12","culpa, por una promesa incumplida"],["13-14","desamor"],["15-16","pesadillas"],["17-18","paranoia"],["19-20","sensación de abandono"],
    ["21-22","sensación de aislamiento"],["23-24","desesperación"],["25-26","desapego"],["27-28","añoranza"],["29-30","sentirse inútil"]] }] },

// ───────────────────── Trasfondo (p. 48) ─────────────────────
{ id: "NPCC1", titulo: "NPCC1: Padre o madre", seccion: "Trasfondo", pagina: 48,
  partes: [{ clave: "d30", cols: ["Oficio de los padres"], filas: n30(["aventurero","artista / intérprete","panadero","bardo","domador de bestias","carpintero","zapatero","criminal","vagabundo","granjero","pescador","guardabosques","pastor","posadero","curtidor","cantero","minero","noble","campesino","alfarero","sacerdote","sabio / marinero","erudito","escriba","mercader","oficial del ejército","soldado","recaudador de impuestos","tejedor","ebanista"]) }] },
{ id: "NPCC2", titulo: "NPCC2: Más sobre la familia", seccion: "Trasfondo", pagina: 48,
  nota: "* Los padres de NPCC1 siguen valiendo, pero el personaje no los conoce. † Tira 1d3 [1=lo crió un tío o tía, 2=creció en un orfanato, 3=creció en la calle, a su aire].",
  partes: [{ clave: "d30", cols: ["Familia"], filas: n30([
    "no recuerda nada de su familia ni de su juventud*","viene de una familia enorme: tiene 15+1d15 hermanos","lo raptaron de niño y su familia pagó el rescate",
    "lo abandonaron en la puerta de sus padres, que lo criaron como propio","hijo ilegítimo de un rey; tiene 1d30 medio hermanos","lo crió su madre en el burdel donde trabajaba*",
    "huérfano de sus padres, lo criaron unos padrastros malvados","vendido como esclavo de niño, escapó y creció a su aire","a sus padres los mató (elige un monstruo)†",
    "toda su familia (salvo él) es ahora muerta viviente","a sus padres los mató un criminal†","toda la familia vive escondida, perseguida por venganza",
    "a sus padres los mató una secta religiosa†","se dice que toda la familia fue maldecida por un clérigo maligno de alto nivel","todos los demás de la familia pertenecen a una secta",
    "todos en la familia acaban volviéndose locos","sus padres eran pilares de su comunidad","sus padres eran estafadores conocidos",
    "sus padres eran en realidad espías (50 % de que él lo sepa)","a su madre la asesinaron por orden de un noble celoso","su padre era noble y perdió el título tras un «incidente»",
    "a su padre lo ejecutaron (con razón: su crimen fue atroz)","a su padre lo ejecutaron injustamente (era inocente)","un hermano fue entregado al nacer a un mago de alto nivel para saldar una deuda",
    "tiene un gemelo idéntico de la misma clase","tiene un gemelo idéntico de otra clase o profesión","gemelo del mismo sexo; el personaje vive a la sombra de su gemelo",
    "gemelo del mismo sexo; el gemelo vive a la sombra del personaje","mellizo de distinto sexo; el personaje vive a la sombra de su mellizo","mellizo de distinto sexo; el mellizo vive a la sombra del personaje"]) }] },
{ id: "NPCC3", titulo: "NPCC3: Vida personal", seccion: "Trasfondo", pagina: 48,
  partes: [{ clave: "d30", cols: ["Vida personal"], filas: n30(["pertenece a un culto secreto","ciego","rompió un gran voto","cuida de un familiar discapacitado","daltónico","sordo","tiene varios cónyuges","odia su vida","muy respetado","esconde un oscuro secreto","analfabeto","alguien lo acecha","conoce a muchos clérigos","conoce a muchos magos","conoce a muchos ladrones","lleva una vida secreta","le falta un ojo (parche)","le falta un dedo","le falta un miembro (brazo o pierna)","no recuerda su infancia","no puede usar un brazo","le debe un «favor» a alguien","humillado en público","mala reputación","buena reputación","con cicatrices","muy endeudado","habla muchos idiomas","tatuado / marcado","cojea"]) }] },
{ id: "NPCC4", titulo: "NPCC4: Excentricidades", seccion: "Trasfondo", pagina: 48,
  partes: [{ clave: "d30", cols: ["Excentricidad"], filas: n30(["ambidiestro","bocazas","parpadea mucho","llama a todos por un mote","cambia de deidad constantemente","vocabulario grosero","se viste del otro sexo","imita voces","hiperlaxo (articulaciones dobles)","juguetea con sus joyas","gesticula sin parar","tiene muchos animales","lascivo","murmura","narcoléptico","poca higiene","propenso a las migrañas","sin capacidad de atención","sin memoria a corto plazo","sin sentido de la orientación","reza antes de cada decisión","se felicita a sí mismo","habla en jerigonza","habla de sí mismo en tercera persona","habla en verso","habla sin saber de lo que habla","habla con objetos","habla con la boca llena","silba sin parar","bosteza mucho"]) }] },
{ id: "NPCC4T", titulo: "NPCC4: Talentos", seccion: "Trasfondo", pagina: 48,
  partes: [{ clave: "d30", cols: ["Talento"], filas: n30(["acupuntura","pintura corporal","burocracia","caligrafía","hacer trampas a las cartas","hacer sidra","disfraz","etiqueta y protocolo","arreglos florales","folclore","genealogía","bueno en los juegos","bueno con los acertijos","bueno con los perros","bueno con los caballos","heráldica","historia","sabe muchos chistes","escribir cartas","leer los labios","ornitología","papiroflexia","trucos de salón","leer el lenguaje corporal","técnicas de relajación","remar","técnicas sexuales","contar historias","entendido en tabaco","tallar madera"]) }] },

// ───────────────────── Idiomas (p. 49) ─────────────────────
{ id: "LNGA", titulo: "LNGA: Conjuntos de subtablas de idiomas", seccion: "Idiomas", pagina: 49,
  nota: "1) Elige una fila (un conjunto). 2) Tira 1d30. 3) Las decenas dicen qué columna (subtabla de LNGB). 4) Las unidades indican el idioma dentro de esa subtabla. † Sin subtabla: elige un idioma humano extranjero.",
  sinTirada: true,
  partes: [{ clave: "d30", cols: ["Conjunto", "01-10", "11-20", "21-30"], filas: [
    ["", "humanoide común","Humano†","Humanoide I","Humanoide II"],
    ["", "humanoide poco común","Humanoide III","Silvano","Gigante I"],
    ["", "zonas boscosas I","Humano†","Humanoide I","Silvano"],
    ["", "zonas boscosas II","Humano†","Silvano","Licántropo"],
    ["", "zonas costeras I","Humano†","Humanoide I","Acuático I"],
    ["", "zonas costeras II","Silvano","Acuático I","Acuático II"],
    ["", "zonas habitadas por gigantes","Humanoide II","Gigante I","Gigante II"],
    ["", "zonas con muertos vivientes","Humano†","Humanoide II","Licántropo"],
    ["", "clérigo","Humanoide I","Humanoide II","Quimera"],
    ["", "druida","Silvano","Acuático I","Quimera"],
    ["", "guerrero","Humanoide I","Humanoide II","Gigante I"],
    ["", "explorador","Humanoide I","Silvano","Gigante I"],
    ["", "paladín","Humano†","Humanoide I","Dragón"],
    ["", "mago","Humanoide I","Silvano","Dragón"],
    ["", "ilusionista","Humanoide I","Humanoide II","Humanoide III"],
    ["", "ladrón","Humano†","Humanoide I","Humanoide II"],
    ["", "asesino","Humano†","Humanoide II","Reptil"],
    ["", "humanoides que usan magia","Silvano","Dragón","Raro"],
    ["", "criaturas que usan magia","Quimera","Dragón","Raro"],
    ["", "sabio","Quimera","Dragón","Raro"],
    ["", "tabernero / mercader","Humano†","Humanoide I","Humanoide II"],
    ["", "estraperlista","Humano†","Humanoide II","Gigante I"],
    ["", "dragón","Reptil","Quimera","Raro"],
  ] }] },
{ id: "Humanoide I", titulo: "LNGB: Humanoide I", seccion: "Idiomas", pagina: 49, dado: 10,
  partes: [{ clave: "u", cols: ["Idioma"], filas: nU(["enano","enano","gnomo","gnomo","elfo","elfo","mediano","mediano","trasgo","kóbold"]) }] },
{ id: "Humanoide II", titulo: "LNGB: Humanoide II", seccion: "Idiomas", pagina: 49, dado: 10,
  partes: [{ clave: "u", cols: ["Idioma"], filas: nU(["osgo","trasgo","gnoll","hobgoblin","hobgoblin","kóbold","kóbold","ogro","orco","orco"]) }] },
{ id: "Humanoide III", titulo: "LNGB: Humanoide III", seccion: "Idiomas", pagina: 49, dado: 10,
  partes: [{ clave: "u", cols: ["Idioma"], filas: nU(["enano","elfo","elfo acuático","elfo oscuro (drow)","elfo gris","elfo silvano","gnomo de las profundidades","leprechaun","pixie","sprite"]) }] },
{ id: "Gigante I", titulo: "LNGB: Gigante I", seccion: "Idiomas", pagina: 49, dado: 10,
  partes: [{ clave: "u", cols: ["Idioma"], filas: nU(["cíclope","ettin","gigante de las colinas","gigante de piedra","minotauro","ogro","ogro","ogro mago","titán","trol"]) }] },
{ id: "Gigante II", titulo: "LNGB: Gigante II", seccion: "Idiomas", pagina: 49, dado: 10,
  partes: [{ clave: "u", cols: ["Idioma"], filas: nU(["gigante de las nubes","gigante de las colinas","gigante de las colinas","gigante de fuego","gigante de la niebla","gigante de escarcha","gigante de las montañas","gigante de piedra","gigante de piedra","gigante de las tormentas"]) }] },
{ id: "Silvano", titulo: "LNGB: Silvano", seccion: "Idiomas", pagina: 49, dado: 10,
  partes: [{ clave: "u", cols: ["Idioma"], filas: nU(["brownie","centauro","élfico silvano","dríade","nixie","ninfa","pixie","sátiro","sprite","silfo"]) }] },
{ id: "Profundidades", titulo: "LNGB: Moradores de las profundidades", seccion: "Idiomas", pagina: 49, dado: 10,
  partes: [{ clave: "u", cols: ["Idioma"], filas: nU(["enano","enano","elfo oscuro (drow)","drow «silencioso» (signos)","gnomo","gnomo","gnomo de las profundidades","hombre-pez","lengua comercial subterránea","lengua comercial subterránea"]) }] },
{ id: "Acuático I", titulo: "LNGB: Acuático I", seccion: "Idiomas", pagina: 49, dado: 10,
  partes: [{ clave: "u", cols: ["Idioma"], filas: nU(["elfo acuático","elfo acuático","locathah","sirénido","sirénido","nixie","nixie","ninfa","sahuagin","tritón"]) }] },
{ id: "Acuático II", titulo: "LNGB: Acuático II", seccion: "Idiomas", pagina: 49, dado: 10,
  nota: "Koalinth = hobgoblins acuáticos. Kopoacinth = gárgolas acuáticas.",
  partes: [{ clave: "u", cols: ["Idioma"], filas: nU(["hombre-cangrejo","hipocampo","koalinth","kopoacinth","ixitxachitl","locathah","hombre-pez (KT)","morkoth","naga acuática","sahuagin"]) }] },
{ id: "Quimera", titulo: "LNGB: Quimera", seccion: "Idiomas", pagina: 49, dado: 10,
  partes: [{ clave: "u", cols: ["Idioma"], filas: nU(["quimera","arpía","lamia","lammasu","mantícora","medusa","peritón","shedu","esfinge (andro- / gino-)","criosfinge"]) }] },
{ id: "Licántropo", titulo: "LNGB: Licántropo", seccion: "Idiomas", pagina: 49, dado: 10,
  partes: [{ clave: "u", cols: ["Idioma"], filas: nU(["cerdo diabólico","hombre chacal","hombre oso","hombre jabalí","hombre jabalí","hombre felino (gran felino)","hombre rata","hombre dientes de sable","hombre tigre","hombre lobo"]) }] },
{ id: "Dragón", titulo: "LNGB: Dragón", seccion: "Idiomas", pagina: 49, dado: 10,
  partes: [{ clave: "u", cols: ["Idioma"], filas: nU(["dragón negro","dragón azul","dragón de latón","dragón de bronce","dragón de cobre","dragón de oro","dragón verde","dragón rojo","dragón de plata","dragón blanco"]) }] },
{ id: "Reptil", titulo: "LNGB: Reptil", seccion: "Idiomas", pagina: 49, dado: 10,
  partes: [{ clave: "u", cols: ["Idioma"], filas: nU(["tortuga dragón","gárgola","hombre lagarto","hombre lagarto","hombre lagarto","naga guardiana","naga espiritual","naga acuática","troglodita","guiverno"]) }] },
{ id: "Raro", titulo: "LNGB: Raro", seccion: "Idiomas", pagina: 49, dado: 10,
  partes: [{ clave: "u", cols: ["Idioma"], filas: nU(["coloso de cobre","djinni","tirano ocular (BH)","ki-rin","mímico","desollador mental","otyugh","salamandra","ent","xorn"]) }] },
{ id: "Alineamiento", titulo: "LNGB: Alineamiento", seccion: "Idiomas", pagina: 49, dado: 10,
  nota: "Si el idioma resultante coincide con el alineamiento del personaje, usa el inverso. Si ambos son neutral auténtico, cuenta como legal bueno y caótico maligno (2 idiomas).",
  partes: [{ clave: "u", cols: ["Idioma"], filas: nU(["legal bueno","legal neutral","legal maligno","neutral bueno","neutral auténtico","neutral auténtico","neutral maligno","caótico bueno","caótico neutral","caótico maligno"]) }] },
];
