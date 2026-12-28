#!/usr/bin/env python3
"""Hexmapa: editor de mapas de hexágonos que guarda directamente en el vault.

Escucha en 127.0.0.1:5310 cuando se arranca suelto; dentro de O.R.C.O. lo sirve routes/mapa.py en /mapa/.
  GET  /                    la aplicación (static/index.html)
  GET  /api/proyecto        el JSON entero, con su versión y el índice de fichas
  GET  /api/version         versión (mtime del JSON y de las fichas) para sincronizar dispositivos
  GET  /api/ficha?mapa=&hex=c,r   frontmatter y cuerpo de la ficha .md de un hex
  POST /api/cambios         [{"mapa": uid, "op": ..., ...}] → aplica, guarda y devuelve la versión nueva
  POST /api/fichas          [{"mapa": uid, "hex": "c,r", "campos": {...}, "cuerpo": "..."}] → escribe las fichas
  GET  /jugadores           la misma aplicación en modo pantalla de jugadores (sigue al grupo, con niebla y mapa artístico)
  GET  /arte.png            el mapa artístico de Aethelgard (CC3+), con su encaje en la rejilla del continente en «arte»
  GET  /d30/<fichero>       tablas del d30 en castellano (carpeta d30/, OGL) para las tiradas NFP/IPD/STT/STP

Niveles como en el d30 Sandbox Companion: cada hex se abre en una región de 37 subhexes (el central y tres
anillos) a 1/6 de la escala: atlas → subnivel → detalle. Las regiones son mapas con «padre» y forma «hex».
Cada hex puede tener una ficha Markdown con frontmatter en Mapas/Fichas, que se edita aquí o en Obsidian.
Cada guardado es atómico (fichero temporal + rename) y deja copias en ~/hexmapa/copias (las 50 últimas).
"""
import json
import math
import os
import random
import re
import shutil
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse

import yaml

try:
    from . import mundos
except ImportError:                 # arrancado suelto (python modulos/hexmapa/servidor.py)
    import mundos

VERSION = "0.27"
# En O.R.C.O. todo se configura en .env; sin .env, los datos de ejemplo del paquete (ejemplo/Partidas)
_EJEMPLO = Path(__file__).resolve().parent.parent.parent / "ejemplo"
try:
    from utils import carpeta_trabajo
except ImportError:                                                                  # Hexmapa suelto: solo el .env
    carpeta_trabajo = None
PARTIDAS = Path((carpeta_trabajo.guardada() if carpeta_trabajo else None) or os.environ.get("ORCO_CAMPANAS") or os.environ.get("VAULT_PARTIDAS") or _EJEMPLO / "Partidas")   # campañas: carpetas con CAMPANA.md
VAULT = Path(os.environ.get("HEXMAPA_VAULT") or PARTIDAS.parent)                     # para los enlaces obsidian://
# Lo del mundo activo (usar_mundo() lo rellena): el JSON del mapa, las fichas, el mapa artístico, los encuentros y el diario de viaje
MUNDO = DATOS = FICHAS = ARTE = ENCUENTROS = DIARIO = None
MOSTRAR_ARTE = False           # recuadro del mapa artístico en /jugadores: quitado de momento (13-12-2026), tapaba mucho
ARTE_REJILLA = {"mapa": 0, "c0": 55, "r0": 12, "cols": 35, "rows": 28}   # el dibujo ocupa estas columnas y filas del continente
D30 = Path(os.environ.get("D30_DIR", str(Path(__file__).resolve().parents[2] / "d30")))
D30_FICHERO = re.compile(r"[\w.-]+\.(js|css|html)")      # la app d30 entera: tablas y generadores (en un iframe)
AQUI = Path(__file__).parent
COPIAS = Path(os.environ.get("HEXMAPA_COPIAS", str(AQUI.parent.parent / "instance/hexmapa-copias")))
TERRENOS = {"beach": "Playa", "brokenlands": "Tierras rotas", "cactus": "Cactus", "cactus-heavy": "Cactus densos",
            "desert": "Desierto", "desert-rocky": "Pedregal", "dunes": "Dunas", "evergreen": "Pinar",
            "evergreen-heavy": "Pinar cerrado", "evergreen-hills": "Colinas de pinar",
            "evergreen-mountains": "Montañas de pinar", "forest": "Bosque", "forest-heavy": "Bosque cerrado",
            "forested-hills": "Colinas boscosas", "forested-mountains": "Montañas boscosas", "grass": "Hierba",
            "grassland": "Pradera", "hills": "Colinas", "jungle": "Selva", "jungle-hills": "Colinas de selva",
            "marsh": "Marjal", "mountains": "Montañas", "mountains-snow": "Montañas nevadas", "ocean": "Océano",
            "sea": "Mar", "swamp": "Ciénaga", "volcano": "Volcán"}
NIVELES = {1: "Atlas", 2: "Subnivel", 3: "Detalle"}
RADIO = 3                       # región = hexágono de radio 3: 37 subhexes en una rejilla de 7×7
CAMPOS_FICHA = ("categoria", "rasgo", "habitacion", "densidad", "lugares")
TRAZOS = {"rio", "camino", "sendero"}
COLORES_GRUPO = ["#C33B24", "#2D6383", "#2E6B57", "#8A5A00", "#6B3FA0", "#1A1D20"]   # bermellón, azul, verde, ocre, morado, grafito
CLIMAS = {"tropical", "subtropical", "temperate", "subarctic", "arctic"}         # zonas del d30 (WTHR)
CONDICIONES = {"normal", "lluvia_ligera", "lluvia_fuerte", "lluvia_torrencial", "nieve", "ventisca", "niebla", "barro",
               "vendaval", "frio", "calor", "tormenta_arena"}                    # Guía del DM 2.ª ed., tabla 75                       # la leyenda del d30: river, road, trail
cerrojo = threading.Lock()
estado = {"datos": None, "mtime": 0, "copia": 0.0}
cache_fichas = {}               # ruta → (mtime, id, frontmatter, cuerpo)


# ───────────────────────────────── mundo activo
def _migrar_retratos(m):
    try:
        from utils import retratos
        import yaml as _y
        sy = _y.safe_load((Path(m["ruta"]) / "Sistema" / "sistema.yaml").read_text(encoding="utf-8")) or {}
        carpetas = {t: str((f or {}).get("carpeta") or {"pj": "PJ", "pnj": "PNJ", "criatura": "Bestiario"}.get(t, t))
                    for t, f in (sy.get("fichas") or {}).items()}
        n = retratos.migrar(m, Path(__file__).resolve().parents[2], carpetas)
        if n:
            print(f"[retratos] {n} retrato(s) de «{m['nombre']}» pasados a Adjuntos/Retratos/", flush=True)
    except Exception as e:                                       # nunca impide abrir el mundo
        print(f"[retratos] no se pudieron pasar los retratos de «{m.get('nombre')}»: {e}", flush=True)


