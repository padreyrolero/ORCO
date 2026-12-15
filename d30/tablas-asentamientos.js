// Fase 2: asentamientos y tabernas (d30 Sandbox Companion, pp. 18 y 30-37; OGL 1.0a). Uso privado.

SECCIONES.push("Asentamientos", "Encuentros en asentamientos", "Guardias y patrullas", "Tiendas", "Tabernas");

const RELLENO = "(sin resultado en el libro: repite la tirada)";
// Completa los huecos de una tabla de rangos con RELLENO
function conHuecos(filas, ncols) {
  const cubierto = new Array(31).fill(false);
  for (const f of filas) { const [a, b] = f[0].split("-").map(Number); for (let i = a; i <= (b || a); i++) cubierto[i] = true; }
  const out = filas.slice();
  for (let i = 1; i <= 30; i++) if (!cubierto[i]) out.push([String(i)].concat(new Array(ncols).fill(RELLENO)));
  return out.sort((x, y) => Number(x[0].split("-")[0]) - Number(y[0].split("-")[0]));
}

// Proveedores por tamaño de asentamiento (p. 34). 21 valores = 7 tipos × 3 tramos de población.
const TIPOS_ASENT = [
  { id: "aldehuela", nombre: "aldehuela (thorp)", pob: (t) => 5 + t, formula: "5 + 1d30" },
  { id: "caserio", nombre: "caserío (hamlet)", pob: (t) => 30 + t, formula: "30 + 1d30" },
  { id: "aldea", nombre: "aldea (village)", pob: (t) => (5 + t) * 5, formula: "(5 + 1d30) × 5" },
  { id: "pueblo", nombre: "pueblo pequeño (small town)", pob: (t) => (2 + t) * 60, formula: "(2 + 1d30) × 60" },
  { id: "villa", nombre: "pueblo grande (large town)", pob: (t) => (20 + t) * 100, formula: "(20 + 1d30) × 100" },
  { id: "ciudad", nombre: "ciudad pequeña (small city)", pob: (t) => 5000 + t * 200, formula: "5.000 + 1d30 × 200" },
  { id: "urbe", nombre: "ciudad grande (large city)", pob: (t) => 10000 + t * 400, formula: "10.000 + 1d30 × 400" },
];
const PROVEEDORES = [
  ["alquimista", "1/3 1/3 1/2 1/2 1 3 1/10 1/6 1 1/10 1/6 1 10 15 (1) (5) (10) (15) [1-2] [1-3] [2-3]"],
  ["armero (armaduras)", "1/3 1/2 1 1/2 1 3 4 5 6 7 8 9 15 20 (10) (20) [1-3] [2-3] [3-4] [3-5] [3-6]"],
  ["carpintero de ribera (barcas)††", "1 2 3 5 7 9 9 11 13 15 18 21 24 27 (5) (15) (25) [2-3] [2-3] [2-5] [3-6]"],
  ["flechero", "1/3 1/2 1 1/2 1 2 3 6 9 9 12 15 20 25 (10) (15) (20) (25) [1-2] [1-3] [2-5]"],
  ["sanación", "1/3 1/2 1 1/2 1 2 3 6 9 9 12 15 20 25 (10) (15) (20) (25) [1-2] [3-5] [4-6]"],
  ["caballos", "1/3 1/2 1 1/2 1 2 5 10 15 27 28 29 (15) [1-2] [1-3] [1-3] [2-3] [3-5] [3-6] [4-6] [4-7]"],
  ["posada", "1 2 5 5 10 15 21 27 (3) (5) (10) (15) (20) (27) [1-2] [1-3] [2-4] [3-5] [3-5] [3-6] [7-10]"],
  ["marroquinería (cuero)", "1/3 1/2 1 1/2 1 2 5 10 15 (3) (8) (13) (21) (25) (28) (29) [2-3] [2-3] [2-3] [3-4] [4-6]"],
  ["suministros mágicos", "1/3 1/3 1/2 1/2 1 2 1/10 1/6 1 1/10 1/6 1 10 25 (10) (15) (25) [2-3] [2-3] [2-5] [3-6]"],
  ["objetos mágicos", "1/3 1/2 1 1/2 1 2 3 6 9 10 15 20 20 25 (10) [1-2] [1-2] [2-3] [2-3] [3-4] [4-6]"],
  ["pociones", "1/3 1/2 1 1/2 1 2 3 6 9 10 15 20 20 25 (10) [1-2] [1-2] [2-3] [2-3] [3-4] [4-6]"],
  ["provisiones", "2 5 10 10 15 25 (5) (15) (25) [2-3] [2-3] [2-4] [2-4] [3-5] [4-5] [3-5] [4-6] [4-6] [5-6] [6-8] [8-10]"],
  ["objetos de reventa (segunda mano)", "1 2 3 3 6 9 10 15 25 (5) (15) (25) [2-3] [2-3] [2-4] [2-4] [3-5] [4-5] [3-5] [4-6] [4-6]"],
  ["escriba", "1/3 1/3 1/3 1/3 1/2 1 3 6 9 10 15 20 20 25 (10) (15) (25) [2-3] [2-3] [2-5] [3-6]"],
  ["sabio", "1/3 1/3 1/3 1/3 1/2 1 3 6 9 10 15 20 20 25 (10) (15) (25) [2-3] [2-3] [2-5] [3-6]"],
  ["herrería (general)", "1/2 1 3 5 10 15 21 27 (3) (5) (10) (15) (20) (27) [1-2] [1-3] [2-4] [3-5] [3-5] [3-6] [7-10]"],
  ["sastre", "1/3 1/2 1 3 6 9 10 15 25 (5) (15) (25) [1-2] [1-2] [1-3] [2-3] [2-5] [3-5] [3-5] [4-6] [4-6]"],
  ["herramientas", "1 3 10 15 20 25 (5) (15) (25) [2-3] [2-3] [2-4] [2-4] [3-5] [4-5] [3-5] [4-6] [4-6] [5-6] [6-8] [8-10]"],
  ["armas", "1/3 1/2 1 1 2 3 5 10 15 (3) (8) (13) (21) (25) (28) [2-3] [2-4] [3-5] [3-6] [4-6] [4-7]"],
].map(([n, v]) => [n, v.split(" ")]);

