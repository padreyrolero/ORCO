"""Propone entradas para una tabla aleatoria nueva (rumores, ganchos, encuentros…) según el tipo y el género del mundo.

Sin IA: combina frases de plantilla con piezas propias de cada género. Con IA (si está instalada y responde): se le pide
la lista al modelo y, si falla, se vuelve a las plantillas. Lo propuesto es un borrador: se revisa antes de guardar.
"""
import random
import re

TIPOS = {
    "rumores": "Rumores",
    "ganchos": "Ganchos de aventura",
    "encuentros": "Encuentros",
    "lugares": "Detalles de lugar",
    "pnj": "PNJ al vuelo",
    "objetos": "Objetos curiosos",
    "libre": "Libre (sin plantilla)",
}

GENEROS = {
    "fantasia": "Fantasía",
    "contemporaneo": "Contemporáneo",
    "ciencia_ficcion": "Ciencia ficción",
    "terror": "Terror",
    "postapocaliptico": "Postapocalíptico",
}

# ───────────── piezas comunes a todos los géneros
COMUN = {
    "suceso": [
        "vio luces moverse donde no debería haber nadie", "oyó voces bajo el suelo", "encontró huellas que no son de nada conocido",
        "vio a alguien que lleva años muerto", "oyó una canción que nadie más recuerda", "vio desaparecer a un hombre a plena luz",
        "encontró un cadáver sin una gota de sangre", "vio a los perros negarse a pasar", "oyó golpes al otro lado de una pared maciza",
        "vio arder un fuego que no daba calor", "encontró una puerta que ayer no estaba", "vio a dos desconocidos enterrar algo de noche",
    ],
    "secreto": [
        "se reúne de noche con desconocidos", "ha vaciado las arcas en secreto", "lleva semanas sin dormir", "paga a alguien para que calle",
        "tiene un hermano gemelo del que nadie habla", "esconde a un fugitivo en su casa", "ha recibido una carta que le ha cambiado la cara",
        "ya no es quien era: hasta su letra ha cambiado", "debe un favor a la gente equivocada", "busca a alguien que sepa leer un idioma muerto",
    ],
    "actividad": [
        "discutiendo por un reparto", "huyendo de algo que aún no se ve", "acampando con la guardia baja", "buscando a alguien concreto",
        "lamiéndose las heridas", "esperando a alguien que no llega", "cobrando peaje a quien pasa", "enterrando a uno de los suyos",
        "buscando un guía a cualquier precio", "siguiendo un rastro reciente", "negociando a gritos", "escondiendo algo a toda prisa",
    ],
    "detalle": [
        "con marcas de garras recientes", "donde huele a quemado", "con un símbolo pintado a toda prisa", "donde el eco no responde",
        "con restos de algo que aún humea", "donde alguien ha dejado una ofrenda", "con una inscripción a medio borrar",
        "donde hace un frío que no se explica", "con huellas que entran pero no salen", "donde todo está demasiado limpio",
        "con una nota clavada con un cuchillo", "donde se oye agua corriendo bajo los pies",
    ],
    "rasgo": [
        "con una cicatriz que le cruza la cara", "que no deja de mirar a la puerta", "con una risa demasiado alta", "que habla en susurros",
        "con las manos manchadas de tinta", "que cojea y no dice por qué", "que lo apunta todo en una libreta", "con un tic en el ojo",
        "que siempre lleva algo que vender", "que tararea sin parar", "con un tatuaje que intenta tapar", "que nunca da su nombre verdadero",
    ],
    "quiere": [
        "quiere salir de aquí cuanto antes", "busca a un familiar desaparecido", "necesita dinero para pagar una deuda", "quiere vengarse de su antiguo socio",
        "oculta lo que vio anoche", "quiere que alguien le escuche de una vez", "está dispuesto a traicionar a los suyos por un buen precio",
        "protege un secreto que no es suyo", "quiere demostrar que vale más de lo que creen", "teme que le estén siguiendo",
    ],
    "propiedad": [
        "que nadie consigue abrir", "que conserva un calor extraño", "con un nombre grabado que nadie conoce", "que alguien busca con mucho interés",
        "que vale mucho más de lo que parece", "que aparece donde no debería", "que hace callar a los animales", "con una mancha que no sale",
        "que solo funciona de noche", "dentro de una funda con un sello roto",
    ],
}