def _asegurar_grimorio(m):
    try:
        from utils import grimorio
        import yaml as _y
        sy = _y.safe_load((Path(m["ruta"]) / "Sistema" / "sistema.yaml").read_text(encoding="utf-8")) or {}
        sid = str(sy.get("id") or m.get("sistema") or "")
        if sid and grimorio.asegurar(PARTIDAS, sid, str(sy.get("nombre") or sid), Path(__file__).resolve().parents[2]):
            print(f"[grimorio] grimorio de «{sid}» copiado a {grimorio.carpeta(PARTIDAS, sid)}", flush=True)
    except Exception as e:                                       # nunca impide abrir el mundo
        print(f"[grimorio] no se pudo preparar el grimorio: {e}", flush=True)


def usar_mundo(m):
    """Cambia el mundo con el que trabaja Hexmapa (None = ninguno) y carga su proyecto de mapa."""
    global MUNDO, DATOS, FICHAS, ARTE, ENCUENTROS, DIARIO
    with cerrojo:
        MUNDO = m
        cache_fichas.clear()
        estado.update(datos=None, mtime=0, copia=0.0)
        if m is None:
            DATOS = FICHAS = ARTE = ENCUENTROS = DIARIO = None
            return
        mundos.asegurar_sistema(m, PARTIDAS)          # cada mundo juega con su copia del sistema (Sistema/)
        mundos.migrar_bestiario(m, PARTIDAS)          # y sus criaturas son .md (el JSON de Foundry de antes, se pasa una vez)
        _migrar_retratos(m)                           # y los retratos de sus fichas viven en el mundo (Adjuntos/Retratos/)
        _asegurar_grimorio(m)                         # y su sistema tiene grimorio compartido en la carpeta de trabajo (Grimorios/)
        base = m["ruta"]
        DATOS = m["datos"]                            # None si el mundo no tiene mapa (es opcional)
        FICHAS = (DATOS.parent if DATOS else base / "Mapas") / "Fichas"
        ARTE = base / "Adjuntos/mapa-artistico.png"
        ENCUENTROS = base / "Encuentros"             # tablas de encuentros (Markdown con frontmatter hexmapa_terrenos)
        DIARIO = base / "Viajes/Diario de viaje.md"  # lo que pasa cada día, para los grupos sin campaña
        cargar()


def usar_carpeta(ruta) -> None:
    """Cambia la carpeta de trabajo (la madre de los mundos) y se queda en el mundo activo de la nueva, o en ninguno."""
    global PARTIDAS, VAULT
    with cerrojo:
        PARTIDAS = Path(ruta)
        VAULT = Path(os.environ.get("HEXMAPA_VAULT") or PARTIDAS.parent)


def mundo_inicial():
    env = os.environ.get("HEXMAPA_DATOS")
    if env:                                           # compatibilidad: un único proyecto indicado a mano
        d = Path(env)
        return {"id": d.parent.parent.name, "nombre": d.parent.parent.name, "sistema": mundos.SISTEMA_DEFECTO,
                "descripcion": "", "ruta": d.parent.parent, "datos": d}
    return mundos.activo(PARTIDAS)


def iniciar():
    usar_mundo(mundo_inicial())


def crear_mundo(nombre: str, sistema: str, descripcion: str, mapa: dict, origen=None):
    """Crea un mundo nuevo con su primer mapa en blanco y lo deja activo. Valida todo antes de crear carpetas."""
    ancho, alto, millas = int(mapa["ancho"]), int(mapa["alto"]), float(mapa["millas"])
    if not (4 <= ancho <= 200 and 4 <= alto <= 200) or not 0.05 <= millas <= 500:
        raise ValueError("tamaño o escala del mapa fuera de rango")
    if mapa.get("terreno", "grassland") not in TERRENOS:
        raise ValueError("terreno desconocido")
    m = mundos.crear(PARTIDAS, nombre, sistema, descripcion, origen)
    usar_mundo(m)
    with cerrojo:
        nuevo_mapa({**mapa, "titulo": mapa.get("titulo") or nombre})
        guardar()
    return m


def limites_fecha():
    """(nº de meses, máximo de días de un mes) del calendario del mundo activo: lo que puede valer una fecha."""
    cal = mundos.leer_calendario(MUNDO)
    return len(cal["meses"]), max(m["dias"] for m in cal["meses"])


def etiqueta_mundo():
    return re.sub(r"[^\w-]+", "-", (MUNDO or {}).get("nombre", "mundo").lower()).strip("-") or "mundo"


# ───────────────────────────────── geometría de la rejilla (columnas desplazadas: las impares bajan medio hex)
def nombre_hex(c, r):
    return f"{c + 1:02d}{r + 1:02d}"


def cubo(c, r):
    return c, r - (c - (c & 1)) // 2


def dentro_region(c, r):
    (x, z), (x0, z0) = cubo(c, r), cubo(RADIO, RADIO)
    return max(abs(x - x0), abs(z - z0), abs(x - x0 + z - z0)) <= RADIO


def centro(c, r):
    return 1.5 * c, math.sqrt(3) * (r + 0.5 * (c & 1))


def hex_en(x, y):
    c = round(x / 1.5)
    return c, round(y / math.sqrt(3) - 0.5 * (c & 1))


def vecino(c, r, angulo):
    """Hex vecino en la dirección más cercana a «angulo» (radianes, y hacia abajo)."""
    i = round((angulo - math.pi / 6) / (math.pi / 3)) % 6
    a = math.pi / 6 + i * math.pi / 3
    x, y = centro(c, r)
    return hex_en(x + math.sqrt(3) * math.cos(a), y + math.sqrt(3) * math.sin(a))


# ───────────────────────────────── proyecto
def cargar():
    if DATOS is None:                                          # sin mundo: nada que leer
        estado["datos"] = None
        return
    estado["datos"] = json.loads(DATOS.read_text(encoding="utf8"))
    estado["mtime"] = int(DATOS.stat().st_mtime * 1000)
    cambiado = migrar(estado["datos"])
    for m in estado["datos"]["mapas"]:
        if "trazos" not in m:                                  # v0.3: ríos y caminos
            m["trazos"], cambiado = [], True
        if "explorados" not in m:                              # v0.4: hexes ya explorados por el grupo
            m["explorados"], cambiado = [], True
        if "fronteras" not in m:                               # v0.7: lados de hex con frontera, "c,r,lado"
            m["fronteras"], cambiado = [], True
    d = estado["datos"]
    if "grupo" in d:                                           # v0.20: varios grupos; el que había pasa a ser el primero
        g = d.pop("grupo")
        v = d.get("viaje", {})
        d["grupos"] = [{"id": "g1", "nombre": "Grupo", "color": COLORES_GRUPO[0], "mr": v.get("mr", 12),
                        "forzada": v.get("forzada", False), **g}] if g else []
        cambiado = True
    if cambiado:
        guardar()