// Nombres de taberna (p. 36). Adjetivos: "m|f" (o una sola forma si no cambia), "#Número" (número + plural)
// o "+frase" (va detrás del nombre). Sustantivos: "palabra|género|plural"; género "fa" = femenino con «el».
const TAB_ADJ = {
  TNG2a: ["solitario|solitaria","aislado|aislada","#Dos","#Tres","#Cuatro","#Cinco","#Siete","#Nueve","#Diez","#Doce",
    "+del Rey","+de la Reina","noble","real","+de Latón","+de Bronce","+de Cobre","dorado|dorada","+de Platino","plateado|plateada",
    "negro|negra","azul","carmesí","gris","verde","púrpura","rosado|rosada","escarlata","blanco|blanca","amarillo|amarilla"],
  TNG2b: ["furioso|furiosa","ladrador|ladradora","picarón|picarona","eructante","amargado|amargada","llorón|llorona","alegre","cascarrabias",
    "danzarín|danzarina","borracho|borracha","caído|caída","amistoso|amistosa","feliz","hambriento|hambrienta","jovial","risueño|risueña",
    "lascivo|lasciva","abandonado|abandonada","fisgón|fisgona","orgulloso|orgullosa","callado|callada","delirante","salado|salada",
    "chillón|chillona","dormido|dormida","gruñón|gruñona","famélico|famélica","cansado|cansada","pícaro|pícara","fervoroso|fervorosa"],
  TNG2c: ["brillante","ciego|ciega","sangriento|sangrienta","audaz","saltarín|saltarina","atareado|atareada","ajedrezado|ajedrezada",
    "oscuro|oscura","sucio|sucia","polvoriento|polvorienta","volador|voladora","ardiente","mugriento|mugrienta","llameante",
    "helado|helada","peludo|peluda","humilde","ocioso|ociosa","pálido|pálida","radiante","oxidado|oxidada","viejo|vieja",
    "pulido|pulida","reluciente","resbaladizo|resbaladiza","humeante","apestoso|apestosa","+de Piedra","rayado|rayada","joven"],
};
const TAB_SUS = {
  TNG3a: ["acólito|m|acólitos","ángel|m|ángeles","arquero|m|arqueros","soltero|m|solteros","bardo|m|bardos","barón|m|barones",
    "mendigo|m|mendigos","obispo|m|obispos","bandolero|m|bandoleros","bucanero|m|bucaneros","ladrón|m|ladrones","capitán|m|capitanes",
    "cardenal|m|cardenales","galán|m|galanes","derviche|m|derviches","duque|m|duques","conde|m|condes","encantador|m|encantadores",
    "lacayo|m|lacayos","fraile|m|frailes","guardia|m|guardias","bufón|m|bufones","juez|m|jueces","héroe|m|héroes","jinete|m|jinetes",
    "rey|m|reyes","bribón|m|bribones","caballero|m|caballeros","lancero|m|lanceros","señor|m|señores"],
  TNG3b: ["mago|m|magos","prestidigitador|m|prestidigitadores","doncella|f|doncellas","mercader|m|mercaderes","señora|f|señoras",
    "monje|m|monjes","nómada|m|nómadas","monja|f|monjas","paladín|m|paladines","pirata|m|piratas","sacerdote|m|sacerdotes",
    "príncipe|m|príncipes","princesa|f|princesas","reina|f|reinas","salteador|m|salteadores","explorador|m|exploradores",
    "tahúr|m|tahúres","alguacil|m|alguaciles","taumaturgo|m|taumaturgos","espadachín|m|espadachines","ratero|m|rateros",
    "viajero|m|viajeros","embaucador|m|embaucadores","vagabundo|m|vagabundos","veterano|m|veteranos","vicario|m|vicarios",
    "virgen|f|vírgenes","caminante|m|caminantes","brujo|m|brujos","hechicero|m|hechiceros"],
  TNG3c: ["tejón|m|tejones","oso|m|osos","castor|m|castores","jabalí|m|jabalíes","gallo|m|gallos","perro|m|perros","águila|fa|águilas",
    "zorro|m|zorros","rana|f|ranas","sabueso|m|sabuesos","caballo|m|caballos","chacal|m|chacales","cordero|m|corderos",
    "leopardo|m|leopardos","león|m|leones","lagarto|m|lagartos","mono|m|monos","avestruz|m|avestruces","pavo real|m|pavos reales",
    "cerdo|m|cerdos","puercoespín|m|puercoespines","salamandra|f|salamandras","serpiente|f|serpientes","araña|f|arañas",
    "cisne|m|cisnes","tigre|m|tigres","sapo|m|sapos","comadreja|f|comadrejas","lobo|m|lobos","glotón|m|glotones"],
  TNG3d: ["basilisco|m|basiliscos","duende|m|duendes","centauro|m|centauros","cocatriz|f|cocatrices","cíclope|m|cíclopes",
    "dragón|m|dragones","enano|m|enanos","elfo|m|elfos","gárgola|f|gárgolas","fantasma|m|fantasmas","gigante|m|gigantes",
    "gnomo|m|gnomos","trasgo|m|trasgos","gorgona|f|gorgonas","grifo|m|grifos","mediano|m|medianos","arpía|fa|arpías",
    "hipogrifo|m|hipogrifos","hidra|f|hidras","kóbold|m|kóbolds","leprechaun|m|leprechauns","minotauro|m|minotauros",
    "ogro|m|ogros","orco|m|orcos","hada|fa|hadas","sátiro|m|sátiros","esfinge|f|esfinges","duendecillo|m|duendecillos",
    "trol|m|troles","unicornio|m|unicornios"],
  TNG3e: ["flecha|f|flechas","hacha|fa|hachas","arco|m|arcos","rodela|f|rodelas","catapulta|f|catapultas","garrote|m|garrotes",
    "ballesta|f|ballestas","daga|f|dagas","dardo|m|dardos","mangual|m|manguales","guantelete|m|guanteletes","alabarda|f|alabardas",
    "martillo|m|martillos","yelmo|m|yelmos","empuñadura|f|empuñaduras","jabalina|f|jabalinas","lanza|f|lanzas","maza|f|mazas",
    "pico|m|picos","pica|f|picas","hacha de armas|fa|hachas de armas","estoque|m|estoques","sable|m|sables","vaina|f|vainas",
    "guadaña|f|guadañas","funda|f|fundas","escudo|m|escudos","hoz|f|hoces","venablo|m|venablos","espada|f|espadas"],
  TNG3f: ["barril|m|barriles","puente|m|puentes","cubo|m|cubos","arbusto|m|arbustos","castillo|m|castillos","caldero|m|calderos",
    "corona|f|coronas","ciudadela|f|ciudadelas","copa|f|copas","jarra|f|jarras","campo|m|campos","jardín|m|jardines",
    "puerta|f|puertas","mano|f|manos","llave|f|llaves","hoja|f|hojas","jarro|m|jarros","plato|m|platos","despensa|f|despensas",
    "zarpa|f|zarpas","bolsa|f|bolsas","rosa|f|rosas","cetro|m|cetros","pergamino|m|pergaminos","calavera|f|calaveras",
    "báculo|m|báculos","estrella|f|estrellas","árbol|m|árboles","rueda|f|ruedas","molino|m|molinos"],
};
const TNG1 = ["2a/3a","2a/3b","2a/3c","2a/3d","2a/3e","2a/3f","2b/3a","2b/3b","2b/3c","2b/3d","2b/3e","2b/3f",
  "2c/3a","2c/3b","2c/3c","2c/3d","2c/3e","2c/3f","3a+3a","3a+3b","3b+3b","3c+3c","3c+3d","3d+3d","3e+3e","3e+3f","3c+3e",
  "3a's 3e","3b's 3e","3b's 3f"];