# ───────────── piezas de cada género
PIEZAS = {
    "fantasia": {
        "quien": ["un pescador borracho", "la hija del herrero", "un buhonero tuerto", "una vieja curandera", "el mozo de cuadra de la posada",
                  "un juglar sin blanca", "una monja del templo", "un leñador asustado", "un mercenario de paso", "la viuda del molinero"],
        "lugar": ["en las ruinas del norte", "junto al viejo pozo", "en el cementerio de la colina", "en el bosque de los ahorcados",
                  "bajo el puente de piedra", "en la torre abandonada", "en las minas cerradas", "en el cruce de los tres caminos"],
        "autoridad": ["el alcalde", "el sacerdote del templo", "la señora del castillo", "el capitán de la guardia", "el maestre del gremio", "el recaudador"],
        "cliente": ["Un noble arruinado", "La abadesa del monasterio", "Un mercader nervioso", "El gremio de magos", "Una aldea entera", "Un caballero moribundo"],
        "pago": ["cien monedas de oro", "un caballo y armas nuevas", "una carta de perdón real", "un mapa de un tesoro", "un favor de la Corona", "tierras propias"],
        "encargo": ["recuperar una reliquia robada", "escoltar una carreta hasta la capital", "averiguar quién envenenó el pozo", "rescatar a un heredero secuestrado",
                    "limpiar de bestias una mina", "entregar una carta sin abrirla", "encontrar a un mago desaparecido", "destruir un ídolo antiguo"],
        "grupo": ["Tres bandidos", "Una patrulla de la guardia", "Una caravana de mercaderes", "Un grupo de peregrinos", "Una manada de lobos",
                  "Dos goblins", "Un caballero errante y su escudero", "Unos cazadores de recompensas", "Un ogro solitario", "Unos enanos mineros"],
        "elemento": ["Una puerta de roble", "Un altar de piedra", "Una estatua sin cabeza", "Un pozo seco", "Una escalera de caracol",
                     "Un salón con mesas volcadas", "Una cripta familiar", "Un puente colgante"],
        "oficio": ["Una tabernera", "Un herrero", "Un monje", "Una mercenaria", "Un noble venido a menos", "Una ladrona", "Un alquimista", "Un guardia"],
        "cosa": ["Un anillo de plata", "Una daga ceremonial", "Un libro encuadernado en piel", "Una llave de hierro negro", "Un amuleto de hueso",
                 "Un mapa a medio quemar", "Una corona pequeña", "Una botella de vidrio azul"],
    },
    "contemporaneo": {
        "quien": ["un taxista de noche", "la camarera del bar de la esquina", "un repartidor", "una vecina jubilada", "un policía fuera de servicio",
                  "un periodista local", "el portero del edificio", "una estudiante", "un indigente del parque", "un guardia de seguridad"],
        "lugar": ["en el polígono abandonado", "en el aparcamiento subterráneo", "en la vieja fábrica", "junto a la estación de tren",
                  "en el hospital cerrado", "en las obras del metro", "en el último piso del hotel", "en el puerto, entre contenedores"],
        "autoridad": ["el concejal", "el comisario", "la directora del banco", "el dueño de la constructora", "el párroco", "la jueza"],
        "cliente": ["Una abogada", "Un empresario con prisas", "La madre de un desaparecido", "Un policía que no puede ir por la vía oficial",
                    "Una periodista", "Un viejo amigo endeudado"],
        "pago": ["cinco mil euros en efectivo", "borrar una deuda", "información sobre alguien que os interesa", "un coche limpio",
                 "un favor de alguien con poder", "silencio sobre lo que sabe de vosotros"],
        "encargo": ["encontrar a una persona desaparecida", "recuperar un portátil robado", "vigilar a un socio sospechoso", "sacar a alguien del país",
                    "averiguar qué pasa en un edificio", "entregar un paquete sin preguntar", "conseguir pruebas contra un político", "proteger a un testigo"],
        "grupo": ["Dos policías de patrulla", "Una banda de moteros", "Unos turistas perdidos", "Un grupo de periodistas", "Unos matones de un prestamista",
                  "Unos chavales con una cámara", "Un equipo de mudanzas", "Una pareja que discute", "Un hombre trajeado y su chófer", "Unos obreros de noche"],
        "elemento": ["Una puerta metálica", "Un ascensor fuera de servicio", "Una oficina vacía", "Un sótano inundado", "Una cabina de teléfono",
                     "Un coche aparcado", "Una nave industrial", "Un piso a medio desalojar"],
        "oficio": ["Una camarera", "Un mecánico", "Una enfermera", "Un camello de barrio", "Una abogada", "Un taxista", "Una profesora", "Un detective privado"],
        "cosa": ["Un teléfono móvil bloqueado", "Una llave de taquilla", "Una memoria USB", "Un sobre con fotos", "Una pistola sin número de serie",
                 "Una libreta de direcciones", "Una cinta de vídeo", "Un reloj caro"],
    },
    "ciencia_ficcion": {
        "quien": ["un estibador del muelle orbital", "una piloto de carguero", "un androide de mantenimiento", "un minero de asteroides",
                  "una médica de la estación", "un contrabandista", "el técnico de comunicaciones", "una refugiada de las colonias"],
        "lugar": ["en el anillo exterior", "en la bodega de carga 7", "en el pecio a la deriva", "junto al reactor", "en los niveles inferiores",
                  "en la colonia abandonada", "en el puerto franco", "en la estación de repostaje"],
        "autoridad": ["la gobernadora de la estación", "el capitán de la nave", "el delegado de la Corporación", "la jefa de seguridad", "el embajador"],
        "cliente": ["Un ejecutivo de la Corporación", "Una inteligencia artificial", "Un capitán sin tripulación", "Una científica fugada",
                    "Un sindicato de mineros", "Un diplomático"],
        "pago": ["diez mil créditos", "combustible para un año", "papeles limpios", "un módulo de salto", "acceso a un sistema prohibido", "piezas de recambio"],
        "encargo": ["recuperar una caja negra", "escoltar un cargamento", "infiltrarse en un laboratorio", "rescatar a una tripulación varada",
                    "borrar un registro", "averiguar qué pasó en una colonia muda", "transportar a un pasajero sin preguntas", "desactivar un satélite"],
        "grupo": ["Una patrulla de seguridad", "Unos piratas espaciales", "Un dron de vigilancia", "Unos mineros armados", "Unos colonos desesperados",
                  "Un androide averiado", "Unos agentes de la Corporación", "Una criatura alienígena", "Unos chatarreros", "Los supervivientes de una nave sin respuesta"],
        "elemento": ["Una compuerta estanca", "Una sala de criogenia", "Un terminal parpadeante", "Un conducto de ventilación", "Una cápsula de escape",
                     "Un laboratorio sellado", "Un hangar vacío", "Un puente de mando"],
        "oficio": ["Una piloto", "Un mecánico", "Una médica", "Un androide", "Una contrabandista", "Un soldado licenciado", "Una científica", "Un minero"],
        "cosa": ["Un chip de datos cifrado", "Una tarjeta de acceso", "Un implante usado", "Una muestra biológica", "Un arma de energía",
                 "Un registro de vuelo", "Una baliza", "Un artefacto alienígena"],
    },
    "terror": {
        "quien": ["el sepulturero", "una niña que no habla con nadie", "el párroco", "un vagabundo", "la enfermera del turno de noche",
                  "un anticuario", "la vieja del último piso", "un médium de feria"],
        "lugar": ["en la casa del final de la calle", "en el sanatorio", "en el bosque detrás de la iglesia", "en el desván", "en el lago helado",
                  "en el viejo colegio", "en la capilla del cementerio", "en el sótano de la biblioteca"],
        "autoridad": ["el párroco", "el médico del pueblo", "la familia más rica del valle", "el alcalde", "el director del sanatorio"],
        "cliente": ["Una madre desesperada", "Un heredero que acaba de mudarse", "Un sacerdote que ha perdido la fe", "Un investigador asustado",
                    "Una médium", "Un niño"],
        "pago": ["la herencia entera", "un libro prohibido", "la verdad sobre vuestro pasado", "un sitio donde esconderse", "lo poco que tiene", "su gratitud eterna"],
        "encargo": ["pasar una noche en la casa", "averiguar quién deja las flores en la tumba", "encontrar a su hija", "cerrar lo que abrió su padre",
                    "leer un diario sin volverse loco", "devolver algo a donde estaba", "callar a la voz del pozo", "romper una maldición familiar"],
        "grupo": ["Unos niños con máscaras", "Un perro que os sigue", "Una procesión silenciosa", "Un desconocido empapado", "Unos cuervos que no se mueven",
                  "Una mujer que llora en el camino", "Unos vecinos que miran por la ventana", "Una figura que imita una voz conocida"],
        "elemento": ["Un espejo cubierto", "Una cuna vacía", "Una muñeca de porcelana", "Un retrato sin cara", "Una puerta tapiada", "Un piano que suena solo",
                     "Un pasillo más largo por dentro", "Una bañera llena de agua turbia"],
        "oficio": ["Un sepulturero", "Una enfermera", "Un cura", "Una niña", "Un médico", "Un anticuario", "Una médium", "Un guarda nocturno"],
        "cosa": ["Una muñeca de trapo", "Un diario manchado", "Una fotografía antigua", "Una llave oxidada", "Un mechón de pelo atado", "Una caja de música",
                 "Un rosario roto", "Una carta sin remitente"],
    },
    "postapocaliptico": {
        "quien": ["un chatarrero", "una mensajera de las caravanas", "un viejo que recuerda el antes", "una cazadora", "un guardia del refugio",
                  "un comerciante de agua", "una niña salvaje", "un mutante del barrio bajo"],
        "lugar": ["en la ciudad muerta", "en el búnker", "en la autopista cortada", "junto al cráter", "en el centro comercial en ruinas",
                  "en la planta potabilizadora", "en el bosque radiactivo", "en las vías del tren"],
        "autoridad": ["el jefe del refugio", "la reina de la chatarra", "el predicador", "el dueño del agua", "la capitana de la milicia"],
        "cliente": ["Un refugio sitiado", "Una caravana", "Un predicador loco", "Una médica sin medicinas", "Un señor de la guerra", "Un explorador moribundo"],
        "pago": ["agua limpia para un mes", "munición", "un vehículo que funciona", "medicinas", "un sitio en el refugio", "un mapa de un depósito intacto"],
        "encargo": ["traer medicinas de la ciudad", "escoltar una cisterna", "encontrar un generador", "rescatar a unos exploradores",
                    "averiguar por qué callan las radios", "limpiar un túnel", "llevar un mensaje al otro refugio", "recuperar semillas"],
        "grupo": ["Unos saqueadores", "Una manada de perros salvajes", "Una caravana armada", "Unos mutantes", "Unos fanáticos", "Unos niños perdidos",
                  "Un robot viejo", "Unos chatarreros"],
        "elemento": ["Un coche calcinado", "Una tienda saqueada", "Un depósito de agua", "Un puesto militar", "Una gasolinera", "Una valla electrificada",
                     "Un túnel de metro", "Un refugio sellado"],
        "oficio": ["Un chatarrero", "Una mecánica", "Un predicador", "Una cazadora", "Un médico sin licencia", "Una mensajera", "Un mutante", "Un miliciano"],
        "cosa": ["Una lata de comida intacta", "Un contador Geiger", "Una radio de mano", "Una batería cargada", "Unas gafas de visión nocturna",
                 "Una foto de antes", "Una llave de un búnker", "Un mapa de carreteras"],
    },
}

