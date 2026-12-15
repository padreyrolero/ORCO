"""
Reglas de AD&D 2ª edición para los formularios de creación de personajes: cálculo de
derivados de característica, huecos de conjuros, GAC0, pericias, habilidades de ladrón…

**Los datos de este fichero son un EJEMPLO inventado y simplificado.** Las tablas
completas salen de manuales con derechos de autor y no se publican con O.R.C.O.
Para usar las tuyas, crea un fichero `datos_locales/adnd2e_completo.py` (o indica otra
ruta en la variable de entorno `ORCO_DATOS_ADND2E`) que defina las mismas variables
(`RAZAS_ADND2E`, `CLASES_ADND2E`, `FUE_DERIVADOS`…): al arrancar sustituyen a las de ejemplo.
Mira `datos_locales/LEEME.md`.
"""

# ── Razas ──────────────────────────────────────────────────────────────────
# mods: ajuste de característica (se suma al valor base)
# limites_nivel: {clase: nivel_max}; una clase ausente de este dict = no disponible
#                para esa raza; valor None = sin límite de nivel
RAZAS_ADND2E = {
    "Humano": {
        "mods": {},
        "infravision": 0,
        "limites_nivel": None,  # None = todas las clases, sin límite
        "habilidades": ["Ejemplo: sin ajustes de característica ni límites de nivel"],
    },
    "Elfo": {
        "mods": {"des": 1, "con": -1},
        "infravision": 60,
        "limites_nivel": {"Guerrero": 8, "Mago": None, "Ladrón": None},
        "habilidades": ["Ejemplo inventado: añade aquí las habilidades raciales de tu manual"],
    },
}

# ── Clases ─────────────────────────────────────────────────────────────────
# grupo: Combatiente/Sacerdote/Pícaro/Hechicero (usado para THAC0, XP, slots de pericia)
CLASES_ADND2E = {
    "Guerrero": {"grupo": "Combatiente", "dado_golpe": "d10", "requisito": {"fue": 9}},
    "Mago":     {"grupo": "Hechicero",   "dado_golpe": "d4",  "requisito": {"int": 9}},
    "Clérigo":  {"grupo": "Sacerdote",   "dado_golpe": "d8",  "requisito": {"sab": 9}},
    "Ladrón":   {"grupo": "Pícaro",      "dado_golpe": "d6",  "requisito": {"des": 9}},
}

# ── Requisitos primarios para el bono de +10% PX ────────────────────────
# Regla PHB: si TODAS las características primarias de la clase son >=16,
# el personaje recibe +10% de la experiencia otorgada esa sesión. Distinto
# del "requisito" mínimo de CLASES_ADND2E (ese es para poder elegir la
# clase; este es el umbral de bonificación de PX).
REQUISITOS_PRIMARIOS_PX = {
    "Guerrero": {"fue": 16}, "Mago": {"int": 16}, "Clérigo": {"sab": 16}, "Ladrón": {"des": 16},
}


def es_elegible_bono_px(clase: str, stats: dict) -> bool:
    """True si TODAS las características primarias de la clase son >=16
    (regla PHB de bono de +10% PX). `stats` es la metadata de frontmatter
    del PJ (valores str/int/None, pueden faltar) — parseo defensivo, igual
    que el patrón ya usado para `experiencia` en api_xp_award."""
    requisitos = REQUISITOS_PRIMARIOS_PX.get(clase)
    if not requisitos:
        return False
    for abbr, minimo in requisitos.items():
        try:
            valor = int(stats.get(abbr) or 0)
        except (TypeError, ValueError):
            return False
        if valor < minimo:
            return False
    return True


# ── Habilidades especiales por clase ────────────────────────────────────
# Fuente: resources/adnd2e/rules/clases_adnd.md (ya verificado vía RAG contra
# el Manual del Jugador, capítulos 3 y 4).
HABILIDADES_CLASE = {
    "Guerrero": ["Ejemplo: puede usar cualquier arma y armadura"],
    "Mago": ["Ejemplo: lanza conjuros de su libro"],
    "Clérigo": ["Ejemplo: lanza conjuros divinos"],
    "Ladrón": ["Ejemplo: habilidades de ladrón en porcentajes"],
}