const g30 = (lista) => lista.map((v, i) => [String(i + 1), v]);
const verSus = (l) => l.map((s, i) => [String(i + 1), s.split("|")[0]]);
const verAdj = (l) => l.map((s, i) => [String(i + 1), s.startsWith("#") ? s.slice(1) : s.startsWith("+") ? s.slice(1) : s.split("|")[0]]);
const traducirPatrulla = (s) => s.replace(/MU:/g, "M").replace(/F:/g, "G").replace(/C:/g, "C").replace(/(\d+)m/g, "$1 merc.").replace(/(\d+)x/g, "$1×").replace(/\//g, " / ").replace(/\+/g, "+ ");

TABLAS.push(
// ───────── Asentamientos (p. 18 y 30) ─────────
{ id: "IPD", titulo: "IPD: Habitación según densidad de población", seccion: "Asentamientos", pagina: 18,
  nota: "Para cada subhexágono: tira primero 1d3; con 2-3 la zona está deshabitada; con 1 puede estar habitada: tira 1d30 en la columna que mejor encaje con la densidad. Casa aislada: nº de habitantes = 1d30 ÷ 2 (redondeando hacia arriba). Asentamientos: tira el tamaño en la tabla de proveedores (p. 34).",
  partes: [
    { nombre: "Densa", clave: "d30", cols: ["Tipo"], filas: conHuecos([["1-4","casa aislada"],["5-7","aldehuela"],["8-10","caserío"],["11-12","aldea"],["13-14","pueblo pequeño"],["15","pueblo grande"],["16","ciudad pequeña"],["17-19","ciudad grande"],["20-22","castillo / torreón / fortaleza"],["25-27","templo"],["28-29","ruinas"],["30","especial (STT o STP)"]], 1) },
    { nombre: "Dispersa", clave: "d30", cols: ["Tipo"], filas: [["1-5","deshabitada"],["6-12","casa aislada"],["13-15","aldehuela"],["16-18","caserío"],["19-20","aldea"],["21-22","pueblo pequeño"],["23","pueblo grande"],["24","ciudad pequeña"],["25-26","castillo / torreón / fortaleza"],["27-28","templo"],["29","ruinas"],["30","especial (STT o STP)"]] },
    { nombre: "Frontera", clave: "d30", cols: ["Tipo"], filas: [["1-10","deshabitada"],["11-13","casa aislada"],["14-16","aldehuela"],["17-18","caserío"],["19-20","aldea"],["21-22","pueblo pequeño"],["23","pueblo grande"],["24","castillo / torreón / fortaleza"],["25","templo"],["26-29","ruinas"],["30","especial (STT o STP)"]] },
    { nombre: "Poco poblada", clave: "d30", cols: ["Tipo"], filas: [["1-13","deshabitada"],["14-19","casa aislada"],["20-21","aldehuela"],["22-23","caserío"],["24-25","aldea"],["26","pueblo pequeño"],["27-29","ruinas"],["30","especial (STT o STP)"]] },
    { nombre: "Desolada", clave: "d30", cols: ["Tipo"], filas: [["1-23","deshabitada"],["24-25","casa aislada"],["26","aldehuela"],["27","caserío"],["28-30","ruinas"]] },
  ] },
{ id: "STT", titulo: "STT: Habitación especial según el terreno", seccion: "Asentamientos", pagina: 18, sinTirada: true,
  partes: [{ clave: "d30", cols: ["Terreno", "Tipo especial"], filas: [["","colinas","puesto militar"],["","montañas","mina"],["","bosque","campamento maderero"],["","llanuras","campamento nómada"],["","pantano","deshabitado"],["","desierto","campamento nómada"],["","agua / costa","barco o bote fondeado"]] }] },
{ id: "STP", titulo: "STP: Habitación especial según la densidad", seccion: "Asentamientos", pagina: 18,
  nota: "Templo santuario inactivo: con 1-2 en 1d3.",
  partes: [
    { nombre: "Densa", clave: "d30", cols: ["Tipo"], filas: [["1-4","casa solariega"],["5-7","casa larga de campesinos"],["8-10","orfanato"],["11-13","aldea de comerciantes"],["14-15","molino"],["16-18","cuartel"],["19-21","iglesia"],["22-24","sala capitular"],["25-27","casa de baños"],["28-29","cervecería / taberna / posada"],["30","—"]].map((f) => f[0] === "30" ? ["30", RELLENO] : f) },
    { nombre: "Dispersa", clave: "d30", cols: ["Tipo"], filas: conHuecos([["1-4","casa solariega"],["5-7","granja"],["8-10","campamento de temporeros"],["11-13","molino"],["14-15","edificio militar"],["17","priorato"],["18","convento de monjas"],["19-20","casa de baños"],["21-30","posada"]], 1).map((f) => f[0] === "16" ? ["16", "abadía"] : f) },
    { nombre: "Frontera", clave: "d30", cols: ["Tipo"], filas: [["1-3","casa solariega"],["4-11","puesto comercial"],["12-16","puesto militar"],["17-18","campamento militar"],["19-20","campamento de trabajo"],["21","abadía"],["22","priorato"],["23","convento de monjas"],["24-26","ermita"],["27-30","campamento nómada"]] },
    { nombre: "Poco poblada", clave: "d30", cols: ["Tipo"], filas: [["1","ermitaño"],["2-6","puesto comercial"],["7-12","puesto militar"],["13-15","campamento militar"],["16-17","campamento de trabajo"],["18-19","prisión"],["20-22","ermita"],["23-25","campamento nómada"],["26-29","monasterio"],["30","repite en «Desolada»"]] },
    { nombre: "Desolada", clave: "d30", cols: ["Tipo"], filas: conHuecos([["1-6","torre abandonada u olvidada"],["7-11","castillo o fortaleza abandonados u olvidados"],["12-13","templo abandonado u olvidado"],["14","pueblo abandonado u olvidado"],["16-17","ciudad abandonada u olvidada"],["18","ciudad hundida (medio enterrada)"],["19","ciudad perdida (bajo tierra)"],["20-22","santuario [1=inactivo, 2=inactivo, 3=activo]"],["23-29","ermitaño"],["30","monasterio"]], 1) },
  ] },
{ id: "SBG1", titulo: "SBG1: Gobierno", seccion: "Asentamientos", pagina: 30,
  partes: [{ clave: "d30", cols: ["Tipo", "Gobierna…"], filas: n30([
    ["anarquía","nadie (sociedad sin ley)"],["argentocracia","el dinero (todo se decide por prudencia financiera)"],["aristarquía","los mejores (p. ej., mediante certamen)"],
    ["aristocracia","la nobleza"],["autocracia","un individuo con poder absoluto (p. ej., emperador o dictador)"],["criptarquía","un poder secreto"],
    ["democracia","el pueblo"],["demonocracia","demonios (o sus representantes)"],["eclesiarquía","los clérigos"],
    ["etnocracia","una raza concreta (entre varias)"],["gerontocracia","los ciudadanos de más edad"],["ginecocracia","las mujeres"],
    ["heroarquía","los héroes"],["heterarquía","un gobernante extranjero"],["matriarcado","las mujeres de más edad"],
    ["militocracia","los militares"],["monarquía","un individuo, normalmente hereditario (p. ej., rey o reina)"],["oligarquía","unos pocos, normalmente iguales (tira 1d30 para saber cuántos)"],
    ["patriarcado","los varones de más edad"],["pedantocracia","eruditos estrictos y apegados a las normas"],["pedocracia","sabios, doctos y eruditos"],
    ["falocracia","los hombres"],["plutocracia","los ricos"],["profetocracia","un profeta"],
    ["quangocracia","organizaciones semiautónomas no gubernamentales"],["estatocracia","solo el Estado, sin influencia eclesiástica"],["tearquía","un dios o dioses (o sus representantes)"],
    ["teocracia","los sacerdotes o la ley religiosa"],["triteocracia","tres dioses (o sus representantes)"],["xenocracia","un cuerpo de extranjeros"]]) }] },
{ id: "SBG2", titulo: "SBG2: Reacción ante los forasteros", seccion: "Asentamientos", pagina: 30,
  partes: [{ clave: "d30", cols: ["Los forasteros les producen…"], filas: n30(["aceptación","irritación","diversión","fastidio","inquietud","apatía","aburrimiento","curiosidad","cinismo","furia","fascinación","envidia","entusiasmo","frustración","mal humor","admiración","indiferencia","rabia","molestia","melancolía","calma","cabreo","instinto depredador","rechazo","desasosiego","compasión","hartazgo","incomodidad","desdén","rarezas (se comportan de forma extraña)"]) }] },
{ id: "SBG3", titulo: "SBG3: Situación económica", seccion: "Asentamientos", pagina: 30,
  nota: "† Precios relativos a la situación (p. ej., «bajos» en una economía inflacionaria equivalen a «desorbitados» en una en auge). * Tira 1d30 cada día: con 1 la economía se hunde. ** Tira 1d3 cada día en la columna de decenas para los precios de ese día.",
  partes: [
    { nombre: "Perspectiva", clave: "u", cols: ["Perspectiva"], filas: nU(["en auge","optimista","deprimida","condenada*","en expansión","inflacionaria","recalentada (crece demasiado deprisa)","en recesión","descontrolada / fluctuante**","débil"]) },
    { nombre: "Precios e impuestos†", clave: "d", cols: ["Precios e impuestos"], filas: nD(["bajos","normales","desorbitados"]) },
  ] },
{ id: "SBG4", titulo: "SBG4: Problemas del asentamiento", seccion: "Asentamientos", pagina: 30,
  nota: "* 1 de cada 3 veces hay además problemas de mendicidad. ** 2 de cada 3 veces va acompañado de enfermedad (tira otro 1d3 para el grado). † 2 de cada 3 veces el incendio o la enfermedad se extenderán.",
  partes: [
    { nombre: "Tipo", clave: "u", cols: ["Problema"], filas: nU(["mendicidad / vagabundeo","borrachos*","corrupción","enfermedad","rencillas entre familias","incendios","prostitución","robos (carteristas)","disturbios (en general)","basuras**"]) },
    { nombre: "Grado", clave: "d", cols: ["Grado"], filas: nD(["leve / contenido†","moderado / extendido†","grave / generalizado"]) },
  ] },
{ id: "SBG5", titulo: "SBG5: Amenazas cercanas", seccion: "Asentamientos", pagina: 30,
  nota: "* Tira 1d3 para el origen [1=errantes, 2=un liche, 3=un vampiro].",
  partes: [{ clave: "d30", cols: ["Amenaza"], filas: n30(["bandidos (ladrones)","bárbaros (una horda)","escarabajos gigantes","osgos","quimera","clérigos (malignos)","dragón","elfos (malignos)","ettin","gárgolas","necrófagos [1=errantes, 2=de un liche, 3=de un vampiro]","gigante(s)","gnolls","trasgos","arpía(s)","hobgoblins","kóbolds","hombres lagarto","mago (hostil)","mantícora","ogro(s)","ogro mago","pterodáctilo","roc","esqueletos [1=errantes, 2=de un liche, 3=de un vampiro]","trogloditas","troles","bruja","lobos","zombis [1=errantes, 2=de un liche, 3=de un vampiro]"]) }] },
{ id: "PROV", titulo: "Proveedores por tamaño de asentamiento", seccion: "Asentamientos", pagina: 34, sinTirada: true,
  nota: "Tramo: pequeño / mediano / grande según la tirada de población (1-10 / 11-20 / 21-30). «#» = posibilidad entre 30 de tener ese proveedor. «1/#» = fracción de posibilidad (1/2 = 1 entre 60: si sale 1 en 1d30, otra tirada de 1-15 lo confirma; 1/3 = 1 entre 90: 1-10 en la segunda). «(#)» = tiene al menos uno, y # posibilidades entre 30 de un segundo. «[a-b]» = tiene entre a y b. †† Supone que hay agua cerca; si no, a criterio del DM. Para más comerciantes y servicios, usa las tablas de oficios (p. 42). El generador «Asentamiento» hace todas estas tiradas por ti.",
  partes: [{ clave: "d30", cols: ["Proveedor"].concat(TIPOS_ASENT.flatMap((t) => [`${t.nombre.split(" (")[0]} P`, "M", "G"])), filas: PROVEEDORES.map(([n, v]) => ["", n, ...v]) }] },

// ───────── Encuentros en asentamientos (p. 31) ─────────
{ id: "SEUA", titulo: "SEUA: Ataques no provocados contra los PJ", seccion: "Encuentros en asentamientos", pagina: 31,
  partes: [{ clave: "d30", cols: ["Tipo / objetivo", "Motivo"], filas: n30([
    ["captura","intercambio (de prisioneros)"],["captura","rescate"],["captura","reclutamiento forzoso (esclavitud)"],["captura","sacrificio"],["captura","venderlos como esclavos"],
    ["intolerancia","alineamiento"],["intolerancia","clase (de personaje)"],["intolerancia","clase social"],["intolerancia","pertenencia a un grupo (clan, religión, etc.)"],["intolerancia","raza"],
    ["malevolencia","no le gusta el aspecto del PJ"],["malevolencia","agresivo en general"],["malevolencia","los PJ le estorban"],["malevolencia","el PJ le recuerda a alguien"],["malevolencia","venganza / rencor"],
    ["trastorno mental","locura permanente"],["trastorno mental","locura temporal"],["trastorno mental","magia (p. ej., hechizado)"],["trastorno mental","bajo los efectos del alcohol"],["trastorno mental","bajo los efectos de otra cosa (setas, toxinas, etc.)"],
    ["malentendido","cree que interfieren en sus planes"],["malentendido","los confunde con alguien que le hizo daño"],["malentendido","los confunde con un criminal buscado"],["malentendido","se siente ofendido"],["malentendido","cree que los PJ traman algo turbio"],
    ["robo","adicto [1=a alguna droga, 2=al juego]"],["robo","delito de oportunidad"],["robo","debe dinero a un prestamista"],["robo","ladrón profesional"],["robo","víctima de las circunstancias (necesita dinero)"]]) }] },
{ id: "SEAE", titulo: "SEAE: Encuentros molestos", seccion: "Encuentros en asentamientos", pagina: 31,
  partes: [
    { nombre: "Tipo", clave: "u", cols: ["Tipo"], filas: nU(["mendigo","bufón","borracho","reclutador militar","buhonero / vendedor","político / peticionario","prostituta","peticionario religioso","reclutador religioso","artista callejero"]) },
    { nombre: "Grado", clave: "d", cols: ["Grado"], filas: nD(["amable / tímido","presuntuoso / insistente","insoportable / inflexible"]) },
  ] },
{ id: "SEPC", titulo: "SEPC: Proposiciones para cometer un delito (por encargo)", seccion: "Encuentros en asentamientos", pagina: 31,
  nota: "Objetivo del delito: tira 1d6 en la tabla siguiente.",
  partes: [
    { nombre: "Proposición", clave: "u", cols: ["Proposición"], filas: nU(["amenazar a alguien","mutilar a alguien","matar a alguien","herir a un familiar de alguien (como aviso o amenaza)","matar a un familiar de alguien (como aviso o amenaza)","secuestrar a alguien","destruir una casa","destruir un negocio","destruir una propiedad","robar una propiedad"]) },
    { nombre: "La oferta es…", clave: "d", cols: ["La oferta es…"], filas: nD(["sincera","una broma (una trampa sin malicia)","una trampa (de la ley)"]) },
  ] },
{ id: "SEPC-OBJ", titulo: "SEPC: Objetivo del delito", seccion: "Encuentros en asentamientos", pagina: 31, dado: 6,
  partes: [{ clave: "d30", cols: ["Objetivo"], filas: n30(["un noble","un funcionario de la ciudad","un mercader","un clérigo","un ciudadano","un campesino"]).slice(0, 6) }] },
{ id: "SECE", titulo: "SECE: Celebraciones y acontecimientos", seccion: "Encuentros en asentamientos", pagina: 31,
  partes: [{ clave: "d30", cols: ["Celebración"], filas: n30(["juegos populares","juegos de caza","juegos: torneo (de caballeros)","juegos juveniles","político: censo","político: homenaje a un antiguo líder","político: fiesta de los fundadores","político: nacimiento del líder o gobernante","político: fiesta del líder o gobernante","político: conmemoración (solemne)","político: homenaje a los veteranos","político: aniversario de una victoria","político: visita de dignatarios","popular: fiesta de los niños","popular: homenaje a los patronos o padres","popular: homenaje a las matronas o madres","popular: día de los esponsales","popular: los señores y los criados se intercambian los papeles","popular: música","religioso: calendario (año nuevo, festivo)","religioso: muerte (festivo)","religioso: muerte (solemne)","religioso: fertilidad","religioso: luces (festivo)","religioso: luces (solemne)","religioso: cosecha","religioso: un mártir (solemne o festivo)","religioso: la luna","religioso: purificación (solemne)","religioso: el sol"]) }] },
{ id: "TAE", titulo: "TAE: Métodos de tortura o ejecución", seccion: "Encuentros en asentamientos", pagina: 33,
  nota: "Las leyes y costumbres medievales no protegían al prisionero. El método solía depender del delito y de la posición social de la víctima; cualquiera de estos se consideraba un medio legítimo para arrancar confesiones, información o nombres de cómplices.",
  partes: [{ clave: "d30", cols: ["Método / instrumento", "Descripción"], filas: n30([
    ["la brida","máscara metálica en forma de jaula; se encadena a la víctima para exhibirla en público"],
    ["el toro de bronce","toro hueco de bronce con «puerta»; se encierra al condenado y se enciende fuego debajo; sus gritos suenan como un buey enloquecido"],
    ["la rueda","gran rueda de madera con radios; se atan los miembros a los radios, se gira despacio y se golpea a la víctima con un martillo de hierro entre ellos"],
    ["la hoguera","si el fuego es grande, la muerte llega antes por asfixia que por las llamas; un fuego pequeño la prolonga"],
    ["la garra de gato","la víctima, atada (normalmente a una tabla), es desgarrada con garras metálicas"],
    ["la silla","silla con correas y pinchos en respaldo, brazos, asiento y reposapiés"],
    ["el ataúd","ataúd en forma de jaula; muy doloroso para los corpulentos; suele exhibirse en público"],
    ["la bota de cobre","se meten los pies en una bota de cobre [1=se vierte agua hirviendo, 2=se vierte metal fundido, 3=se golpea la bota]"],
    ["las tijeras de cocodrilo","pinza con cabeza y dientes de cocodrilo para mutilar los dedos; castigo reservado al regicidio"],
    ["el tubo de cocodrilo","tubo justo del tamaño de la víctima con pinchos dentro; se calienta al fuego; cara y pies quedan fuera para otras torturas"],
    ["la exposición","[1=enterrado hasta el cuello, 2=cepo o cuerdas en el pueblo, 3=cepo o cuerdas en un lugar desprotegido]"],
    ["la flagelación","[1=vara, 2=gato de nueve colas, 3=látigo de una cola]"],
    ["el desollamiento","se despelleja vivo a la víctima"],
    ["tortura de pies","[1=arrancar las uñas, 2=cuñas entre los dedos, 3=asar los pies]"],
    ["el garrote","la víctima, sentada en el aparato, con el cuello en un collar de hierro que se aprieta poco a poco"],
    ["el aplastacabezas","barbilla sobre una barra, cabeza bajo un casquete; un tornillo aprieta la barra contra el casquete"],
    ["la horquilla del hereje","dos horquillas enfrentadas, una contra la barbilla y otra contra el pecho; casi impide hablar y mover el cuello"],
    ["la doncella de hierro","ataúd con pinchos en todas las paredes interiores"],
    ["la cuna de Judas","se sienta a la víctima sobre un asiento triangular y se la empala despacio"],
    ["el rompe-rodillas","tenaza con pinchos enfrentados que inutiliza las rodillas para siempre; también se usa en codos, brazos o piernas"],
    ["el hisopo de plomo","parece un hisopo de agua bendita; se llena de metal fundido que «llueve» sobre la víctima"],
    ["la garrucha","marco vertical; con las muñecas atadas a la espalda, se iza a la víctima hasta dislocarle los hombros"],
    ["el piquete","estaca en el suelo y el pulgar (o la mano) atado por encima de la cabeza; para aliviar la tensión la víctima apoya su peso en la punta; muy usado por los militares"],
    ["la picota","armazón de madera o metal en un poste con agujeros para la cabeza y las manos; suele usarse también para azotar"],
    ["el potro","se atan los miembros con cuerdas y se giran las manivelas; los miembros se dislocan con un fuerte chasquido"],
    ["las ratas","víctima atada boca arriba; se le pone una rata en el vientre bajo un recipiente de metal caliente; la rata busca salida"],
    ["la sierra","la víctima, colgada boca abajo (la sangre va al cerebro y tarda en desangrarse), es serrada lentamente por la mitad"],
    ["la hija del barrendero","abrazadera de metal que dobla el cuerpo agachado; se aprieta o afloja según la gravedad del delito; puede durar semanas o meses"],
    ["los aplastapulgares","se meten los dedos en el aparato y se aplastan despacio; suele combinarse con otras torturas"],
    ["el agua","[1=inmersión, 2=gota a gota, 3=caldero, 4=congelación con agua, 5=hacer beber a la fuerza]"]]) }] },

// ───────── Guardias y patrullas (p. 32) ─────────
{ id: "CG-REGLAS", titulo: "Guardias, ronda y patrullas: reglas", seccion: "Guardias y patrullas", pagina: 32, sinTirada: true,
  nota: "Abreviaturas: G = guerrero, M = mago, C = clérigo (seguidos del nivel); merc. = mercenarios; h. de armas = hombres de armas.",
  partes: [{ clave: "d30", cols: ["Grupo", "Reglas"], filas: [
    ["", "cualquier grupo","el guerrero de más nivel es el comandante; el 2.º, el teniente; el 3.º, el sargento. Objetos mágicos de guerreros de nivel 3+: tabla de la p. 41"],
    ["", "guardia de la ciudad y ronda","guerreros y mercenarios con cota de malla; 50 % de que todo el grupo lleve escudo; todos armados según una única tirada en «Armas». Magos y clérigos son consejeros; su equipo (y objetos mágicos) con las tablas rápidas de las pp. 40-41"],
    ["", "patrullas fronterizas","guerreros de nivel 1+ con placas, escudo, espada larga, mangual y lanza de caballería; 1 de cada 3 veces todos los guerreros de nivel 2+ son exploradores. Hombres de armas con cota de malla o cuero (50 % cada una), 50 % de escudo; 1 de cada 3 veces llevan caballos ligeros y van armados como los guerreros; si no, según una tirada en «Armas»"],
  ] }] },
{ id: "CG", titulo: "Guardia de la ciudad", seccion: "Guardias y patrullas", pagina: 32,
  nota: "Tira dos veces (o una tirada para cada columna): CG1 da los oficiales y CG2 la tropa.",
  partes: [
    { nombre: "CG1: Magos y guerreros", clave: "d30", cols: ["Oficiales"], filas: n30(["MU:1/F:1","MU:1/F:2","MU:1/F:3","MU:1/F:1/F:2","MU:1/F:1/F:3","MU:1/F:2/F:3","MU:2/F:1","MU:2/F:2","MU:2/F:3","MU:2/F:1/F:2","MU:2/F:1/F:3","MU:2/F:2/F:3","MU:3/F:1","MU:3/F:2","MU:3/F:3","MU:3/F:1/F:2","MU:3/F:1/F:3","MU:3/F:2/F:3","MU:4/F:1","MU:4/F:2","MU:4/F:3","MU:4/F:1/F:2","MU:4/F:1/F:3","MU:4/F:2/F:3","MU:5/F:1","MU:5/F:2","MU:5/F:3","MU:5/F:1/F:2","MU:5/F:1/F:3","MU:5/F:2/F:3"].map(traducirPatrulla)) },
    { nombre: "CG2: Mercenarios y más guerreros", clave: "d30", cols: ["Tropa"], filas: n30(["7m/–","8m/–","9m/–","10m/–","11m/–","12m/–","13m/+F:4","14m/+F:4","15m/+F:4","16m/+F:4","7m/+F:4","8m/+F:4","9m/+F:4","10m/+F:4","11m/+F:4","12m/+F:5","13m/+F:5","14m/+F:5","15m/+F:5","16m/+F:5","7m/+F:5","8m/+F:5","9m/+F:5","10m/+F:5","11m/+F:5","12m/+F:5","13m/+F:5","14m/+F:5","15m/+F:5","16m/+F:5"].map(traducirPatrulla)) },
  ] },
{ id: "CW", titulo: "Ronda (guardia urbana)", seccion: "Guardias y patrullas", pagina: 32,
  partes: [
    { nombre: "CWa: Ronda de día", clave: "d30", cols: ["Clérigo / guerrero / merc."], filas: n30(["C:3/F:1/3m","C:3/F:1/4m","C:3/F:2/4m","C:3/F:1/5m","C:3/F:2/5m","C:3/F:3/5m","C:3/F:4/5m","C:3/F:3/6m","C:3/F:4/6m","C:3/F:4/7m","C:4/F:1/3m","C:4/F:1/4m","C:4/F:2/4m","C:4/F:1/5m","C:4/F:2/5m","C:4/F:3/5m","C:4/F:4/5m","C:4/F:3/6m","C:4/F:4/6m","C:4/F:4/7m","C:5/F:1/3m","C:5/F:1/4m","C:5/F:2/4m","C:5/F:1/5m","C:5/F:2/5m","C:5/F:3/5m","C:5/F:4/5m","C:5/F:3/6m","C:5/F:4/6m","C:5/F:4/7m"].map(traducirPatrulla)) },
    { nombre: "CWb: Ronda de noche", clave: "d30", cols: ["Clérigo / guerrero / merc."], filas: n30(["C:4/F:3/8m","C:4/F:3/9m","C:4/F:4/9m","C:4/F:3/10m","C:4/F:4/10m","C:4/F:5/10m","C:4/F:6/10m","C:4/F:5/11m","C:4/F:6/11m","C:4/F:6/12m","C:5/F:3/8m","C:5/F:3/9m","C:5/F:4/9m","C:5/F:3/10m","C:5/F:4/10m","C:5/F:5/10m","C:5/F:6/10m","C:5/F:5/11m","C:5/F:6/11m","C:5/F:6/12m","C:6/F:3/8m","C:6/F:3/9m","C:6/F:4/9m","C:6/F:3/10m","C:6/F:4/10m","C:6/F:5/10m","C:6/F:6/10m","C:6/F:5/11m","C:6/F:6/11m","C:6/F:6/11m"].map(traducirPatrulla)) },
  ] },
{ id: "BP", titulo: "Patrulla fronteriza", seccion: "Guardias y patrullas", pagina: 32,
  nota: "BP1: hombres de armas y guerreros de nivel 1. BP2: guerreros adicionales (nivel indicado).",
  partes: [
    { nombre: "BP1: Hombres de armas / guerreros 1", clave: "d30", cols: ["Tropa"], filas: Array.from({ length: 30 }, (_, i) => [String(i + 1), `${10 + (i % 15)} h. de armas / ${i < 15 ? 3 : 4}× G1`]) },
    { nombre: "BP2: Guerreros adicionales", clave: "d30", cols: ["Guerreros"], filas: n30(["F:2/F:3/F:6","F:2/F:3/F:8","F:2/F:4/F:5","F:2/F:4/F:6","F:2/F:4/F:6","F:2/F:4/F:8","F:2/F:5/F:6","F:2/F:5/F:6","F:2/F:5/F:8","F:2/F:6/F:6","F:2/F:6/F:8","F:2/F:7/F:8","F:3/F:4/F:5","F:3/F:4/F:6","F:3/F:4/F:6","F:3/F:4/F:8","F:3/F:5/F:6","F:3/F:5/F:6","F:3/F:5/F:8","F:3/F:6/F:6","F:3/F:6/F:8","F:3/F:7/F:8","F:4/F:5/F:6","F:4/F:5/F:6","F:4/F:5/F:8","F:4/F:6/F:6","F:4/F:6/F:8","F:4/F:7/F:8","F:5/F:6/F:6","F:5/F:6/F:8"].map((s) => "+ " + traducirPatrulla(s))) },
  ] },
{ id: "ARMAS-G", titulo: "Armas (guardias y patrullas)", seccion: "Guardias y patrullas", pagina: 32,
  partes: [
    { nombre: "Arma principal", clave: "d30", cols: ["Arma principal"], filas: Array.from({ length: 30 }, (_, i) => [String(i + 1), ["espada corta","espada larga","espada ancha","mangual","maza"][i % 5]]) },
    { nombre: "Segunda arma", clave: "d30", cols: ["Segunda arma"], filas: [["1-5","alabarda"],["6-10","arco corto"],["11-15","lanza"],["16-20","arco largo"],["21-25","ballesta ligera"],["26-30","ninguna"]] },
  ] },

// ───────── Tiendas (p. 35) ─────────
{ id: "SHI", titulo: "SHI: Interior de la tienda", seccion: "Tiendas", pagina: 35,
  nota: "* Si las existencias son escasas o pobres, el desorden no es de género (muebles, decoración, etc.).",
  partes: [{ clave: "d30", cols: ["Interior"], filas: n30(["austero","luminoso","encantador","abarrotado*","estrecho","oscuro","decorado","ruinoso","sucio","desordenado","polvoriento","llamativo","fresco","inmaculado","lujoso","modesto","pulcro","descuidado","organizado","ostentoso","sencillo","cochambroso","reluciente","espacioso","aséptico","hortera","ordenado","desaliñado","revuelto","bien equipado"]) }] },
{ id: "SHS", titulo: "SHS: Existencias y precios de la tienda", seccion: "Tiendas", pagina: 35,
  nota: "C/U/R = posibilidades entre 30 de tener en existencia un objeto común / poco común / raro cuando se pide. Los números entre paréntesis exigen sacar primero un 1 en 1d30 y después un resultado igual o menor al número.",
  partes: [
    { nombre: "Precios", clave: "m5", cols: ["Precios (% del estándar)"], filas: [["1","75 %"],["2","90 %"],["3","100 %"],["4","125 %"],["5","150 %"]] },
    { nombre: "Existencias", clave: "d30", cols: ["Existencias", "C / U / R"], filas: [["1-5","escasas","3 / (15) / (3)"],["6-10","pobres","5 / 1 / (10)"],["11-15","por debajo de la media","15 / 4 / (15)"],["16-20","normales","20 / 6 / 1"],["21-25","por encima de la media","24 / 10 / 3"],["26-30","abundantes","29 / 15 / 5"]] },
  ] },
{ id: "SHK", titulo: "SHK: Actitud del tendero", seccion: "Tiendas", pagina: 35,
  nota: "Regateo: en la columna que corresponda a los precios de la tienda (SHS), el porcentaje es lo mínimo que acepta el tendero (en % del precio estándar).",
  partes: [{ clave: "d30", cols: ["Actitud", "Mod. reacción", "75 %", "90 %", "100 %", "125 %", "150 %"], filas: n30([
    ["complaciente","+3","65 %","80 %","90 %","110 %","130 %"],["apático","±0","60 %","75 %","85 %","105 %","120 %"],["considerado","+1","70 %","85 %","95 %","120 %","140 %"],
    ["colaborador","+2","70 %","85 %","95 %","120 %","140 %"],["desinteresado","−5","70 %","85 %","95 %","120 %","140 %"],["desapasionado","−3","70 %","85 %","95 %","120 %","140 %"],
    ["serio","+2","70 %","85 %","95 %","120 %","145 %"],["entusiasta","+7","60 %","75 %","85 %","105 %","120 %"],["amistoso","+2","65 %","80 %","90 %","115 %","140 %"],
    ["generoso","+1","60 %","75 %","85 %","100 %","120 %"],["servicial","+2","70 %","85 %","95 %","120 %","140 %"],["hospitalario","+1","70 %","85 %","95 %","120 %","140 %"],
    ["humilde","±0","60 %","75 %","85 %","100 %","120 %"],["indiferente","±0","70 %","85 %","95 %","120 %","140 %"],["perezoso","−4","70 %","85 %","95 %","120 %","140 %"],
    ["motivado","+5","70 %","85 %","95 %","120 %","140 %"],["atento","+2","70 %","85 %","95 %","120 %","140 %"],["apasionado","+3","70 %","85 %","95 %","120 %","140 %"],
    ["pasivo","±0","40 %","55 %","65 %","75 %","140 %"],["insistente","+6","60 %","75 %","85 %","105 %","120 %"],["impasible","±0","70 %","85 %","95 %","120 %","140 %"],
    ["educado","+1","60 %","75 %","85 %","105 %","120 %"],["agresivo vendiendo","+3","70 %","85 %","95 %","120 %","140 %"],["implacable","+7","60 %","75 %","85 %","110 %","120 %"],
    ["esnob","−6","70 %","85 %","95 %","120 %","140 %"],["sobrio","−2","70 %","85 %","95 %","120 %","190 %"],["estoico","±0","70 %","80 %","90 %","110 %","135 %"],
    ["sumiso","+8","40 %","45 %","50 %","75 %","100 %"],["dominante","−4","70 %","80 %","95 %","120 %","145 %"],["desentendido","±0","70 %","80 %","95 %","120 %","140 %"]]) }] },
{ id: "SHR", titulo: "SHR: Reacción del tendero", seccion: "Tiendas", pagina: 35,
  nota: "Tira 1d30 y suma el modificador de reacción (SHK) y el de Carisma, este último multiplicado por 3 por la escala del dado. Aquí la tirada va sin modificadores: súmalos tú.",
  partes: [{ clave: "d30", cols: ["Reacción"], filas: [
    ["1","se niega a atender a los PJ y los echa de la tienda (1 o menos)"],
    ["2-8","apático: los deja comprar, difícilmente ayuda; puede negarse a venderles según su conducta; no regatea"],
    ["9-22","complaciente en general: vende si tiene el objeto; regatea"],
    ["23-29","vende si lo tiene; si no, les indica dónde encontrarlo; solo regatea lo que tiene"],
    ["30","vende con descuento (a criterio del DM); si no lo tiene, intenta conseguirlo y llevárselo (al precio estándar más el porte); regatea lo que tiene (30 o más)"]] }] },

// ───────── Tabernas (pp. 36-37) ─────────
{ id: "TNG1", titulo: "TNG1: Combinación del nombre", seccion: "Tabernas", pagina: 36,
  nota: "1-18 = «El (sustantivo) (adjetivo)»; 19-27 = «El (sustantivo) y el (sustantivo)»; 28-30 = «El (objeto) del (sustantivo)». Ignora los duplicados. El generador «Taberna» hace la concordancia de género y número.",
  partes: [{ clave: "d30", cols: ["Combinación"], filas: g30(TNG1.map((c) => c.replace(/(\d[a-f])/g, "TNG$1").replace("'s", " ⇒ objeto:").replace("+", " + "))) }] },
...["TNG2a", "TNG2b", "TNG2c"].map((id) => ({ id, titulo: `${id}: Adjetivos`, seccion: "Tabernas", pagina: 36,
  partes: [{ clave: "d30", cols: ["Adjetivo"], filas: verAdj(TAB_ADJ[id]) }] })),
...["TNG3a", "TNG3b", "TNG3c", "TNG3d", "TNG3e", "TNG3f"].map((id) => ({ id, titulo: `${id}: Sustantivos`, seccion: "Tabernas", pagina: 36,
  partes: [{ clave: "d30", cols: ["Sustantivo"], filas: verSus(TAB_SUS[id]) }] })),
{ id: "TVN1", titulo: "TVN1: Edificio", seccion: "Tabernas", pagina: 37,
  partes: [
    { nombre: "Tipo", clave: "u", cols: ["Tipo"], filas: nU(["1 planta, madera","1 planta, madera y ladrillo","1 planta, madera y piedra","1 planta, piedra","1 planta, ladrillo","2 plantas, madera","2 plantas, madera y ladrillo","2 plantas, madera y piedra","2 plantas, piedra","2 plantas, ladrillo"]) },
    { nombre: "Antigüedad", clave: "d", cols: ["Antigüedad"], filas: nD(["nueva","«rodada»","vieja"]) },
  ] },
{ id: "TVN2", titulo: "TVN2: Habitaciones y camas", seccion: "Tabernas", pagina: 37,
  nota: "Pobre: 1 de cada 3 veces tiene además establo. Normal: 2 de cada 3, establo; 1 de cada 3, casa de baños. Buena: siempre establo; 2 de cada 3, casa de baños.",
  partes: [{ clave: "d30", cols: ["Categoría", "Alojamiento"], filas: [
    ["1-4","pobre","hamacas en la sala común"],["5-7","pobre","catres en la sala común"],["8-10","pobre","cuartos pequeños con colchón de paja"],
    ["11-14","normal","catres en la sala común"],["15-17","normal","cuartos pequeños con colchón de paja"],["18-20","normal","cuartos medianos con colchón de paja"],
    ["21-22","buena","cuartos pequeños con colchón de paja"],["23-24","buena","cuartos pequeños con colchón de plumas"],["25-26","buena","cuartos medianos con colchón de paja"],
    ["27-28","buena","cuartos medianos con colchón de plumas"],["29","buena","cuartos grandes con colchón de paja"],["30","buena","cuartos grandes con colchón de plumas"]] }] },
{ id: "TVN3", titulo: "TVN3: Rasgos físicos destacados", seccion: "Tabernas", pagina: 37,
  nota: "* O según el nombre de la taberna. ** Tira el personaje como PNJ con clase (CLS1, p. 38).",
  partes: [{ clave: "d30", cols: ["Elemento", "Detalle"], filas: n30([
    ["techo","abovedado"],["techo","bajo (agobiante)"],["colección","jarras"],["colección","recipientes exóticos para beber"],["colección","esqueletos de animales raros"],
    ["colección","cuadros"],["colección","estatuas"],["puertas","herrajes de forja muy elaborados"],["puertas","pintadas de rojo"],["exterior","jardín"],
    ["exterior","setos bien cuidados"],["exterior","muro de piedra aprovechada"],["suelo","mosaico de teselas"],["muebles","muy viejos pero bien hechos"],["muebles","de factura enana"],
    ["muebles","de factura élfica"],["muebles","exóticos / recargados"],["muebles","grabados con runas"],["iluminación","exceso de velitas"],["iluminación","antorchas mágicas"],
    ["iluminación","lámpara de araña muy elaborada"],["varios","caldero ornamentado"],["sobre la chimenea","calavera de dragón*"],["sobre la chimenea","armas exóticas"],["sobre la chimenea","retrato de un personaje**"],
    ["tejado","pizarra"],["tejado","teja roja"],["ventanas","vidrios emplomados"],["ventanas","vidrieras de colores"],["ventanas","ninguna en absoluto"]]) }] },
{ id: "TVN4", titulo: "TVN4: Fama (la taberna es conocida por…)", seccion: "Tabernas", pagina: 37,
  partes: [{ clave: "d30", cols: ["Ámbito", "Por…"], filas: n30([
    ["bebida","la calidad de sus cervezas"],["bebida","la calidad de sus vinos"],["bebida","su variedad"],["bebida","lo fuerte que es"],["bebida","lo aguada que está"],
    ["bebida","sus bebidas raras"],["comida","raciones pequeñas"],["comida","raciones grandes"],["comida","su calidad"],["comida","algo único y excelente"],
    ["comida","algo único y extraño"],["clientela","gente rara"],["clientela","magos"],["clientela","veteranos"],["clientela","criminales y ladrones"],
    ["clientela","semihumanos"],["clientela","gente reservada"],["clientela","gente revoltosa"],["clientela","mujeres borrachas"],["prejuicios","contra los enanos"],
    ["prejuicios","contra los elfos"],["prejuicios","contra los medianos"],["prejuicios","contra todos los no humanos"],["prostitutas","guapas"],["prostitutas","espantosas"],
    ["prostitutas","exóticas"],["entretenimiento","juegos estrafalarios"],["entretenimiento","concursos de beber"],["entretenimiento","peleas"],["entretenimiento","juglares con talento"]]) }] },
{ id: "TVN5", titulo: "TVN5: Plato estrella", seccion: "Tabernas", pagina: 37,
  partes: [{ clave: "d30", cols: ["Plato"], filas: n30(["ternera al horno con cerveza, rellena de cebolla y tocino","pastel de ternera y vino","rollo de ternera en salsa de mostaza","solomillo de ternera en salsa de ajo","pollo en salsa espesa de vino","asado a la barbacoa con cinco especias","picadillo de liebre","cordero guisado a fuego lento con almendras y especias","guiso de cordero espesado con miel","cordero estofado con hierbas y frutas","pastel de flan de salchicha de hígado","paletilla de carnero con ostras","rabo de buey estofado con puerros, cebollas y zanahorias","pastel de cerdo, pollo y conejo","empanadillas de cerdo en salsa de carne","cerdo en salsa de vino, huevo y pimienta","albóndigas de cerdo en leche de almendras","pastel de cerdo con huevos, miel y especias","conejo en salsa de jengibre","conejo en salsa de vino y grosellas","rosbif en salsa de naranja","cochinillo asado relleno de queso y castañas","filete enrollado y relleno, horneado en salsa","salchichas salteadas al jerez","lengua de cordero con cebolla","cerdo especiado con naranjas y cebollas","costillas de ternera estofadas","pastel de ternera con hierbas, dátiles y huevos","sopa de venado con vino y especias","costillas de venado al vino"]) }] },
);