PLANTILLAS = {
    "rumores": ["{Quien} jura que {suceso} {lugar}.", "Dicen que {autoridad} {secreto}.", "{Quien} asegura que {autoridad} {secreto}.",
                "Corre la voz de que alguien {suceso} {lugar}.", "{Quien} vende {cosa_min} {propiedad}; dice que apareció {lugar}."],
    "ganchos": ["{Cliente} os ofrece {pago} por {encargo}.", "{Cliente} necesita {encargo}; paga {pago}.",
                "{Cliente} os busca: hay que {encargo} {lugar}, y paga {pago}."],
    "encuentros": ["{Grupo}, {actividad}.", "{Grupo} {lugar}, {actividad}.", "{Grupo}, {actividad}, con {cosa_min} {propiedad}."],
    "lugares": ["{Elemento} {detalle}.", "{Elemento}, {detalle}; dentro, {cosa_min} {propiedad}."],
    "pnj": ["{Oficio} {rasgo}, que {quiere}.", "{Oficio} {rasgo}. {Quiere}."],
    "objetos": ["{Cosa} {propiedad}.", "{Cosa} {propiedad}; apareció hace poco {lugar}."],
}


def _cap(t: str) -> str:
    return t[:1].upper() + t[1:] if t else t


def _min(t: str) -> str:
    return t[:1].lower() + t[1:] if t else t