# ── Conjuros: casillas disponibles por nivel de clase ──────────────────────
# Fuente: resources/adnd2e/rules/magia_adnd.md, tablas 2 y 3 (ya verificadas).
# Cada valor es una lista de casillas [nivel de conjuro 1, 2, 3...].
CONJUROS_SLOTS_MAGO = {  # ejemplo inventado: 1 hueco nuevo cada dos niveles
    n: [max(0, min(4, (n - 2 * k + 1) // 2)) for k in range(9)] for n in range(1, 20)
}
CONJUROS_SLOTS_CLERIGO = {  # ejemplo inventado
    n: [max(0, min(4, (n - 2 * k + 2) // 2)) for k in range(7)] for n in range(1, 18)
}


def conjuros_disponibles(clase: str, nivel: int) -> list[int] | None:
    grupo = (CLASES_ADND2E.get(clase) or {}).get("grupo")
    if grupo == "Hechicero":
        tabla, tope = CONJUROS_SLOTS_MAGO, 19
    elif grupo == "Sacerdote":
        tabla, tope = CONJUROS_SLOTS_CLERIGO, 17
    else:
        return None
    return tabla.get(min(max(1, int(nivel or 1)), tope))


# ── Listas de conjuros seleccionables (lista práctica de referencia, NO el
# listado exhaustivo del manual — el usuario puede añadir cualquier otro
# conjuro a mano). Nombres de conjuros clásicos e inequívocos de AD&D2e. ────
CONJUROS_ADND2E = {
    "Mago": {1: ["Conjuro de ejemplo (Mago 1)"]},
    "Clérigo": {1: ["Conjuro de ejemplo (Clérigo 1)"]},
}

# Clases con acceso a conjuros y de qué lista/tabla se sirven.
CLASES_CONJURADORAS = {
    "Mago": {"lista": "Mago", "desde_nivel": 1},
    "Clérigo": {"lista": "Clérigo", "desde_nivel": 1},
}


# ── Grupos de pericias accesibles por clase (Tabla 38 del PHB) ─────────────
# "General" es accesible para todas las clases (coste 1 casilla siempre).
GRUPOS_PERICIA_POR_CLASE = {
    "Guerrero": ["Luchador", "General"], "Mago": ["Hechicero", "General"],
    "Clérigo": ["Sacerdote", "General"], "Ladrón": ["Pícaro", "General"],
}

# ── Pericias no-armas ────────────────────────────────────────────────────
# grupo: a qué lista pertenece "de origen" (determina si cuesta 1 o 2 casillas
# según la clase — ver GRUPOS_PERICIA_POR_CLASE). Solo Curación, Herbología y
# Navegación están confirmadas contra el manual real (Tabla 38 y descripciones,
# pág. 56); el resto se ha dejado en "General" por defecto al no tener
# confirmación 1:1 de cada pericia contra la tabla original — es una asunción
# conservadora (nunca deja una pericia "más cara" de lo que debería, como
# mucho más barata).
PERICIAS_NO_ARMA = [
    {"nombre": "Natación", "caract": "FUE", "mod": 0, "slots": 1, "grupo": "General", "descripcion": "Ejemplo de pericia."},
    {"nombre": "Equitación (terrestre)", "caract": "DES", "mod": 3, "slots": 1, "grupo": "General", "descripcion": "Ejemplo de pericia."},
]


# ── GAC0 (antes THAC0) por nivel y grupo de clase ──────────────────────────
# Fuente: resources/adnd2e/rules/thac0_por_nivel.md (ya verificado). El término
# oficial en el manual español es "GAC0", no "THAC0" (confirmado vía RAG/OCR:
# "Su GACO es 4, modificado a 12 por su Fuerza..." — Manual del Jugador, pág. 91).
GAC0_POR_NIVEL = {  # ejemplo: progresión lineal simplificada
    "Combatiente": {n: max(1, 21 - n) for n in range(1, 21)},
    "Sacerdote":   {n: max(1, 20 - 2 * ((n - 1) // 3)) for n in range(1, 21)},
    "Pícaro":      {n: max(1, 20 - ((n - 1) // 2)) for n in range(1, 21)},
    "Hechicero":   {n: max(1, 20 - ((n - 1) // 3)) for n in range(1, 21)},
}


def gac0_para(grupo: str, nivel: int) -> int | None:
    tabla = GAC0_POR_NIVEL.get(grupo)
    if not tabla:
        return None
    nivel = max(1, min(20, int(nivel or 1)))
    return tabla[nivel]


# ── Puntos de golpe por nivel y grupo de clase ─────────────────────────────
# corte: último nivel que todavía tira dado; a partir de corte+1 se suma un
# bonus fijo por nivel en vez de tirar. con_completo: si el modificador de PG
# por CON se aplica entero (solo Combatientes) o tope +2/nivel (el resto).
# Fuente: resources/adnd2e/rules/experiencia_y_niveles.md (ya verificado).
PG_INFO_POR_GRUPO = {
    "Combatiente": {"dado": 10, "corte": 9, "bonus_tras_corte": 3, "con_completo": True},
    "Sacerdote":   {"dado": 8,  "corte": 9, "bonus_tras_corte": 2, "con_completo": False},
    "Pícaro":      {"dado": 6,  "corte": 10, "bonus_tras_corte": 2, "con_completo": False},
    "Hechicero":   {"dado": 4,  "corte": 10, "bonus_tras_corte": 1, "con_completo": False},
}

# Modificador de PG por Constitución (Tabla de caracteristicas_adnd.md, ya verificada)
CON_MOD_PG = {v: (v - 10) // 3 if v < 15 else v - 14 for v in range(3, 20)}  # ejemplo inventado


def con_mod_pg(con: int) -> int:
    con = max(3, min(19, int(con or 10)))
    return CON_MOD_PG[con]


# ── Casillas de pericia en armas por grupo de clase ────────────────────────
# Fuente: resources/adnd2e/rules/proficiencias_adnd.md, sección 1 (ya verificada).
SLOTS_ARMA_POR_GRUPO = {
    "Combatiente": {"iniciales": 4, "cada_niveles": 3}, "Sacerdote": {"iniciales": 2, "cada_niveles": 4},
    "Pícaro": {"iniciales": 2, "cada_niveles": 4}, "Hechicero": {"iniciales": 1, "cada_niveles": 6},
}


def slots_arma_disponibles(grupo: str, nivel: int) -> int | None:
    info = SLOTS_ARMA_POR_GRUPO.get(grupo)
    if not info:
        return None
    nivel = max(1, int(nivel or 1))
    extra = (nivel - 1) // info["cada_niveles"]
    return info["iniciales"] + extra


# ── Lista de armas (para autocompletar el nombre al añadir una pericia) ───
# Fuente: resources/adnd2e/rules/tablas_armas_adnd.md (ya verificada).
ARMAS_ADND2E = ["Daga", "Espada corta", "Espada larga", "Hacha de mano", "Arco corto"]  # ejemplo

# ── Idiomas adicionales gratuitos según Inteligencia ───────────────────────
# Fuente: resources/adnd2e/rules/proficiencias_adnd.md, sección 3 (ya verificada).
IDIOMAS_POR_INT = [(0, 8, 0), (9, 13, 1), (14, 99, 2)]  # (int mín, int máx, idiomas) — ejemplo


def idiomas_adicionales(int_score: int) -> int:
    int_score = int(int_score or 0)
    for lo, hi, n in IDIOMAS_POR_INT:
        if lo <= int_score <= hi:
            return n
    return 5 if int_score > 16 else 0


def slots_pericia_para_clase(pericia: dict, clase: str) -> int:
    """Coste real en casillas de una pericia para una clase dada (1 si es de su
    grupo o General, 2 si es de un grupo al que no tiene acceso directo)."""
    grupos_clase = GRUPOS_PERICIA_POR_CLASE.get(clase, ["General"])
    coste_base = pericia["slots"]
    if pericia["grupo"] in grupos_clase:
        return coste_base
    return coste_base * 2


# ── Alineamientos ───────────────────────────────────────────────────────────
ALINEAMIENTOS_ADND2E = [
    "Legal Bueno", "Neutral Bueno", "Caótico Bueno",
    "Legal Neutral", "Neutral Puro", "Caótico Neutral",
    "Legal Malvado", "Neutral Malvado", "Caótico Malvado",
]

# ── Modificadores derivados por característica ──────────────────────────────
# Fuente: resources/adnd2e/rules/caracteristicas_adnd.md (ya verificado). Usado
# para la tabla de la ficha imprimible (estilo hoja oficial "Player Character
# Record"). No incluye la Fuerza Excepcional 18/01-18/00 (requiere % aparte).
# Fuente de FUE/DES/CON/INT/CAR (Tablas 1-4 y 6, Manual del Jugador cap. 1):
# verificadas contra el PDF de texto el 2026-09-01 tras encontrar que FUE,
# CON, INT y CAR tenían valores incorrectos en varias filas (posible mezcla
# con otra edición/fuente al escribirlas la primera vez). DES ya era correcta.
FUE_DERIVADOS = {v: {'ataque': (v - 10) // 3, 'daño': (v - 10) // 3, 'peso_autorizado': 5 * v, 'esfuerzo_max': 10 * v, 'puertas': 1 + v // 4, 'barrotes': max(0, (v - 10) * 3)} for v in range(3, 20)}  # ejemplo inventado: genera la tabla con una fórmula simple
DES_DERIVADOS = {v: {'reaccion': (v - 10) // 3, 'ataque_proyectil': (v - 10) // 3, 'ca': -((v - 10) // 3)} for v in range(3, 20)}  # ejemplo inventado: genera la tabla con una fórmula simple
CON_DERIVADOS = {v: {'pg': (v - 10) // 3, 'shock': min(99, 30 + 4 * v), 'resurrec': min(99, 35 + 4 * v)} for v in range(3, 20)}  # ejemplo inventado: genera la tabla con una fórmula simple
INT_DERIVADOS = {v: ({"idiomas": 1} if v < 9 else {"idiomas": 1 + (v - 8) // 2, "nivel_max_conjuro": min(9, v - 5), "aprender": min(95, 25 + 5 * (v - 9)), "maxconj": min(18, v - 3)}) for v in range(3, 20)}  # ejemplo inventado
SAB_DERIVADOS = {v: {'salvacion_magica': max(-3, (v - 10) // 3), 'fallo': max(0, 50 - 5 * (v - 3)), 'conjuros_bonus': max(0, (v - 12) // 2)} for v in range(3, 20)}  # ejemplo inventado: genera la tabla con una fórmula simple
CAR_DERIVADOS = {v: {'henchmen': max(1, v // 2 - 1), 'lealtad': (v - 10) // 2, 'reaccion': (v - 10) // 2} for v in range(3, 20)}  # ejemplo inventado: genera la tabla con una fórmula simple


# Etiquetas en español para mostrar los sub-stats derivados en la ficha
# imprimible (estilo hoja oficial), en vez del volcado en crudo "clave:valor".
FUE_DERIVADOS_LABELS = {"ataque": "Prob. golpe", "daño": "Aj. daño", "peso_autorizado": "Peso autoriz. (kg)",
                         "esfuerzo_max": "Esfuerzo máx. (kg)", "puertas": "Abrir puertas (d6)",
                         "barrotes": "Doblar barrotes %"}
DES_DERIVADOS_LABELS = {"reaccion": "Aj. reacción", "ataque_proyectil": "Aj. ataque proyectil", "ca": "Aj. CA"}
CON_DERIVADOS_LABELS = {"pg": "Aj. PG/dado", "shock": "Superv. shock %", "resurrec": "Superv. resurrec. %"}
INT_DERIVADOS_LABELS = {"idiomas": "Idiomas adic.", "nivel_max_conjuro": "Nivel máx. conjuro",
                         "aprender": "Aprender conjuro %", "maxconj": "Máx. conjuros/nivel"}
SAB_DERIVADOS_LABELS = {"salvacion_magica": "Aj. salv. mágica", "fallo": "Fallo conjuro %",
                         "conjuros_bonus": "Conjuros bonus"}
CAR_DERIVADOS_LABELS = {"henchmen": "Nº secuaces", "lealtad": "Aj. lealtad", "reaccion": "Aj. reacción"}

DERIVADOS_LABELS = {
    "fue": FUE_DERIVADOS_LABELS, "des": DES_DERIVADOS_LABELS, "con": CON_DERIVADOS_LABELS,
    "int": INT_DERIVADOS_LABELS, "sab": SAB_DERIVADOS_LABELS, "car": CAR_DERIVADOS_LABELS,
}


# ── Habilidades de ladrón (Tablas 26-29, Manual del Jugador) ────────────────
# Fuente: verificadas contra el PDF de texto el 2026-09-01.
PERICIAS_LADRON_LABELS = {
    "vaciar_bolsillos": "Vaciar bolsillos", "abrir_cerraduras": "Abrir cerraduras",
    "hallar_trampas": "Hallar/retirar trampas", "moverse_silencio": "Moverse en silencio",
    "ocultarse_sombras": "Ocultarse en las sombras", "detectar_ruidos": "Detectar ruidos",
    "escalar_paredes": "Escalar paredes", "leer_lenguajes": "Leer lenguajes",
}

# Tabla 26: Puntuaciones base de habilidad, Ladrón (nivel 1, antes de ajustes)
PERICIAS_LADRON_BASE = {  # ejemplo: valores base inventados (en %)
    "vaciar_bolsillos": 15, "abrir_cerraduras": 10, "hallar_trampas": 5, "moverse_silencio": 10,
    "ocultarse_sombras": 5, "detectar_ruidos": 15, "escalar_paredes": 60, "leer_lenguajes": 0,
}

# Tabla 27: Ajustes por raza. Humano y Semiorco no aparecen en la tabla del
# manual (sin ajuste racial a estas habilidades).
PERICIAS_LADRON_RAZA = {  # ejemplo
    "Elfo": {"moverse_silencio": 5, "ocultarse_sombras": 5},
}

# Tabla 28: Ajustes por Destreza. Solo estas 5 habilidades se ven afectadas
# por Destreza; 13-15 es el rango neutro (sin ajuste, como el resto de tablas
# de característica de este fichero).
_PERICIAS_LADRON_DESTREZA_TABLA = {v: {"vaciar_bolsillos": 2 * (v - 12), "abrir_cerraduras": 2 * (v - 12), "moverse_silencio": 2 * (v - 12)} for v in range(9, 20)}  # ejemplo inventado

# Tabla 29: Ajustes por armadura. Son los 3 únicos estados que cubre el
# manual — cualquier armadura más pesada deja las habilidades inutilizables.
PERICIAS_LADRON_ARMADURA = {  # ejemplo
    "Sin armadura": {"moverse_silencio": 10, "escalar_paredes": 10},
    "Cuero": {},
    "Cota de mallas": {"moverse_silencio": -20, "escalar_paredes": -20},
}


def _pericias_ladron_destreza(des) -> dict:
    des = int(des or 13)
    if des <= 9:
        return _PERICIAS_LADRON_DESTREZA_TABLA[9]
    if des >= 19:
        return _PERICIAS_LADRON_DESTREZA_TABLA[19]
    return _PERICIAS_LADRON_DESTREZA_TABLA.get(des, {})


def calcular_pericias_ladron(raza: str | None, des, armadura: str | None) -> dict:
    """Total por habilidad = base (Tabla 26) + ajuste racial (27) + ajuste de
    Destreza (28) + ajuste de armadura (29), en % (nivel 1 — a partir de ahí
    el jugador reparte puntos adicionales al subir de nivel, algo que esta
    tabla no cubre por sí sola; el resultado es el punto de partida correcto,
    no el valor final garantizado a niveles superiores)."""
    raza_adj = PERICIAS_LADRON_RAZA.get(raza or "", {})
    des_adj = _pericias_ladron_destreza(des)
    armadura_adj = PERICIAS_LADRON_ARMADURA.get(armadura or "Sin armadura", {})
    return {
        skill: max(0, base + raza_adj.get(skill, 0) + des_adj.get(skill, 0) + armadura_adj.get(skill, 0))
        for skill, base in PERICIAS_LADRON_BASE.items()
    }


def derivados_caracteristica(tabla: dict, valor: int) -> dict:
    valor = max(3, min(max(tabla.keys()), int(valor or 10)))
    return tabla.get(valor, {})


# ── Datos locales opcionales ───────────────────────────────────────────────────
# Si existe un fichero con las tablas completas del usuario, sus variables sustituyen a las de ejemplo.

import os as _os
from pathlib import Path as _Path
import runpy as _runpy

_NOMBRES_DATOS = [k for k, v in list(globals().items()) if k.isupper() or k == "_PERICIAS_LADRON_DESTREZA_TABLA"]
_LOCAL = _Path(_os.environ.get("ORCO_DATOS_ADND2E") or _Path(__file__).resolve().parent.parent / "datos_locales" / "adnd2e_completo.py")
if _LOCAL.is_file():
    _datos = _runpy.run_path(str(_LOCAL))
    for _n in _NOMBRES_DATOS:
        if _n in _datos:
            globals()[_n] = _datos[_n]