def guardar():
    COPIAS.mkdir(parents=True, exist_ok=True)
    if time.time() - estado["copia"] > 300 and DATOS.exists():          # una copia cada 5 minutos como mucho
        shutil.copy2(DATOS, COPIAS / f"{DATOS.stem}.{time.strftime('%Y%m%d-%H%M%S')}.json")
        estado["copia"] = time.time()
        for viejo in sorted(COPIAS.glob(f"{DATOS.stem}.*.json"))[:-50]:
            viejo.unlink()
    tmp = DATOS.with_suffix(".tmp")
    tmp.write_text(json.dumps(estado["datos"], ensure_ascii=False, separators=(",", ":")), encoding="utf8")
    os.replace(tmp, DATOS)
    estado["mtime"] = int(DATOS.stat().st_mtime * 1000)


def migrar(d):
    """De hexmapa/1 a hexmapa/2: niveles, escala y prefijo por mapa; las notas pasan a fichas .md."""
    if d.get("formato") == "hexmapa/2":
        return False
    millas = d.pop("millas", {})
    for m in d["mapas"]:
        m.setdefault("millas", millas.get(str(m["uid"]), 6))
        m.setdefault("nivel", 1 if m["millas"] >= 12 else 2 if m["millas"] >= 3 else 3)
        m.setdefault("prefijo", re.sub(r"\s*\(.*\)$", "", m["titulo"]).replace("Aethelgard - c", "C"))
        m.setdefault("padre", None)
        m.setdefault("forma", "rect")
    for m in d["mapas"]:
        for k, nota in m.pop("notas", {}).items():
            c, r = map(int, k.split(","))
            cuerpo = re.sub(r"Nota: (.+?)\s*$", r"Nota: [[\1]]", nota)
            escribir_ficha(m, c, r, {}, cuerpo)
    d["formato"] = "hexmapa/2"
    return True


def mapa(uid):
    for m in estado["datos"]["mapas"]:
        if m["uid"] == uid:
            return m
    raise ValueError(f"no existe el mapa {uid}")


def valido(m, c, r):
    return 0 <= c < m["ancho"] and 0 <= r < m["alto"] and m["terreno"][r][c] is not None


def crear_region(m, c, r):
    """Región de 37 subhexes a 1/6 de escala. Hereda el terreno del hex; los bordes se mezclan con los vecinos."""
    if m["nivel"] >= 3:
        raise ValueError("el nivel de detalle es el último (como en el d30)")
    k = f"{c},{r}"
    if k in m["enlaces"]:
        return m["enlaces"][k]
    base = m["terreno"][r][c]
    terreno = []
    for rr in range(2 * RADIO + 1):
        fila = []
        for cc in range(2 * RADIO + 1):
            if not dentro_region(cc, rr):
                fila.append(None)
                continue
            x, y = (a - b for a, b in zip(centro(cc, rr), centro(RADIO, RADIO)))
            anillo = round(math.hypot(x, y) / math.sqrt(3))
            t = base
            if anillo >= 2 and random.random() < (0.5 if anillo >= 3 else 0.2):
                vc, vr = vecino(c, r, math.atan2(y, x))
                if valido(m, vc, vr):
                    t = m["terreno"][vr][vc]
            fila.append(t)
        terreno.append(fila)
    d = estado["datos"]                                       # los uid no se reutilizan: las fichas van atadas a ellos
    uid = max([d.get("siguiente_uid", 0)] + [x["uid"] + 1 for x in d["mapas"]])
    d["siguiente_uid"] = uid + 1
    rotulo = m["textos"].get(k, "")
    nueva = {"uid": uid, "titulo": f"{m['prefijo']} {nombre_hex(c, r)}" + (f" · {rotulo}" if rotulo else ""),
             "prefijo": f"{m['prefijo']} {nombre_hex(c, r)} ·", "nivel": m["nivel"] + 1,
             "millas": round(m["millas"] / 6, 4), "padre": {"mapa": m["uid"], "c": c, "r": r}, "forma": "hex",
             "ancho": 2 * RADIO + 1, "alto": 2 * RADIO + 1, "terreno": terreno,
             "niebla": [f"{cc},{rr}" for rr in range(2 * RADIO + 1) for cc in range(2 * RADIO + 1)
                        if dentro_region(cc, rr)] if k in m["niebla"] else [],
             "iconos": {}, "textos": {}, "enlaces": {}, "trazos": trazos_region(m, c, r), "explorados": [], "fronteras": []}
    estado["datos"]["mapas"].append(nueva)
    m["enlaces"][k] = uid
    return uid


