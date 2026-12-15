// DM Companion, lote 1: mazmorras, decoración, restos, mohos, trampas y venenos (d30 DM Companion, pp. 8-13; OGL 1.0a). Uso privado.

SECCIONES.push("DM: Mazmorras", "DM: Restos y mohos", "DM: Trampas y venenos");

// 10 filas (unidades) × 3 columnas (decenas) → 30 resultados en el orden de la tirada
const plano = (filas10, fmt) => Array.from({ length: 30 }, (_, i) => {
  const r = i + 1; const f = filas10[(r % 10 || 10) - 1]; const c = Math.floor(i / 10);
  return [String(r), ...fmt(f, c)];
});

TABLAS.push(
// ───────── Mazmorras (p. 8-9) ─────────
{ id: "DFG1", titulo: "DFG1: Construcción general de la mazmorra", seccion: "DM: Mazmorras", pagina: 8, libro: "dm",
  nota: "Tosca = suelos y paredes ásperos e irregulares, mal apoyo; rudimentaria = lisa y nivelada en general, con defectos; por encima de la media = muy lisa, buenas juntas; excepcional = casi perfecta, juntas ocultas; magistral = sin apenas rastro de mano humana. Por cada † tira un rasgo adicional en DFG2 († = 1, †† = 2, ††† = 3).",
  partes: [{ clave: "d30", cols: ["Pasillos", "Iluminación"], filas: [
    ["1","cavernas naturales","ninguna"],["2","cavernas naturales","hongos o líquenes fosforescentes"],["3","tosca","ninguna"],["4","tosca","soportes de antorcha vacíos"],
    ["5","rudimentaria","ninguna"],["6","rudimentaria","soportes de antorcha vacíos"],["7","rudimentaria","soportes con antorchas"],["8","rudimentaria","braseros vacíos"],["9","rudimentaria","braseros con aceite"],["10","rudimentaria","canales de piedra (vacíos)"],["11","rudimentaria","canales de piedra (con aceite)"],
    ["12","por encima de la media†","ninguna"],["13","por encima de la media†","soportes de antorcha vacíos"],["14","por encima de la media†","soportes con antorchas"],["15","por encima de la media†","braseros vacíos"],["16","por encima de la media†","canales de piedra (vacíos)"],["17","por encima de la media†","canales de piedra (con aceite)"],
    ["18","excepcional††","soportes de antorcha vacíos"],["19","excepcional††","soportes con antorchas"],["20","excepcional††","soportes con antorchas mágicas"],["21","excepcional††","braseros vacíos"],["22","excepcional††","braseros con aceite"],["23","excepcional††","canales de piedra vacíos"],["24","excepcional††","canales de piedra con aceite"],
    ["25","magistral†††","soportes con antorchas mágicas"],["26","magistral†††","braseros vacíos"],["27","magistral†††","braseros con aceite"],["28","magistral†††","canales de piedra con aceite"],["29","magistral†††","luces mágicas: paneles en el techo"],["30","magistral†††","luces mágicas: orbes flotantes"]] }] },
{ id: "DFG2", titulo: "DFG2: Rasgos adicionales", seccion: "DM: Mazmorras", pagina: 8, libro: "dm",
  partes: [{ clave: "d30", cols: ["Rasgo"], filas: n30(["apliques: símbolos mágicos","apliques: runas","apliques: palmetas","cenefas: arabescos","cenefas: dentículos","cenefas: guirnaldas","cenefas: lazos entrelazados (guilloché)","cenefas: grecas","techos: arco apuntado","techos: arco de medio punto","techos: bóveda de cañón","techos: artesonado","techos: moldura cóncava","techos: frescos","techos: madera pintada","columnas: estriadas","columnas: dóricas","suelos: mosaicos","suelos: baldosas (mezcladas)","suelos: baldosas (con dibujo)","suelos: baldosas (uniformes)","paredes: arabescos","paredes: bajorrelieves","paredes: molduras talladas","paredes: ménsulas","paredes: frescos","paredes: chapadas de mármol","paredes: mosaicos","paredes: yeso / empaste","paredes: pilastras"]) }] },
{ id: "DFDT", titulo: "DFDT: Tipo de puerta", seccion: "DM: Mazmorras", pagina: 8, libro: "dm",
  nota: "* 1 de cada 3 puertas normales tiene un obstáculo (DFDO). † 1 de cada 2 rastrillos está cerrado; 5 de cada 6 veces la palanca para abrirlo está «al otro lado».",
  partes: [{ clave: "d30", cols: ["Puerta"], filas: n30(["madera tosca","madera tosca","madera buena","madera buena","madera buena","madera buena","madera buena","madera buena","madera recia","madera recia","hierro ligero / fino","hierro pesado","rastrillo de madera (normal)†","rastrillo de madera en rejilla†","rastrillo de hierro (normal)†","rastrillo de hierro en rejilla†","piedra","madera y hierro, tosca","madera y hierro, buena","madera y hierro, recia","cortina ligera","cortina pesada (opaca)","puerta falsa","barrera mágica","puerta mágica","puerta de un solo sentido","vano abierto","puerta secreta","puerta secreta","trampilla"]) }] },
{ id: "DFDO", titulo: "DFDO: Obstáculos de las puertas", seccion: "DM: Mazmorras", pagina: 8, libro: "dm",
  nota: "En vanos abiertos y cortinas usa solo la tercera columna (21-30). (V) trampa de aguja envenenada. (A) al saltar, la trampa da la alarma. (E) quien cruce debe salvar contra conjuros o sufre daño eléctrico (el indicado).",
  partes: [{ clave: "d30", cols: ["Obstáculo"], filas: n30(["por dentro: cerrada con llave, débil","por dentro: cerrada con llave, normal","por dentro: cerrada con llave, normal","por dentro: cerrada con llave, normal","por dentro: cerrada con llave, fuerte","por dentro: atascada, mal encajada","por dentro: atascada, bisagras oxidadas","por dentro: cerrada y con trampa (V), débil","por dentro: cerrada y con trampa (V), normal","por dentro: cerrada y con trampa (V), fuerte",
    "por fuera: cerrada con llave, débil","por fuera: cerrada con llave, normal","por fuera: cerrada con llave, normal","por fuera: cerrada con llave, normal","por fuera: cerrada con llave, fuerte","por fuera: atrancada con madera tosca","por fuera: atrancada con madera buena","por fuera: atrancada con madera recia","por fuera: atrancada con hierro","por fuera: cerrada y con trampa (A)",
    "especial: trampa (A) mágica","especial: bloqueada por derrumbe (dentro)","especial: bloqueada por derrumbe (fuera)","especial: barrera mágica (invisible)","especial: barrera mágica (normal)","especial: campo mágico (E) 1d4","especial: campo mágico (E) 1d6","especial: campo mágico (E) 2d4","especial: trampa mecánica","especial: trampa mágica"]) }] },
{ id: "MDET", titulo: "MDET: Objetos que hablan", seccion: "DM: Mazmorras", pagina: 9, libro: "dm",
  nota: "† Incorpórea: no le afectan los ataques normales. Decenas alternativas (idioma): 1-10 [1=humano, 2=élfico, 3=otro humanoide]; 11-20 alineamiento [1=legal, 2=neutral, 3=caótico]; 21-30 [1=antiguo, 2=de monstruo, 3=telepático].",
  partes: [
    { nombre: "Objeto", clave: "u", cols: ["Objeto"], filas: nU(["fuego (brasero)","fuente","fresco","espejo","neblina†","estanque","relieve esculpido","la sala entera","estatua","trono"]) },
    { nombre: "Tipo", clave: "d", cols: ["Tipo"], filas: nD(["[1=farfulla sin sentido, 2=grita o chilla, 3=repite siempre lo mismo]","inteligente: [1=servicial, 2=neutral, 3=embustero]","[1=canta, 2=oráculo, 3=lanza conjuros]"]) },
  ] },
{ id: "MDER", titulo: "MDER: Objetos religiosos y alineamiento", seccion: "DM: Mazmorras", pagina: 9, libro: "dm",
  nota: "* 50 % de que un objeto religioso caótico esté maldito; otro 50 % de que la maldición afecte solo a personajes o criaturas legales. Efectos: MSM3, RTG2d o MTE.",
  partes: [
    { nombre: "Objeto", clave: "u", cols: ["Objeto"], filas: nU(["altar","campana / gong","brasero (grande)","pila / fuente / estanque","fresco","símbolos sagrados o profanos","pedestal con un artefacto","santuario","estatua","tapiz"]) },
    { nombre: "Alineamiento", clave: "d", cols: ["Alineamiento"], filas: nD(["legal","neutral","caótico*"]) },
  ] },
{ id: "MDEF", titulo: "MDEF: Mobiliario mágico y efectos", seccion: "DM: Mazmorras", pagina: 9, libro: "dm",
  nota: "Decenas alternativas (efectos especiales): 1-10 varios (MTE); 11-20 magia de tipo I (RTG2d); 21-30 magia de tipo II (RTG2e).",
  partes: [
    { nombre: "Objeto", clave: "u", cols: ["Objeto"], filas: nU(["alambique","brasero (grande)","caldero","bola de cristal","horno","reloj de arena","tetera","símbolos mágicos","calavera","animal disecado"]) },
    { nombre: "Efecto", clave: "d", cols: ["Efecto"], filas: nD(["alarma: [1=silenciosa, 2=audible, 3=generalizada]","trampa: [1=sueño, 2=lentitud, 3=inmovilizar]","trampa: [1=explosiva, 2=fuerza fantasmal, 3=invocar criatura]"]) },
  ] },
{ id: "MDES", titulo: "MDES: Rarezas generales", seccion: "DM: Mazmorras", pagina: 9, libro: "dm",
  nota: "Par = fuerte / alto; impar = débil / tenue.",
  partes: [{ clave: "d30", cols: ["Rareza"], filas: [["1-2","apariciones: sangre que gotea por las paredes"],["3-4","apariciones: sangre que gotea del techo"],["5-6","apariciones: neblina oscura"],["7-8","apariciones: arma flotante"],["9-10","ambiente: corriente de aire"],["11-12","ambiente: «aire pesado»"],["13-14","ambiente: baja la temperatura"],["15-16","ambiente: sube la temperatura"],["17-18","sonidos inexplicables: entrechocar de metal"],["19-20","sonidos inexplicables: crujidos"],["21-22","sonidos inexplicables: pasos"],["23-24","sonidos inexplicables: chirridos"],["25-26","sonidos inexplicables: risa maníaca"],["27-28","sonidos inexplicables: gemidos"],["29-30","sonidos inexplicables: murmullos"]] }] },
{ id: "MDEG", titulo: "MDEG: Fenómenos geológicos", seccion: "DM: Mazmorras", pagina: 9, libro: "dm",
  nota: "* Se accede por un agujero en la pared o el suelo.",
  partes: [{ clave: "d30", cols: ["Fenómeno"], filas: n30(["brillo «como de bronce» en las superficies de la sala","suelo combado","derrumbe desde arriba","derrumbe desde un lado","grietas de contracción en las superficies","cristalización (áspera) en las superficies","decoloración de las superficies","«vidriado» (como escarcha) en las superficies","agujero en el techo hecho por un animal excavador","agujero en el suelo hecho por un animal excavador","acceso a una caverna de tubo de lava*","acceso a una cueva caliza*","acceso a un lago subterráneo*","acceso a un río subterráneo, debajo*","acceso a un arroyo subterráneo*","formaciones minerales que «gotean» del techo","actividad volcánica cercana: calor extremo","actividad volcánica cercana: géiser (en el suelo)","actividad volcánica cercana: fuente termal","actividad volcánica cercana: charca de barro hirviente","actividad volcánica cercana: charca de agua hirviendo","actividad volcánica cercana: respiradero de vapor","actividad volcánica cercana: calor general","trozos de techo caídos al suelo, estalactitas","trozos de suelo levantados, estalagmitas","charcos de agua en el suelo (que brota del suelo)","sumidero pequeño","sumidero grande","zona «hundida» de la sala","paredes empapadas, goteando"]) }] },

// ───────── Restos y mohos (pp. 10-11) ─────────
{ id: "MDDA", titulo: "MDDA: Restos varios I", seccion: "DM: Restos y mohos", pagina: 10, libro: "dm",
  partes: [{ clave: "d30", cols: ["Objeto"], filas: n30(["equipo: mochila","equipo: palanqueta","equipo: taza","equipo: frasco (de aceite)","equipo: ajo","equipo: tintero (con tinta)","equipo: linterna","equipo: espejo","equipo: plato","equipo: pértiga","equipo: pluma","equipo: carcaj","equipo: cuerda","equipo: saco grande","equipo: saco pequeño","equipo: yesquero","equipo: antorcha","equipo: odre","equipo: acónito","arma: hacha de mano","arma: flecha","arma: virote","arma: arco largo","arma: arco corto","arma: daga","arma: jabalina","arma: lanza","arma: espada corta","arma: espada larga","arma: martillo de guerra"].map((x) => x + " [1=irreparable, 2=necesita arreglo, 3=utilizable]")) }] },
{ id: "MDDB", titulo: "MDDB: Restos varios II", seccion: "DM: Restos y mohos", pagina: 10, libro: "dm",
  partes: [{ clave: "d30", cols: ["Objeto"], filas: n30(["excrementos humanoides [1=solo orina, 2=solo heces, 3=orina y heces]","excrementos de monstruo [1=solo orina, 2=solo heces, 3=orina y heces]","excrementos de alimañas [1=solo orina, 2=solo heces, 3=orina y heces]","porquería: polvo","porquería: telarañas","porquería: hongos","porquería: moho","porquería: setas","porquería: limo","restos varios: cenizas","restos varios: botón","restos varios: trapo","restos varios: migas","restos varios: comida","restos varios: pelaje","restos varios: pelo","restos varios: palos","restos varios: piedras","restos varios: paja","restos varios: cordeles","restos humanoides [1=solo huesos, 2=solo vísceras, 3=restos completos]","restos de monstruo [1=solo huesos, 2=solo vísceras, 3=restos completos]","restos de alimaña [1=solo huesos, 2=solo vísceras, 3=restos completos]","alimañas: hormigas (normales)","alimañas: escarabajos (normales)","alimañas: gusanos de carroña","alimañas: ratones (normales)","alimañas: cucarachas","alimañas: arañas (normales)","alimañas: lombrices (normales)"]) }] },
{ id: "MDDH1", titulo: "MDDH1: Restos humanoides: sexo y raza", seccion: "DM: Restos y mohos", pagina: 10, libro: "dm",
  partes: [{ clave: "d30", cols: ["Sexo", "Tipo"], filas: TABLAS.find((t) => t.id === "REHR1").partes[0].filas }] },
{ id: "MDDH2", titulo: "MDDH2: Restos humanoides: estado y grado", seccion: "DM: Restos y mohos", pagina: 10, libro: "dm",
  partes: [
    { nombre: "Estado", clave: "u", cols: ["Estado"], filas: nU(["quemados","cubiertos de saliva","cubiertos de limo","cristalizados","petrificados","descompuestos","enfermos","desfigurados / apaleados","comidos / devorados","agusanados / infestados"]) },
    { nombre: "Grado", clave: "d", cols: ["Grado"], filas: nD(["ligeramente / apenas","moderadamente / notablemente","gravemente / extremadamente"]) },
  ] },
{ id: "MDDP", titulo: "MDDP: Huellas físicas de combate", seccion: "DM: Restos y mohos", pagina: 10, libro: "dm",
  nota: "En una zona muy castigada por la lucha, tira 5-10 veces (se admiten repeticiones).",
  partes: [
    { nombre: "Huella", clave: "u", cols: ["Huella"], filas: nU(["charco de sangre","mancha de sangre","marcas de garras","grietas en la pared","surcos en el suelo","surcos en la pared","montón de cenizas","charco de agua","charco de cera","marcas de quemaduras"]) },
    { nombre: "Presencia", clave: "d", cols: ["Presencia"], filas: nD(["leve","moderada","grande / generalizada"]) },
  ] },
{ id: "MDDO", titulo: "MDDO: Olores de combate", seccion: "DM: Restos y mohos", pagina: 10, libro: "dm",
  nota: "En una zona muy castigada por la lucha, tira 3-5 veces (ignora las repeticiones).",
  partes: [
    { nombre: "Olor", clave: "u", cols: ["Olor"], filas: nU(["ácido (químico)","a quemado: carne y pelo","a quemado en general","a gas (metano)","pútrido","rancio","a podrido","agrio (cuajado)","a humo","a cerrado"]) },
    { nombre: "Intensidad", clave: "d", cols: ["Intensidad"], filas: nD(["reciente","se va desvaneciendo","tenue"]) },
  ] },
{ id: "MSM1a", titulo: "MSM1a: Mohos y limos", seccion: "DM: Restos y mohos", pagina: 11, libro: "dm",
  partes: [
    { nombre: "Aspecto", clave: "u", cols: ["Aspecto"], filas: nU(["grumoso","como una coliflor","costroso","goteante","polvoriento","con dedos / zarcillos","peludo","como carámbanos","membranoso / esponjoso","en bolitas / como huevas"]) },
    { nombre: "Extensión", clave: "d", cols: ["Extensión"], filas: nD(["zona pequeña (hasta 1 m²)","zona mediana (1-2,5 m²)","zona grande (más de 2,5 m²)"]) },
  ] },
{ id: "MSM1b", titulo: "MSM1b: Setas", seccion: "DM: Restos y mohos", pagina: 11, libro: "dm",
  partes: [
    { nombre: "Tipo", clave: "u", cols: ["Tipo", "Descripción"], filas: nU([["campanulada","sombrero en forma de campana"],["cónica","sombrero triangular"],["convexa","sombrero redondeado hacia fuera"],["deprimida","hundida en el centro del sombrero"],["deforme","como un tronco, sin sombrero"],["plana","sombrero de altura uniforme"],["infundibuliforme","sombrero en forma de embudo"],["ovada","sombrero como medio huevo"],["políporo","sin pie, en forma de oreja"],["umbonada","bulto o pezón central"]]) },
    { nombre: "Tamaño", clave: "d", cols: ["Tamaño"], filas: nD(["pequeña","mediana","grande"]) },
  ] },
{ id: "MSM2", titulo: "MSM2: Color", seccion: "DM: Restos y mohos", pagina: 11, libro: "dm",
  partes: [{ clave: "d30", cols: ["Color"], filas: n30(["aguamarina","negro","burdeos","chocolate","crema","cobrizo","gris oscuro","dorado oscuro","verde esmeralda","verde bosque","dorado","rosa chillón","añil","azul claro","verde musgo","azul marino","naranja","blanco perla","amarillo pálido","púrpura","azul real","rojo","rosa","óxido","sándalo","plateado","ante","turquesa","blanco plateado","amarillo"]) }] },
{ id: "MSM3", titulo: "MSM3: Efectos de mohos, limos y setas", seccion: "DM: Restos y mohos", pagina: 11, libro: "dm",
  partes: [{ clave: "d30", cols: ["Efecto"], filas: n30(["abdominal: retortijones, náuseas, vómitos","abdominal: sensación de «humedad» (ganas de orinar)","abdominal: pérdida de control [1=vejiga, 2=intestino]","auditivo: alucinaciones","auditivo: más sensibilidad al sonido","equilibrio: mareo / vértigo","equilibrio: sensación de ligereza, de flotar","equilibrio: andar como un poco borracho","emocional: confusión","emocional: letargo, agotamiento","emocional: pérdida de apetito","emocional: energía maníaca","emocional: euforia nerviosa","emocional: divagaciones filosóficas","emocional: sonrisa o risa incontrolable","más sensibilidad [1=a la luz, 2=al olfato, 3=al sonido, 4=al gusto, 5=al tacto]","músculos / nervios: pulso acelerado","músculos / nervios: espasmos involuntarios","músculos / nervios: entumecimiento [1=extremidades, 2=cara]","músculos / nervios: habla pastosa","músculos / nervios: opresión al respirar","músculos / nervios: rodillas flojas","piel [1=mal olor, 2=sudor, 3=rojeces / sarpullido]","visión: los objetos «respiran»","visión: patrones geométricos","visión: «llamas» o «remolinos» de luz","visión: colores más vivos","visión: todo se tiñe de rojo","alucinaciones visuales con los ojos cerrados","alucinaciones visuales con los ojos abiertos"]) }] },

// ───────── Trampas y venenos (pp. 12-13) ─────────
{ id: "RTG1", titulo: "RTG1: Tipo y dificultad de la trampa", seccion: "DM: Trampas y venenos", pagina: 12, libro: "dm",
  nota: "En trampas físicas el modificador se aplica como el ajuste de Destreza del ladrón; en las mágicas, como penalización a la detección de magia. −20 % = la trampa más fuerte; +20 % = la más débil. †† Invocación: tira en la tabla de encuentros del nivel de la mazmorra; los resultados de clase serán de alineamiento caótico.",
  partes: [
    { nombre: "Tipo", clave: "d30", cols: ["Tipo"], filas: [["1-5","barrera (RTG2a)"],["6-10","suelo (RTG2b)"],["11-15","techo (RTG2c)"],["16-20","magia de tipo I (RTG2d)"],["21-25","magia de tipo II (RTG2e)"],["26-30","invocación††"]] },
    { nombre: "Detectar / desactivar", clave: "m5", cols: ["Modificador"], filas: m5(["−20 %","−10 %","±0 %","+10 %","+20 %"]) },
  ] },
{ id: "RTG2a", titulo: "RTG2a: Trampas de barrera", seccion: "DM: Trampas y venenos", pagina: 12, libro: "dm",
  nota: "Efecto: el daño (a la izquierda) es para quien esté en el vano, salvo el guardián invocado; los DG son solo para el guardián, según el nivel medio del grupo. * Guardián: tira en la tabla de encuentros del nivel de la mazmorra. † Quien esté en el vano debe salvar contra conjuros o creerse la ilusión y recibir el daño. †† Cada miembro del grupo debe salvar contra conjuros o se niega a salir de la sala durante 1d3×10 turnos.",
  partes: [
    { nombre: "Tipo", clave: "u", cols: ["Tipo"], filas: nU(["rastrillo","barrera de fuego","barrera de hielo","barrera de energía","puerta de hierro","piedras","guardián (invocado en el vano)*","la puerta desaparece (1d3×10 turnos)","barrera ilusoria†","trampa de miedo††"]) },
    { nombre: "Efecto", clave: "d", cols: ["Efecto"], filas: nD(["3d4 / +1 DG","3d6 / +2 DG","3d8 / +3 DG"]) },
  ] },
{ id: "RTG2b", titulo: "RTG2b: Trampas de suelo", seccion: "DM: Trampas y venenos", pagina: 12, libro: "dm",
  nota: "* Foso con monstruo: tira en la tabla de encuentros del nivel de la mazmorra. † Caída dimensional: el personaje desaparece y «cae» del techo al suelo. 1 pie ≈ 0,3 m.",
  partes: [
    { nombre: "Tipo", clave: "u", cols: ["Tipo"], filas: nU(["pinchos (3d4)","cuchillas (3d6)","cristales rotos (2d4)","cámara de fuego (2d6)","caída profunda (15' + 1d3×5')","pozo de agua profunda (5' + 1d3×5')","agujas envenenadas (tira en el generador de venenos)","caída dimensional†","foso con cabeza de medusa (salvación contra parálisis)","foso con monstruo*"]) },
    { nombre: "Área", clave: "d", cols: ["Área"], filas: nD(["un solo objetivo","zona pequeña (1,5 m de radio)","toda la sala"]) },
  ] },
{ id: "RTG2c", titulo: "RTG2c: Trampas de techo", seccion: "DM: Trampas y venenos", pagina: 12, libro: "dm",
  nota: "* Salvación normal.",
  partes: [
    { nombre: "Tipo", clave: "u", cols: ["Tipo"], filas: nU(["cuchillas (1d8)","dardos (3d4)","piedras (2d6)","pinchos (2d4)","red (enredado tantos asaltos como 18 − DES)","telarañas (atrapado tantos asaltos como 18 − FUE)","agujas envenenadas (salva contra veneno o muere en 1d3 turnos)","gas venenoso (salva contra veneno o muere en 1d3 turnos)","gas nocivo (enfermo 3d6 turnos, −2 al ataque)","ácido (4d4)"]) },
    { nombre: "Área", clave: "d", cols: ["Área"], filas: nD(["un solo objetivo","zona pequeña (3 m de diámetro)","toda la sala"]) },
  ] },
{ id: "RTG2d", titulo: "RTG2d: Magia de tipo I", seccion: "DM: Trampas y venenos", pagina: 12, libro: "dm",
  nota: "* Salvación normal. † Solo humanoides, no monstruos.",
  partes: [
    { nombre: "Tipo", clave: "u", cols: ["Tipo"], filas: nU(["fuego / llamas (1d8)","hielo / escarcha (3d4)","electricidad (2d6)","enfermedad (como el conjuro)","inmovilizar persona (como el conjuro)†","telaraña (como el conjuro)","confusión (como el conjuro)","sueño (como el conjuro)†","lentitud (como el conjuro)","maldición (como el conjuro)"]) },
    { nombre: "Área", clave: "d", cols: ["Área"], filas: nD(["un solo objetivo","zona pequeña (1,5 m de radio)","toda la sala"]) },
  ] },
{ id: "RTG2e", titulo: "RTG2e: Magia de tipo II", seccion: "DM: Trampas y venenos", pagina: 12, libro: "dm",
  nota: "Afecta a toda la sala. † Sin tirada de salvación; los conjuros que la contrarresten funcionan. †† Salvación normal. ** Tira en la tabla de encuentros del nivel de la mazmorra.",
  partes: [
    { nombre: "Tipo", clave: "u", cols: ["Tipo"], filas: nU(["chillido†","silencio (como el conjuro)†","oscuridad (como el conjuro)†","luz cegadora†","detener el tiempo (como el conjuro)††","invisibilidad (como el conjuro, incluidos los monstruos de la sala)††","fuerza fantasmal (el grupo parece transportado)††","invocar criatura** + transformación en masa para parecerse a ella††","calentar metal (como el conjuro, 1d4 turnos, a todos los de la sala)†","invertir la gravedad (como el conjuro)††"]) },
    { nombre: "Duración", clave: "d", cols: ["Duración"], filas: nD(["3d4 turnos","3d6 turnos","3d8 turnos"]) },
  ] },
{ id: "TCP1", titulo: "TCP1: Tipo de contenedor del tesoro", seccion: "DM: Trampas y venenos", pagina: 13, libro: "dm",
  partes: [{ clave: "d30", cols: ["Contenedor"], filas: plano([["bolsa(s)",["de arpillera","de tela normal","de terciopelo"]],["caja(s) / cajón(es)",["de piedra","de madera","de metal"]],["armario(s)",["de madera","de madera con metal","de metal"]],["cofre(s) enorme(s)",["de madera","de madera con metal","de metal"]],["cofre(s) grande(s)",["de madera","de madera con metal","de metal"]],["cofre(s) pequeño(s)",["de madera","de madera con metal","de metal"]],["cofrecillo(s)",["de madera","de madera con metal","de metal"]],["tarro(s)",["de piedra","de barro","de cerámica"]],["baúl(es)",["de madera","de madera con metal","de metal"]],["urna(s) / tinaja(s)",["de cerámica","de barro","de metal"]]], (f, c) => [`${f[0]} ${f[1][c]}`]) }] },
{ id: "TCP2", titulo: "TCP2: Protección del tesoro", seccion: "DM: Trampas y venenos", pagina: 13, libro: "dm",
  nota: "* En los resultados «con trampa» (10, 20, 30) puedes usar también el generador de trampas.",
  partes: [{ clave: "d30", cols: ["Protección"], filas: plano([["criatura oculta",["dentro del contenedor","en una zona oculta","invisible"]],["criatura a la vista",["suelta","encadenada / sujeta","invocada"]],["veneno",["aguja (inyectado)","de contacto (al tocar)","gas o polvo (inhalado)"]],["oculto por magia",["invisible","«desplazado»","disfrazado (ilusión)"]],["oculto en un escondite",["bajo el contenedor","dentro del contenedor","en la pared"]],["runas en el contenedor",["cerradura mágica","explosivas","de invocación"]],["símbolos en el suelo, tipo I",["llama","escarcha","electricidad"]],["símbolos en el suelo, tipo II",["drenan FUE","drenan INT","drenan DES"]],["símbolos en el suelo, tipo III",["maldición","antimagia","drenaje de nivel"]],["con trampa*",["el objeto","la zona","la sala"]]], (f, c) => [`${f[0]}: ${f[1][c]}`]) }] },
{ id: "MTE", titulo: "MTE: Efectos varios de trampas mágicas", seccion: "DM: Trampas y venenos", pagina: 13, libro: "dm",
  partes: [{ clave: "d30", cols: ["Efecto"], filas: n30(["amnesia","ceguera","hechizar","confusión","maldición","sordera","muerte (conjuro)","debilidad mental","miedo","congelar el metal (se vuelve quebradizo)","forma gaseosa","inversión de la gravedad","alucinación","calentar metal","acechador invisible","drenaje de nivel","drenaje de magia","mudez","parálisis","polimorfismo","misión (quest)","sueño","lentitud","aturdimiento","teletransporta al objetivo","teletransporta el tesoro","olor insoportable","muro de hierro","muro de piedra","invocar el clima"]) }] },
{ id: "PG1", titulo: "PG1: Tipo de veneno y duración general", seccion: "DM: Trampas y venenos", pagina: 13, libro: "dm",
  nota: "* Muerte: 1-10 con un retraso corto; 11-20 con un retraso largo; 21-30 inmediata (el retraso, con PG2). † El daño base lo decide el DM (o con PG2).",
  partes: [
    { nombre: "Tipo", clave: "u", cols: ["Efecto"], filas: nU(["lentitud / desorientación","enfermedad / malestar / náuseas","coma","parálisis","descomposición","daño base† + lentitud / desorientación","daño base† + enfermedad / náuseas","daño base† + coma","daño base† + parálisis","muerte*"]) },
    { nombre: "Duración", clave: "d", cols: ["Duración"], filas: nD(["a corto plazo (turnos)","a largo plazo (días)","permanente"]) },
  ] },
{ id: "PG2", titulo: "PG2: Duración concreta y daño base", seccion: "DM: Trampas y venenos", pagina: 13, libro: "dm",
  nota: "Turnos si PG1 dio «a corto plazo»; días si dio «a largo plazo». † El daño base puede ser igual a la duración (los turnos o días se leen como puntos de daño directo) o tirarse aparte. * Efecto retardado: tira otro 1d30 para la duración del retraso (ignorando ya esta nota).",
  partes: [{ clave: "d30", cols: ["Duración"], filas: plano([["1","2","3"],["1d2","2d2","3d2"],["1d4","2d4","3d4"],["1d6","2d6","3d6"],["1d8","2d8","3d8"],["1*","2*","3*"],["1d2*","2d2*","3d2*"],["1d4*","2d4*","3d4*"],["1d6*","2d6*","3d6*"],["1d8*","2d8*","3d8*"]], (f, c) => [`${f[c].replace("*", "")} turnos / días${f[c].endsWith("*") ? " (con retraso*)" : ""}`]) }] },
);