def _pieza(genero: dict, nombre: str, rnd: random.Random) -> str:
    base = nombre.lower().removesuffix("_min")
    lista = genero.get(base) or COMUN.get(base) or [""]
    valor = rnd.choice(lista)
    if nombre.endswith("_min"):
        return _min(valor)
    return _cap(valor) if nombre[:1].isupper() else valor


def plantillas(tipo: str, genero: str, n: int, semilla: int | None = None) -> list[str]:
    """Hasta n entradas distintas combinando las plantillas del tipo con las piezas del género."""
    if tipo not in PLANTILLAS:
        return []
    piezas = PIEZAS.get(genero) or PIEZAS["fantasia"]
    rnd = random.Random(semilla)
    salida, vistos, intentos = [], set(), 0
    while len(salida) < n and intentos < n * 40:
        intentos += 1
        frase = re.sub(r"\{(\w+)\}", lambda m: _pieza(piezas, m.group(1), rnd), rnd.choice(PLANTILLAS[tipo]))
        frase = _cap(re.sub(r"\s+", " ", frase).replace(" ,", ",").replace(" .", ".").strip())
        if frase not in vistos:
            vistos.add(frase)
            salida.append(frase)
    return salida


def con_ia(tipo: str, genero: str, n: int, tema: str = "", modelo: str | None = None) -> list[str] | None:
    """Pide la lista a la IA. None si no hay IA o no responde bien."""
    try:
        from utils.llm import complete
    except ImportError:
        return None
    que = TIPOS.get(tipo, "entradas") if tipo != "libre" else "entradas"
    sistema = ("Eres un ayudante de un director de juego de rol de mesa. Escribes tablas aleatorias en español: una entrada por línea, "
               "numeradas, concretas, jugables y variadas, de una o dos frases cada una. Sin introducción ni comentarios.")
    usuario = (f"Escribe una tabla de {n} {que.lower()} para una partida de género {GENEROS.get(genero, genero).lower()}."
               + (f" Tema o lugar: {tema.strip()}." if tema.strip() else ""))
    texto = complete(sistema, usuario, model=modelo, num_predict=min(80 * n, 4000), temperature=0.9)
    if not texto:
        return None
    lineas = [re.sub(r"^\s*(?:\d+[.)-]|[-*•])\s*", "", l).strip() for l in texto.splitlines()]
    lineas = [l for l in lineas if len(l) > 3 and not l.endswith(":")]
    return lineas[:n] or None


def proponer(tipo: str, genero: str, n: int, tema: str = "", usar_ia: bool = False, modelo: str | None = None) -> dict:
    n = max(1, min(int(n or 20), 100))
    if usar_ia:
        lista = con_ia(tipo, genero, n, tema, modelo)
        if lista:
            return {"entradas": lista, "fuente": "ia"}
    if tipo == "libre":
        return {"entradas": [], "fuente": "plantillas", "aviso": "El tipo «Libre» no tiene plantilla: escribe las entradas o usa la IA."}
    lista = plantillas(tipo, genero, n)
    aviso = "" if len(lista) >= n else f"Las plantillas solo dan {len(lista)} entradas distintas; completa el resto a mano."
    return {"entradas": lista, "fuente": "plantillas" + ("" if not usar_ia else " (la IA no respondió)"), "aviso": aviso}