def serpentear(a, b):
    """Camino de hexes de a a b, al azar entre los vecinos que acercan y con algún paso de lado (no en línea recta)."""
    def axial(h):
        return cubo(*h)

    def offset(x, z):
        return [x, z + (x - (x & 1)) // 2]

    def dist(p, q):
        dx, dz = p[0] - q[0], p[1] - q[1]
        return max(abs(dx), abs(dz), abs(dx + dz))

    act, fin, camino, vistos, laterales = axial(a), axial(b), [list(a)], {axial(a)}, 2
    while act != fin:
        vecinos = [(act[0] + dx, act[1] + dz) for dx, dz in ((1, 0), (1, -1), (0, -1), (-1, 0), (-1, 1), (0, 1))]
        vecinos = [v for v in vecinos if v not in vistos and dentro_region(*offset(*v))]
        acercan = [v for v in vecinos if dist(v, fin) < dist(act, fin)]
        de_lado = [v for v in vecinos if dist(v, fin) == dist(act, fin) and v != fin       # sin rozar lo ya trazado
                   and not any(dist(v, h) == 1 for h in vistos if h != act)]
        if de_lado and laterales and dist(act, fin) > 1 and random.random() < 0.5:   # algún paso de lado: meandros
            act, laterales = random.choice(de_lado), laterales - 1
        else:
            act = random.choice(acercan)
        vistos.add(act)
        camino.append(offset(*act))
    return camino


def trazos_region(m, c, r):
    """Los ríos y caminos que cruzan el hex siguen dentro de su región: entran por el lado de donde vienen,
    pasan por el centro y salen por el lado hacia donde van (o nacen/acaban en el centro)."""
    centro_sub = centro(RADIO, RADIO)

    def radio_hacia(vecino_hex):
        if vecino_hex is None:
            return []
        (x0, y0), (x1, y1) = centro(c, r), centro(*vecino_hex)
        i = round((math.atan2(y1 - y0, x1 - x0) - math.pi / 6) / (math.pi / 3)) % 6
        a = math.pi / 6 + i * math.pi / 3
        return [list(hex_en(centro_sub[0] + k * math.sqrt(3) * math.cos(a), centro_sub[1] + k * math.sqrt(3) * math.sin(a)))
                for k in range(1, RADIO + 1)]

    out = []
    for t in m.get("trazos", []):
        pts = [tuple(p) for p in t["puntos"]]
        for i, p in enumerate(pts):
            if p != (c, r):
                continue
            antes = radio_hacia(pts[i - 1] if i > 0 else None)
            despues = radio_hacia(pts[i + 1] if i + 1 < len(pts) else None)
            puntos = serpentear(antes[-1], [RADIO, RADIO]) if antes else [[RADIO, RADIO]]
            if despues:
                puntos += serpentear([RADIO, RADIO], despues[-1])[1:]
            if len(puntos) >= 2:
                out.append({"id": len(out) + 1, "tipo": t["tipo"], "nombre": t.get("nombre", ""), "puntos": puntos})
    return out


def borrar_region(uid):
    m = mapa(uid)
    if not m.get("padre"):
        raise ValueError("solo se borran regiones (los mapas raíz no)")
    for hijo in [x for x in estado["datos"]["mapas"] if (x.get("padre") or {}).get("mapa") == uid]:
        borrar_region(hijo["uid"])
    p = m["padre"]
    padre = mapa(p["mapa"])
    padre["enlaces"].pop(f"{p['c']},{p['r']}", None)
    estado["datos"]["mapas"].remove(m)


def nuevo_mapa(v: dict):
    """Mapa raíz en blanco: tamaño, escala y terreno de partida; opcionalmente con mar alrededor y todo bajo la niebla."""
    ancho, alto = max(4, min(200, int(v["ancho"]))), max(4, min(200, int(v["alto"])))
    millas = max(0.05, min(500, float(v["millas"])))
    base = v.get("terreno", "grassland")
    if base not in TERRENOS:
        raise ValueError("terreno desconocido")
    titulo = str(v.get("titulo") or "").strip()[:80] or "Mapa nuevo"
    usados = {x["prefijo"] for x in estado["datos"]["mapas"]}
    prefijo, n = titulo, 2
    while prefijo in usados:                                   # las fichas .md se nombran con el prefijo: que no se repita
        prefijo, n = f"{titulo} {n}", n + 1
    borde = bool(v.get("borde"))
    terreno = [["ocean" if borde and (c in (0, ancho - 1) or r in (0, alto - 1)) else base for c in range(ancho)] for r in range(alto)]
    d = estado["datos"]
    uid = max([d.get("siguiente_uid", 0)] + [x["uid"] + 1 for x in d["mapas"]])
    d["siguiente_uid"] = uid + 1
    d["mapas"].append({"uid": uid, "titulo": titulo, "ancho": ancho, "alto": alto, "terreno": terreno,
                       "niebla": [f"{c},{r}" for r in range(alto) for c in range(ancho)] if v.get("niebla") else [],
                       "iconos": {}, "textos": {}, "enlaces": {}, "millas": millas, "nivel": 1, "prefijo": prefijo,
                       "padre": None, "forma": "rect", "trazos": [], "explorados": [], "fronteras": []})
    return uid


def borrar_mapa(uid):
    """Un mapa raíz con todas sus regiones; los enlaces de otros mapas hacia él se quitan. Las fichas .md se quedan."""
    m = mapa(uid)
    if m.get("padre"):
        return borrar_region(uid)
    if sum(1 for x in estado["datos"]["mapas"] if not x.get("padre")) <= 1:
        raise ValueError("es el único mapa: no se puede borrar")
    for hijo in [x for x in estado["datos"]["mapas"] if (x.get("padre") or {}).get("mapa") == uid]:
        borrar_region(hijo["uid"])
    for otro in estado["datos"]["mapas"]:
        for k in [k for k, e in otro["enlaces"].items() if e == uid]:
            otro["enlaces"].pop(k)
    estado["datos"]["mapas"].remove(m)


def aplicar(cambio: dict):
    m = mapa(int(cambio["mapa"]))
    op = cambio["op"]
    if op == "titulo":
        m["titulo"] = str(cambio["valor"]).strip()[:80] or m["titulo"]
        return None
    if op == "nuevo_mapa":
        return nuevo_mapa(cambio["valor"])
    if op in ("borrar_region", "borrar_mapa"):
        (borrar_region if op == "borrar_region" else borrar_mapa)(m["uid"])
        vivos = {x["uid"] for x in estado["datos"]["mapas"]}  # los grupos que estaban en lo borrado salen del mapa
        estado["datos"]["grupos"] = [g for g in estado["datos"].get("grupos", []) if g["mapa"] in vivos]
        return None
    if op == "viaje":                                          # velocidad del grupo, fecha, clima y condiciones del día
        v, actual = cambio["valor"], estado["datos"].get("viaje", {})
        max_mes, max_dia = limites_fecha()
        nuevo = {"mr": max(1, min(60, int(v.get("mr", actual.get("mr", 12))))),
                 "forzada": bool(v.get("forzada", actual.get("forzada", False))),
                 "dia": max(1, min(max_dia, int(v.get("dia", actual.get("dia", 1))))),
                 "mes": max(1, min(max_mes, int(v.get("mes", actual.get("mes", 1))))),
                 "anio": max(1, min(999999, int(v.get("anio", actual.get("anio", 1))))),
                 "clima": v.get("clima", actual.get("clima", "temperate")),
                 "condicion": v.get("condicion", actual.get("condicion", "normal")),
                 "tiempo": v.get("tiempo", actual.get("tiempo"))}
        nuevo["dia"] = min(nuevo["dia"], mundos.leer_calendario(MUNDO)["meses"][nuevo["mes"] - 1]["dias"])   # no más días de los que tiene ese mes
        if nuevo["clima"] not in CLIMAS or nuevo["condicion"] not in CONDICIONES:
            raise ValueError("clima o condición no válidos")
        t = nuevo["tiempo"]
        if t is not None:                                      # el último clima tirado: fecha, terreno y líneas [etiqueta, texto]
            nuevo["tiempo"] = {"fecha": str(t.get("fecha", ""))[:40], "terreno": str(t.get("terreno", ""))[:40],
                               "lineas": [[str(a)[:60], str(b)[:1500]] for a, b in (t.get("lineas") or [])][:8]}
        estado["datos"]["viaje"] = nuevo
        return None
    if op == "centrar_jugadores":                              # la pantalla de jugadores vuelve a encuadrar al grupo
        v, antes = cambio.get("valor") or {}, estado["datos"].get("centrar")
        n = (antes.get("n", 0) if isinstance(antes, dict) else int(antes or 0)) + 1
        estado["datos"]["centrar"] = {"n": n, "mapa": m["uid"], "cx": float(v.get("cx", 0)), "cy": float(v.get("cy", 0)),
                                      "ancho": max(1.0, float(v.get("ancho", 20)))}   # el encuadre del máster, en unidades de hex
        return None
    if op == "sin_grupo":
        ident = str((cambio.get("valor") or {}).get("id", ""))
        estado["datos"]["grupos"] = [g for g in estado["datos"].get("grupos", []) if g["id"] != ident]
        return None
    if op == "campana":                                        # grupos, fecha y clima de una campaña: en su CAMPANA.md
        v = cambio["valor"]
        cambios = {}
        if "grupos" in v:
            cambios["grupos"] = [str(g)[:10] for g in v["grupos"]][:10]
            for otra in campanas():                            # un grupo solo está en una campaña
                if otra["ruta"] != v["ruta"] and set(otra["grupos"]) & set(cambios["grupos"]):
                    escribir_campana(otra["ruta"], {"grupos": [g for g in otra["grupos"] if g not in cambios["grupos"]]})
        max_mes, max_dia = limites_fecha()
        if "dia" in v:
            cambios["dia"] = max(1, min(max_dia, int(v["dia"])))
        if "mes" in v:
            cambios["mes"] = max(1, min(max_mes, int(v["mes"])))
        if "anio" in v:
            cambios["anio"] = max(1, min(999999, int(v["anio"])))
        if "dia" in cambios and "mes" in cambios:
            cambios["dia"] = min(cambios["dia"], mundos.leer_calendario(MUNDO)["meses"][cambios["mes"] - 1]["dias"])
        if "clima" in v:
            if v["clima"] not in CLIMAS:
                raise ValueError("clima no válido")
            cambios["clima"] = v["clima"]
        escribir_campana(str(v["ruta"]), cambios)
        return None
    if op == "grupo_datos":                                    # nombre, color, velocidad y marcha forzada de un grupo
        v = cambio["valor"]
        g = next((g for g in estado["datos"].get("grupos", []) if g["id"] == str(v.get("id"))), None)
        if not g:
            raise ValueError("no existe ese grupo")
        if "nombre" in v:
            g["nombre"] = str(v["nombre"]).strip()[:40] or g["nombre"]
        if v.get("color") in COLORES_GRUPO:
            g["color"] = v["color"]
        if "mr" in v:
            g["mr"] = max(1, min(60, int(v["mr"])))
        if "forzada" in v:
            g["forzada"] = bool(v["forzada"])
        return None
    if op == "trazo":                                         # crea, cambia o (valor null) borra un río o camino
        ident = int(cambio["id"])
        m["trazos"] = [t for t in m["trazos"] if t["id"] != ident]
        v = cambio.get("valor")
        if v is not None:
            puntos = [[int(a), int(b)] for a, b in v["puntos"]][:3000]
            if v["tipo"] not in TRAZOS or len(puntos) < 2 or not all(valido(m, a, b) for a, b in puntos):
                raise ValueError("trazo no válido")
            m["trazos"].append({"id": ident, "tipo": v["tipo"], "nombre": str(v.get("nombre") or "").strip()[:80], "puntos": puntos})
        return None
    c, r = int(cambio.get("c", -1)), int(cambio.get("r", -1))
    k = f"{c},{r}"
    if not valido(m, c, r):
        raise ValueError("hex fuera del mapa")
    if op == "region":
        return crear_region(m, c, r)
    if op == "grupo":                                          # dónde está un grupo (si el id no existe, se crea)
        v, grupos = cambio.get("valor") or {}, estado["datos"].setdefault("grupos", [])
        ident = str(v.get("id") or "")
        g = next((g for g in grupos if g["id"] == ident), None)
        if not g:
            n = 1 + max([int(x["id"][1:]) for x in grupos if x["id"][1:].isdigit()] + [0])
            usados = {x["color"] for x in grupos}
            g = {"id": f"g{n}", "nombre": str(v.get("nombre") or f"Grupo {n}").strip()[:40],
                 "color": next((col for col in COLORES_GRUPO if col not in usados), COLORES_GRUPO[0]), "mr": 12, "forzada": False}
            grupos.append(g)
        g.update({"mapa": m["uid"], "c": c, "r": r})
        return g["id"]
    if op == "frontera":                                       # lado i (0-5) del hex; el cliente lo da ya normalizado
        lado = int(cambio["i"])
        if not 0 <= lado < 6:
            raise ValueError("lado no válido")
        conjunto = set(m["fronteras"])
        (conjunto.add if cambio["valor"] else conjunto.discard)(f"{k},{lado}")
        m["fronteras"] = sorted(conjunto)
        return None
    if op == "terreno":
        if cambio["valor"] not in TERRENOS:
            raise ValueError("terreno desconocido")
        m["terreno"][r][c] = cambio["valor"]
    elif op in ("niebla", "explorado"):
        lista = "niebla" if op == "niebla" else "explorados"
        conjunto = set(m[lista])
        (conjunto.add if cambio["valor"] else conjunto.discard)(k)
        m[lista] = sorted(conjunto)
    elif op in ("iconos", "textos"):
        v = cambio["valor"]
        v = [str(i)[:40] for i in (v or [])][:4] if op == "iconos" else str(v or "").strip()[:80]
        if v:
            m[op][k] = v
        else:
            m[op].pop(k, None)
    elif op == "enlace":
        if cambio["valor"] is None:
            m["enlaces"].pop(k, None)
        else:
            mapa(int(cambio["valor"]))
            m["enlaces"][k] = int(cambio["valor"])
    else:
        raise ValueError(f"operación desconocida: {op}")
    if op in ("terreno", "textos") and (m["uid"], k) in indice_fichas():
        escribir_ficha(m, c, r, {}, None)                     # mantiene al día el frontmatter
    return None


# ───────────────────────────────── fichas Markdown
def leer_md(ruta: Path):
    texto = ruta.read_text(encoding="utf8")
    if texto.startswith("---\n"):
        fin = texto.find("\n---", 4)
        if fin > 0:
            try:
                fm = yaml.safe_load(texto[4:fin]) or {}
            except yaml.YAMLError:
                fm = {}
            return (fm if isinstance(fm, dict) else {}), texto[fin + 4:].lstrip("\n")
    return {}, texto


def indice_fichas():
    """(uid, "c,r") → (ruta, frontmatter, cuerpo), releyendo solo lo que cambió."""
    vistos, indice = set(), {}
    if FICHAS.exists():
        for ruta in FICHAS.rglob("*.md"):
            mt = ruta.stat().st_mtime
            vistos.add(ruta)
            if cache_fichas.get(ruta, (None,))[0] != mt:
                fm, cuerpo = leer_md(ruta)
                cache_fichas[ruta] = (mt, str(fm.get("hexmapa", "")), fm, cuerpo)
            _, ident, fm, cuerpo = cache_fichas[ruta]
            if re.fullmatch(r"\d+:\d+,\d+", ident):
                uid, k = ident.split(":")
                indice[(int(uid), k)] = (ruta, fm, cuerpo)
    for ruta in set(cache_fichas) - vistos:
        del cache_fichas[ruta]
    return indice


def mtime_fichas():
    return max((int(p.stat().st_mtime * 1000) for p in FICHAS.rglob("*.md")), default=0) if FICHAS.exists() else 0


def escribir_ficha(m, c, r, campos: dict, cuerpo):
    """Crea o actualiza la ficha del hex. Los campos vacíos se quitan; el resto del frontmatter se respeta."""
    k = f"{c},{r}"
    actual = indice_fichas().get((m["uid"], k))
    if actual:
        ruta, fm, cuerpo_viejo = actual
        fm = dict(fm)
    else:
        if not cuerpo and not any(campos.values()):
            return None                                        # nada que guardar: no se crea un fichero vacío
        ruta, fm, cuerpo_viejo = FICHAS / f"{m['prefijo']} {nombre_hex(c, r)}.md", {}, ""
    rotulo = m["textos"].get(k, "")
    gestion = {"hexmapa": f"{m['uid']}:{k}", "mapa": m["titulo"], "hex": nombre_hex(c, r),
               "nivel": NIVELES.get(m["nivel"], m["nivel"]), "escala": f"{m['millas']:g} millas",
               "terreno": TERRENOS.get(m["terreno"][r][c], m["terreno"][r][c])}
    if m.get("padre"):
        p = m["padre"]
        sup = indice_fichas().get((p["mapa"], f"{p['c']},{p['r']}"))
        padre = mapa(p["mapa"])
        nombre_sup = sup[0].stem if sup else f"{padre['prefijo']} {nombre_hex(p['c'], p['r'])}"
        gestion["dentro_de"] = f"[[{nombre_sup}]]"
    nuevo = {**gestion}
    for clave, valor in fm.items():
        if clave not in gestion and clave not in ("rotulo", "aliases"):
            nuevo[clave] = valor
    if rotulo:
        nuevo["rotulo"] = rotulo
        alias = [a for a in (fm.get("aliases") or []) if a != fm.get("rotulo")]
        nuevo["aliases"] = [rotulo] + [a for a in alias if a != rotulo]
    elif fm.get("aliases"):
        nuevo["aliases"] = [a for a in fm["aliases"] if a != fm.get("rotulo")] or None
    for clave in CAMPOS_FICHA:
        if clave not in campos:
            continue
        if clave == "lugares":                                 # lista de títulos de las secciones de lugares
            nuevo[clave] = [str(x).strip()[:200] for x in (campos[clave] or []) if str(x).strip()][:40] or None
        else:
            nuevo[clave] = str(campos[clave] or "").strip()[:300] or None
    nuevo.setdefault("tags", [f"{etiqueta_mundo()}/hex"])
    nuevo = {a: b for a, b in nuevo.items() if b not in (None, "", [])}
    texto = "---\n" + yaml.safe_dump(nuevo, allow_unicode=True, sort_keys=False, width=200) + "---\n\n" + \
        (cuerpo_viejo if cuerpo is None else str(cuerpo)[:50000]).strip() + "\n"
    ruta.parent.mkdir(parents=True, exist_ok=True)
    if ruta.exists() and ruta.read_text(encoding="utf8") == texto:
        return ruta
    tmp = ruta.with_name("." + ruta.name + ".tmp")
    tmp.write_text(texto, encoding="utf8")
    os.replace(tmp, ruta)
    return ruta


def resumen_fichas():
    out = {}
    for (uid, k), (ruta, fm, cuerpo) in indice_fichas().items():
        texto = re.sub(r"\[\[([^\]|]+\|)?([^\]]+)\]\]", r"\2", re.sub(r"[#*_>`]", "", cuerpo)).strip()
        out.setdefault(str(uid), {})[k] = {"nombre": ruta.stem, "resumen": " ".join(texto.split())[:220],
                                           **{c: (fm[c] if isinstance(fm[c], list) else str(fm[c])) for c in CAMPOS_FICHA if fm.get(c)}}
    return out


def obsidian(ruta: Path):
    rel = ruta.relative_to(VAULT).with_suffix("")
    return f"obsidian://open?vault={quote(VAULT.name)}&file={quote(str(rel))}"


def tablas_encuentros():
    out = []
    for ruta in sorted(ENCUENTROS.glob("*.md")):
        fm, cuerpo = leer_md(ruta) or ({}, "")
        filas = []
        for linea in cuerpo.splitlines():                      # filas «| 2 | Lobo | 2d6 | notas |» (la primera celda, la tirada)
            celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
            if len(celdas) >= 2 and re.fullmatch(r"\d+(-\d+)?", celdas[0]):
                a, _, b = celdas[0].partition("-")
                filas.append({"de": int(a), "a": int(b or a), "encuentro": celdas[1], "numero": celdas[2] if len(celdas) > 2 else "",
                              "notas": celdas[3] if len(celdas) > 3 else ""})
        out.append({"nombre": ruta.stem, "obsidian": obsidian(ruta), "terrenos": fm.get("hexmapa_terrenos") or [],
                    "niebla": bool(fm.get("hexmapa_niebla")), "filas": filas})
    return out


def campanas():
    out = []
    for ruta in (mundos.campanas_de(PARTIDAS, MUNDO) if MUNDO else []):
        fm = (leer_md(ruta) or ({}, ""))[0]
        out.append({"ruta": str(ruta.relative_to(PARTIDAS)), "nombre": ruta.parent.name, "obsidian": obsidian(ruta),
                    "diario": obsidian(diario_de(ruta.parent)), "diario_rel": en_mundo(diario_de(ruta.parent)),
                    "grupos": [str(g) for g in (fm.get("hexmapa_grupos") or [])], "dia": fm.get("hexmapa_dia"),
                    "mes": fm.get("hexmapa_mes"), "anio": fm.get("hexmapa_anio"), "clima": fm.get("hexmapa_clima")})
    return out


def ruta_campana(rel: str) -> Path:
    ruta = (PARTIDAS / rel).resolve()
    if ruta.name != "CAMPANA.md" or PARTIDAS.resolve() not in ruta.parents or not ruta.is_file():
        raise ValueError("campaña no válida")
    if MUNDO is None or ruta not in {c.resolve() for c in mundos.campanas_de(PARTIDAS, MUNDO)}:
        raise ValueError("esa campaña no es de este mundo")
    return ruta


def escribir_campana(rel: str, cambios: dict):
    """Solo toca las claves hexmapa_* del frontmatter; si la nota no tiene frontmatter, se le pone uno. El texto no se toca."""
    ruta = ruta_campana(rel)
    texto = ruta.read_text(encoding="utf8")
    fm_lineas, cuerpo = [], texto
    if texto.startswith("---\n") and (fin := texto.find("\n---", 4)) > 0:
        fm_lineas, cuerpo = texto[4:fin].split("\n"), texto[fin + 4:].lstrip("\n")
    actual = (leer_md(ruta) or ({}, ""))[0]
    nuevo = {k: v for k, v in actual.items() if k.startswith("hexmapa_")}
    nuevo.update({f"hexmapa_{k}": v for k, v in cambios.items()})
    limpio, saltar = [], False                                 # quita también los elementos de lista de las claves hexmapa_
    for l in fm_lineas:
        if re.match(r"hexmapa_\w+:", l):
            saltar = True
            continue
        if saltar and re.match(r"\s*- ", l):
            continue
        saltar = False
        limpio.append(l)
    extra = yaml.safe_dump({k: v for k, v in nuevo.items() if v is not None}, allow_unicode=True, sort_keys=False).strip()
    fm = "\n".join([l for l in limpio if l.strip()] + ([extra] if extra and extra != "{}" else []))
    tmp = ruta.with_suffix(".tmp")
    tmp.write_text(f"---\n{fm}\n---\n\n{cuerpo}", encoding="utf8")
    os.chmod(tmp, 0o664)
    os.replace(tmp, ruta)


def crear_campana(nombre: str, grupo: str = "", descripcion: str = ""):
    """Campaña nueva dentro del mundo activo (Campañas/<nombre>/CAMPANA.md) con un grupo propio en el centro de su primer mapa:
    así varias campañas comparten mundo y cada una lleva su grupo, su fecha y su diario."""
    if MUNDO is None:
        raise ValueError("no hay ningún mundo activo")
    carpeta = MUNDO["ruta"] / "Campañas" / mundos.nombre_de_carpeta(nombre)
    if carpeta.exists():
        raise ValueError("ya existe una campaña con ese nombre")
    nombre = str(nombre).strip()
    ids_grupo = []
    with cerrojo:
        d = estado["datos"]
        raices = [m for m in d["mapas"] if not m.get("padre")]
        if raices:
            grupos = d.setdefault("grupos", [])
            usados = {g["id"] for g in grupos}
            n = 1
            while f"g{n}" in usados:
                n += 1
            m = raices[0]
            grupos.append({"id": f"g{n}", "nombre": (grupo or "").strip()[:60] or f"Grupo de {nombre}"[:60],
                           "color": COLORES_GRUPO[len(grupos) % len(COLORES_GRUPO)], "mr": 12, "forzada": False,
                           "mapa": m["uid"], "c": m["ancho"] // 2, "r": m["alto"] // 2})
            ids_grupo = [f"g{n}"]
            guardar()
    cabecera = yaml.safe_dump({"tipo": "campaña", "mundo": MUNDO["nombre"], "hexmapa_grupos": ids_grupo, "hexmapa_dia": 1,
                               "hexmapa_mes": 1, "hexmapa_anio": 1, "hexmapa_clima": "temperate"}, allow_unicode=True, sort_keys=False)
    cuerpo = f"---\n{cabecera}---\n\n# {nombre}\n\n{descripcion.strip()}\n\n## Premisa\n\n## Grupo\n\n## Sesiones\n- [ ] \n"
    carpeta.mkdir(parents=True)
    destino = carpeta / "CAMPANA.md"
    tmp = destino.with_suffix(".tmp")
    tmp.write_text(cuerpo, encoding="utf8")
    os.chmod(tmp, 0o664)
    os.replace(tmp, destino)
    return {"ruta": str(destino.relative_to(PARTIDAS)), "nombre": carpeta.name, "grupos": ids_grupo}


DIARIO_NOMBRE, DIARIO_ANTES = "Diario de campaña.md", "Diario de viaje.md"


def en_mundo(ruta: Path) -> str:
    """La ruta dentro del mundo activo, para abrirla en Campaña de O.R.C.O. («» si está fuera o aún no existe)."""
    if not (MUNDO and MUNDO["ruta"] in ruta.parents and ruta.is_file()):    # sin diario todavía: el Mapa avisa
        return ""
    return ruta.relative_to(MUNDO["ruta"]).as_posix()


def diario_de(carpeta: Path) -> Path:
    """El diario de una campaña. El de antes («Diario de viaje.md») pasa a llamarse «Diario de campaña.md» la primera vez,
    y los [[Diario de viaje]] de las notas de la campaña se cambian con él."""
    nuevo, viejo = carpeta / DIARIO_NOMBRE, carpeta / DIARIO_ANTES
    if viejo.is_file() and not nuevo.exists():
        os.replace(viejo, nuevo)
        texto = nuevo.read_text(encoding="utf8")
        if texto.startswith("# Diario de viaje"):
            nuevo.write_text("# Diario de campaña" + texto[len("# Diario de viaje"):], encoding="utf8")
        for nota in carpeta.rglob("*.md"):
            try:
                texto = nota.read_text(encoding="utf8")
            except OSError:
                continue
            cambiado = re.sub(r"\[\[Diario de viaje(?=[\]|#])", "[[Diario de campaña", texto)
            if cambiado != texto:
                nota.write_text(cambiado, encoding="utf8")
    return nuevo


def apuntar_diario(texto: str, campana: str = "", fecha: str = ""):
    """Añade una entrada al diario de la campaña (o al general del mundo, sin campaña). Con `fecha`, la entrada va bajo
    «## <fecha>»: si el último día apuntado es otro, se abre su cabecera."""
    destino = diario_de(ruta_campana(campana).parent) if campana else DIARIO
    destino.parent.mkdir(parents=True, exist_ok=True)
    previo = destino.read_text(encoding="utf8") if destino.exists() else ""
    with open(destino, "a", encoding="utf8") as f:
        if not previo:
            f.write("# Diario de campaña\n\nLo apunta el Mapa: «Tirar el día», el clima, los lugares nuevos, las regiones pobladas "
                    "y lo que se tira en el panel Viaje. Lo de arriba es lo más antiguo.\n")
        fecha = re.sub(r"\s+", " ", str(fecha or "")).strip()[:120]
        dias = re.findall(r"^## (.+)$", previo, re.M)
        if fecha and (not dias or dias[-1].strip() != fecha):
            f.write(f"\n## {fecha}\n")
        f.write("\n" + texto.strip() + "\n")
    os.chmod(destino, 0o664)


def version():
    return max(estado["mtime"], mtime_fichas())


# ───────────────────────────────── HTTP
class App(BaseHTTPRequestHandler):
    def responder(self, codigo, cuerpo, tipo="application/json; charset=utf-8"):
        datos = cuerpo if isinstance(cuerpo, bytes) else json.dumps(cuerpo, ensure_ascii=False).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(datos)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(datos)

    def _sin_datos(self):
        if MUNDO:                                                # hay mundo, pero sin mapa: el mapa es opcional
            return {"error": f"«{MUNDO['nombre']}» no tiene mapa: es opcional. Para tenerlo, crea Mapas/{MUNDO['ruta'].name}-hex.json", "sinMapa": True}
        return {"error": "no hay ningún mundo activo", "sinMundo": True}

    def al_dia(self):
        if DATOS is not None and DATOS.stat().st_mtime * 1000 > estado["mtime"] + 1:      # alguien lo cambió en el vault
            cargar()

    def do_GET(self):
        url = urlparse(self.path)
        ruta, q = url.path, parse_qs(url.query)
        if ruta.startswith("/api/") and estado["datos"] is None:
            return self.responder(409, self._sin_datos())
        if ruta == "/api/proyecto":
            with cerrojo:
                self.al_dia()
                return self.responder(200, {"version": version(), "app": VERSION, **estado["datos"],
                                            "mundo": {k: MUNDO[k] for k in ("id", "nombre", "sistema")}, "calendario": mundos.leer_calendario(MUNDO),
                                            "fichas": resumen_fichas(),
                                            "arte": {"url": "arte.png", **ARTE_REJILLA} if MOSTRAR_ARTE and ARTE.is_file() else None})
        if ruta == "/api/calendario":
            return self.responder(200, {"calendario": mundos.leer_calendario(MUNDO), "plantillas": mundos.PLANTILLAS_CALENDARIO})
        if ruta == "/api/version":
            return self.responder(200, {"version": max(int(DATOS.stat().st_mtime * 1000), mtime_fichas())})
        if ruta == "/api/ficha":
            with cerrojo:
                self.al_dia()
                try:
                    m = mapa(int(q["mapa"][0]))
                    c, r = map(int, q["hex"][0].split(","))
                except (KeyError, ValueError) as e:
                    return self.responder(400, {"error": str(e)})
                f = indice_fichas().get((m["uid"], f"{c},{r}"))
                ruta_md = f[0] if f else FICHAS / f"{m['prefijo']} {nombre_hex(c, r)}.md"
                campana = ruta_md.relative_to(MUNDO["ruta"]).as_posix() if MUNDO["ruta"] in ruta_md.parents else ""   # para abrirla en O.R.C.O.
                return self.responder(200, {"existe": bool(f), "nombre": ruta_md.stem, "obsidian": obsidian(ruta_md), "campana": campana,
                                            "frontmatter": f[1] if f else {}, "cuerpo": f[2] if f else ""})
        if ruta == "/api/campanas":
            return self.responder(200, {"campanas": campanas()})
        if ruta == "/api/encuentros":
            return self.responder(200, {"tablas": tablas_encuentros(), "diario": obsidian(DIARIO), "diario_rel": en_mundo(DIARIO)})
        if ruta.startswith("/d30/") and D30_FICHERO.fullmatch(ruta[5:]) and (D30 / ruta[5:]).is_file():
            tipo = {"js": "text/javascript", "css": "text/css", "html": "text/html"}[ruta.rsplit(".", 1)[1]]
            return self.responder(200, (D30 / ruta[5:]).read_bytes(), tipo + "; charset=utf-8")
        if ruta == "/arte.png" and ARTE.is_file():
            return self.responder(200, ARTE.read_bytes(), "image/png")
        if ruta in ("/", "/index.html", "/jugadores"):
            return self.responder(200, (AQUI / "static/index.html").read_bytes(), "text/html; charset=utf-8")
        self.responder(404, {"error": "no existe"})

    def do_POST(self):
        ruta = self.path.split("?")[0]
        if estado["datos"] is None:
            return self.responder(409, self._sin_datos())
        if ruta == "/api/calendario":
            largo = int(self.headers.get("Content-Length") or 0)
            if not 0 < largo <= 200_000:
                return self.responder(400, {"error": "cuerpo vacío o demasiado grande"})
            try:
                with cerrojo:
                    guardado = mundos.guardar_calendario(MUNDO, json.loads(self.rfile.read(largo)).get("calendario"))
            except (ValueError, KeyError, TypeError, AttributeError) as e:
                return self.responder(400, {"error": str(e)})
            return self.responder(200, {"calendario": guardado})
        if ruta == "/api/diario":
            largo = int(self.headers.get("Content-Length") or 0)
            if not 0 < largo <= 200_000:
                return self.responder(400, {"error": "cuerpo vacío o demasiado grande"})
            cuerpo = json.loads(self.rfile.read(largo))
            try:
                apuntar_diario(str(cuerpo.get("texto", ""))[:100_000], str(cuerpo.get("campana") or ""), str(cuerpo.get("fecha") or ""))
            except ValueError as e:
                return self.responder(400, {"error": str(e)})
            return self.responder(200, {"ok": True, "diario": obsidian(DIARIO)})
        if ruta not in ("/api/cambios", "/api/fichas"):
            return self.responder(404, {"error": "no existe"})
        largo = int(self.headers.get("Content-Length") or 0)
        if not 0 < largo <= 4_000_000:
            return self.responder(400, {"error": "cuerpo vacío o demasiado grande"})
        try:
            lote = json.loads(self.rfile.read(largo))
            with cerrojo:
                self.al_dia()
                if ruta == "/api/fichas":
                    for f in lote:
                        m = mapa(int(f["mapa"]))
                        c, r = map(int, str(f["hex"]).split(","))
                        if not valido(m, c, r):
                            raise ValueError("hex fuera del mapa")
                        escribir_ficha(m, c, r, {k: v for k, v in (f.get("campos") or {}).items() if k in CAMPOS_FICHA},
                                       f.get("cuerpo"))
                    return self.responder(200, {"version": version(), "fichas": resumen_fichas()})
                resultados = [aplicar(cambio) for cambio in lote]
                guardar()
                return self.responder(200, {"version": version(), "resultados": resultados})
        except (ValueError, KeyError, TypeError) as e:
            return self.responder(400, {"error": str(e)})

    def log_message(self, fmt, *a):
        if self.command == "POST":
            print(f"{self.command} {self.path} -> {a[1] if len(a) > 1 else ''}", flush=True)


if __name__ == "__main__":
    iniciar()
    print(f"Hexmapa v{VERSION} en http://127.0.0.1:5310 · {DATOS}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 5310), App).serve_forever()
