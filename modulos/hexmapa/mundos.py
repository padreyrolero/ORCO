"""Mundos de O.R.C.O.: carpetas con su propio mapa, fichas, encuentros, bestiario y campañas, dentro de una carpeta madre.

La carpeta madre es ORCO_CAMPANAS (en .env). Un mundo es cualquier carpeta de dentro que tenga un `MUNDO.md` (su marca, con el
nombre y el sistema de juego) o, como antes, un mapa `Mapas/<algo>-hex.json`. El mapa es opcional: un mundo puede ser solo
fichas, campañas y notas.

    ---
    nombre: Aethelgard
    sistema: adnd2e
    descripcion: Un continente de niebla y sal.
    ---

El mundo activo se guarda en instance/mundo_activo.json y lo comparten el Mapa, la Mesa y la pantalla de jugadores.
Este módulo no depende de Flask: lo usan el servidor de Hexmapa y las rutas de O.R.C.O.
"""
import json
import re
import shutil
import time
from pathlib import Path

import yaml

try:                                                 # los sistemas de juego (biblioteca y copia de cada mundo) son de O.R.C.O.
    from systems import cargador as _sistemas
except ImportError:                                  # Hexmapa arrancado suelto: solo AD&D 2e, sin copia en el mundo
    _sistemas = None

SISTEMAS = {"adnd2e": "AD&D 2.ª edición"}          # sin O.R.C.O.; con él, los de la biblioteca (sistemas())
SISTEMA_DEFECTO = "adnd2e"
PROFUNDIDAD = 3                                      # hasta cuántos niveles de carpetas por debajo de la madre se buscan mundos
IGNORADAS = {".obsidian", ".trash", ".git", "__pycache__", "node_modules"}
SUBCARPETAS = ("Mapas", "Mapas/Fichas", "Encuentros", "Bestiario", "PJ", "PNJ", "Campañas")
PISTAS = ("Mapas", "Encuentros", "Bestiario", "PJ", "PNJ", "Campañas", "Sistema")   # carpetas propias de un mundo: con dos, huele a mundo
ESTADO = Path(__file__).resolve().parents[2] / "instance" / "mundo_activo.json"


def _frontmatter(ruta: Path) -> dict:
    try:
        texto = ruta.read_text(encoding="utf-8")
    except OSError:
        return {}
    m = re.match(r"^---\s*\n(.*?)\n---\s*(\n|$)", texto, re.S)
    try:
        datos = yaml.safe_load(m.group(1)) if m else {}
    except yaml.YAMLError:
        return {}
    return datos if isinstance(datos, dict) else {}


def sistemas(raiz: Path | None = None) -> dict:
    """{id: nombre} de los sistemas de la biblioteca (los del usuario en <madre>/Sistemas y los de serie)."""
    if _sistemas is None:
        return dict(SISTEMAS)
    return {sid: s["short_name"] for sid, s in _sistemas.biblioteca(raiz).items()} or dict(SISTEMAS)


def asegurar_sistema(mundo: dict, raiz: Path | None = None, origen: Path | None = None) -> None:
    """Que el mundo tenga su copia del sistema en Sistema/ (la primera vez se copia de la biblioteca: `origen` si se da)."""
    if _sistemas is None or not mundo:
        return
    try:
        if _sistemas.asegurar_copia(mundo["ruta"], mundo["sistema"], raiz, origen) is None:
            print(f"O.R.C.O.: no hay en la biblioteca un sistema «{mundo['sistema']}» para copiar en {mundo['ruta']}")
    except OSError as e:
        print(f"O.R.C.O.: no se pudo copiar el sistema en {mundo['ruta']}: {e}")


def migrar_bestiario(mundo: dict, raiz: Path | None = None) -> None:
    """Si el Bestiario/ del mundo solo tiene el JSON de antes, crea un .md por criatura (una vez; el JSON se queda)."""
    if _sistemas is None or not mundo:
        return
    from systems import bestiario
    sistema = _sistemas.del_mundo(mundo["ruta"]) or _sistemas.biblioteca(raiz).get(mundo["sistema"])
    if not sistema:
        return
    hoja = sistema["sheets"]["criatura"]
    try:
        n = bestiario.migrar(mundo["ruta"] / hoja["folder"], hoja)
    except OSError as e:
        print(f"O.R.C.O.: no se pudo pasar el bestiario de {mundo['nombre']} a fichas: {e}", flush=True)
        return
    if n:
        print(f"O.R.C.O.: bestiario de {mundo['nombre']}: {n} criaturas pasadas del JSON a fichas .md", flush=True)


def nombre_sistema(mundo: dict, raiz: Path | None = None) -> str:
    """El nombre del sistema con el que juega el mundo: el de su copia, si la tiene."""
    if _sistemas is not None:
        propio = _sistemas.del_mundo(mundo["ruta"])
        if propio:
            return propio["short_name"]
    return sistemas(raiz).get(mundo["sistema"], mundo["sistema"])


def _datos_de(carpeta: Path):
    """El JSON del mapa del mundo: el que lleva el nombre de la carpeta si hay varios."""
    candidatos = sorted((carpeta / "Mapas").glob("*-hex.json")) if (carpeta / "Mapas").is_dir() else []
    if not candidatos:
        return None
    por_nombre = [c for c in candidatos if c.name.lower().startswith(carpeta.name.lower())]
    return (por_nombre or candidatos)[0]


def _como_mundo(raiz: Path, carpeta: Path) -> dict | None:
    datos = _datos_de(carpeta)                                # None si el mundo no tiene mapa
    if datos is None and not (carpeta / "MUNDO.md").is_file():
        return None
    fm = _frontmatter(carpeta / "MUNDO.md")
    sistema = fm.get("sistema") if fm.get("sistema") in sistemas(raiz) else SISTEMA_DEFECTO
    return {"id": carpeta.relative_to(raiz).as_posix(), "nombre": str(fm.get("nombre") or carpeta.name),
            "sistema": sistema, "descripcion": str(fm.get("descripcion") or ""), "ruta": carpeta, "datos": datos}


def listar(raiz: Path) -> list[dict]:
    """Los mundos que hay bajo la carpeta madre, ordenados por nombre."""
    raiz, mundos = Path(raiz), []

    def buscar(carpeta: Path, nivel: int):
        if nivel > PROFUNDIDAD:
            return
        try:
            hijos = sorted(p for p in carpeta.iterdir() if p.is_dir() and p.name not in IGNORADAS and not p.name.startswith("."))
        except OSError:
            return
        for hijo in hijos:
            m = _como_mundo(raiz, hijo)
            if m:
                mundos.append(m)                          # un mundo no contiene otros: no se mira dentro
            elif not hijo.name.lower().startswith("archivo"):
                buscar(hijo, nivel + 1)

    if raiz.is_dir():
        buscar(raiz, 1)
    return sorted(mundos, key=lambda m: m["nombre"].lower())


def avisos(raiz: Path) -> list[dict]:
    """Carpetas que parecen un mundo pero no lo son (no tienen MUNDO.md ni mapa): [{"id", "nombre", "pistas"}].
    Se ofrecen en la pantalla de mundos para convertirlas con un clic (adoptar)."""
    raiz, salida, mundos_ = Path(raiz), [], {m["ruta"] for m in listar(raiz)}

    def buscar(carpeta: Path, nivel: int):
        if nivel > PROFUNDIDAD:
            return
        try:
            hijos = sorted(p for p in carpeta.iterdir() if p.is_dir() and p.name not in IGNORADAS and not p.name.startswith("."))
        except OSError:
            return
        for hijo in hijos:
            if hijo in mundos_ or hijo.name.lower().startswith("archivo"):
                continue                                      # un mundo no contiene otros; los archivos viejos no se avisan
            pistas = [n for n in PISTAS if (hijo / n).is_dir()]
            if len(pistas) >= 2 and not any(m in hijo.parents for m in mundos_):
                salida.append({"id": hijo.relative_to(raiz).as_posix(), "nombre": hijo.name, "pistas": pistas})
            else:
                buscar(hijo, nivel + 1)

    if raiz.is_dir():
        buscar(raiz, 1)
    return salida


def adoptar(raiz: Path, id_: str, sistema: str = SISTEMA_DEFECTO, origen: Path | None = None) -> dict:
    """Convierte una carpeta que parece un mundo en uno de verdad: le pone MUNDO.md y las subcarpetas que falten."""
    raiz = Path(raiz)
    carpeta = (raiz / id_).resolve()
    if raiz.resolve() not in carpeta.parents or not carpeta.is_dir():
        raise ValueError("esa carpeta no está en la carpeta de trabajo")
    if (carpeta / "MUNDO.md").exists() or _datos_de(carpeta):
        raise ValueError("esa carpeta ya es un mundo")
    if sistema not in sistemas(raiz):
        raise ValueError("sistema desconocido")
    for sub in SUBCARPETAS:
        if sub != "Mapas/Fichas":                             # sin mapa no hace falta la carpeta de fichas de hexes
            (carpeta / sub).mkdir(parents=True, exist_ok=True)
    cabecera = yaml.safe_dump({"nombre": carpeta.name, "sistema": sistema, "descripcion": ""}, allow_unicode=True, sort_keys=False)
    (carpeta / "MUNDO.md").write_text(f"---\n{cabecera}---\n\n# {carpeta.name}\n\nNotas del mundo.\n", encoding="utf-8")
    mundo = _como_mundo(raiz, carpeta)
    asegurar_sistema(mundo, raiz, origen)
    return mundo


def buscar_mundo(raiz: Path, id_: str) -> dict | None:
    return next((m for m in listar(raiz) if m["id"] == id_), None)


def activo(raiz: Path) -> dict | None:
    """El mundo activo: el guardado si sigue existiendo; si no, el primero que haya (o ninguno)."""
    mundos = listar(raiz)
    try:
        guardado = json.loads(ESTADO.read_text(encoding="utf-8")).get("id")
    except (OSError, ValueError):
        guardado = None
    return next((m for m in mundos if m["id"] == guardado), mundos[0] if mundos else None)


def fijar_activo(id_: str) -> None:
    ESTADO.parent.mkdir(parents=True, exist_ok=True)
    ESTADO.write_text(json.dumps({"id": id_}, ensure_ascii=False), encoding="utf-8")


def campanas_de(raiz: Path, mundo: dict) -> list[Path]:
    """Los CAMPANA.md de un mundo: los que declaran `mundo:` con su nombre (o id) y, si no declaran ninguno, los que están dentro de su carpeta."""
    raiz, resultado = Path(raiz), []
    for ruta in sorted(raiz.rglob("CAMPANA.md")):
        partes = ruta.relative_to(raiz).parts
        if any(p.lower().startswith("archivo") or p in IGNORADAS for p in partes):
            continue                                           # «Archivo 5e» y similares: campañas viejas
        declara = _frontmatter(ruta).get("mundo")
        if (str(declara) in (mundo["nombre"], mundo["id"])) if declara is not None else (mundo["ruta"] in ruta.parents):
            resultado.append(ruta)
    return resultado


# ───────────────────────────────── calendario del mundo (Calendario.json en su carpeta)
MESES_GREGORIANO = [("Enero", 31), ("Febrero", 28), ("Marzo", 31), ("Abril", 30), ("Mayo", 31), ("Junio", 30),
                    ("Julio", 31), ("Agosto", 31), ("Septiembre", 30), ("Octubre", 31), ("Noviembre", 30), ("Diciembre", 31)]
CALENDARIO_GREGORIANO = {
    "nombre": "Calendario común",
    "meses": [{"nombre": n, "dias": d, "equiv": i + 1, "estacion": "", "etiqueta": ""} for i, (n, d) in enumerate(MESES_GREGORIANO)],
    "semana": ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"],
    "lunas": [{"nombre": "Luna", "ciclo": 29.53, "fase0": 0, "color": "#d9dde6"}],
    "soles": [{"nombre": "Sol", "color": "#ffc94d"}],
}
_AETH_MESES = [("Despertar", "primavera temprana", 4, "del"), ("Cambio", "primavera tardía", 6, "del"), ("Siembra", "verano temprano", 7, "de la"),
               ("Cosecha", "verano tardío", 9, "de la"), ("Ocaso", "otoño temprano", 10, "del"), ("Recuerdo", "otoño tardío", 12, "del"),
               ("Umbral", "invierno temprano", 1, "del"), ("Sueño", "invierno tardío", 3, "del")]
CALENDARIO_AETHELGARD = {
    "nombre": "Calendario de Aethelgard",
    "meses": [{"nombre": n, "dias": 30, "equiv": e, "estacion": s, "etiqueta": f"del Mes {a} {n}"} for n, s, e, a in _AETH_MESES],
    "semana": ["Día del Guardián", "Día del Susurro", "Día de la Piedra Antigua", "Día del Eco", "Día del Umbral", "Día del Primer Recuerdo", "Día del Despertar"],
    "lunas": [],
    "soles": [{"nombre": "Sol", "color": "#ffc94d"}],
}
PLANTILLAS_CALENDARIO = {"gregoriano": CALENDARIO_GREGORIANO, "aethelgard": CALENDARIO_AETHELGARD}


def _texto(v, largo, defecto=""):
    return " ".join(str(v if v is not None else defecto).split())[:largo]


def _color(v, defecto):
    return v if isinstance(v, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", v) else defecto


def normalizar_calendario(c) -> dict:
    """Valida y limpia un calendario; lanza ValueError si no se puede usar. Devuelve un dict nuevo."""
    if not isinstance(c, dict):
        raise ValueError("calendario no válido")
    meses = c.get("meses")
    if not isinstance(meses, list) or not 1 <= len(meses) <= 48:
        raise ValueError("el calendario necesita entre 1 y 48 meses")
    limpios = []
    for m in meses:
        if not isinstance(m, dict):
            raise ValueError("cada mes tiene que ser un objeto con nombre y días")
        nombre = _texto(m.get("nombre"), 40)
        if not nombre:
            raise ValueError("todos los meses necesitan nombre")
        try:
            dias, equiv = int(m.get("dias")), int(m.get("equiv") or 1)
        except (TypeError, ValueError):
            raise ValueError(f"el mes «{nombre}» tiene días o equivalencia no numéricos")
        if not 1 <= dias <= 1000:
            raise ValueError(f"el mes «{nombre}» debe tener entre 1 y 1000 días")
        limpios.append({"nombre": nombre, "dias": dias, "equiv": min(12, max(1, equiv)),
                        "estacion": _texto(m.get("estacion"), 40), "etiqueta": _texto(m.get("etiqueta"), 60)})
    semana = c.get("semana") or []
    if not isinstance(semana, list):
        raise ValueError("la semana tiene que ser una lista de nombres")
    semana = [_texto(d, 40) for d in semana]
    if not 1 <= len(semana) <= 20 or not all(semana):
        raise ValueError("la semana necesita entre 1 y 20 días, todos con nombre")
    lunas = []
    for l in (c.get("lunas") or [])[:8]:
        if not isinstance(l, dict):
            raise ValueError("cada luna tiene que ser un objeto con nombre y ciclo")
        try:
            ciclo, fase0 = float(l.get("ciclo")), float(l.get("fase0") or 0)
        except (TypeError, ValueError):
            raise ValueError("una luna tiene ciclo o fase no numéricos")
        if not 1 <= ciclo <= 10000:
            raise ValueError("el ciclo de una luna debe estar entre 1 y 10000 días")
        lunas.append({"nombre": _texto(l.get("nombre"), 40, "Luna") or "Luna", "ciclo": round(ciclo, 3), "fase0": round(fase0 % ciclo, 3),
                      "color": _color(l.get("color"), "#d9dde6")})
    soles = [{"nombre": _texto(s.get("nombre"), 40, "Sol") or "Sol", "color": _color(s.get("color"), "#ffc94d")} for s in (c.get("soles") or [])[:8] if isinstance(s, dict)]
    return {"nombre": _texto(c.get("nombre"), 60) or "Calendario", "meses": limpios, "semana": semana, "lunas": lunas, "soles": soles}


def leer_calendario(mundo: dict | None) -> dict:
    """El calendario del mundo (su Calendario.json); si no tiene o está roto, el común."""
    if mundo:
        try:
            return normalizar_calendario(json.loads((mundo["ruta"] / "Calendario.json").read_text(encoding="utf-8")))
        except (OSError, ValueError):
            pass
    return json.loads(json.dumps(CALENDARIO_GREGORIANO))


def guardar_calendario(mundo: dict, c) -> dict:
    limpio = normalizar_calendario(c)
    destino = mundo["ruta"] / "Calendario.json"
    tmp = destino.with_suffix(".tmp")
    tmp.write_text(json.dumps(limpio, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(destino)
    return limpio


def nombre_de_carpeta(nombre: str) -> str:
    """Un nombre de mundo válido como carpeta (sin barras, dos puntos ni caracteres que rompan en Windows)."""
    limpio = re.sub(r'[\\/:*?"<>|\x00-\x1f]', " ", str(nombre or ""))
    limpio = re.sub(r"\s+", " ", limpio).strip(" .")[:60]
    if not limpio:
        raise ValueError("el mundo necesita un nombre")
    return limpio


def crear(raiz: Path, nombre: str, sistema: str = SISTEMA_DEFECTO, descripcion: str = "", origen: Path | None = None) -> dict:
    """Crea la carpeta del mundo con su estructura, su MUNDO.md y un proyecto de mapa vacío. El primer mapa lo añade quien llama."""
    raiz = Path(raiz)
    if sistema not in sistemas(raiz):
        raise ValueError("sistema desconocido")
    carpeta = raiz / nombre_de_carpeta(nombre)
    if carpeta.exists():
        raise ValueError("ya existe un mundo (o una carpeta) con ese nombre")
    for sub in SUBCARPETAS:
        (carpeta / sub).mkdir(parents=True)
    cabecera = yaml.safe_dump({"nombre": str(nombre).strip(), "sistema": sistema, "descripcion": descripcion.strip()},
                              allow_unicode=True, sort_keys=False)
    (carpeta / "MUNDO.md").write_text(f"---\n{cabecera}---\n\n# {str(nombre).strip()}\n\nNotas del mundo.\n", encoding="utf-8")
    (carpeta / "Calendario.json").write_text(json.dumps(CALENDARIO_GREGORIANO, ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "Mapas" / f"{carpeta.name}-hex.json").write_text(
        json.dumps({"formato": "hexmapa/2", "siguiente_uid": 0, "mapas": [], "grupos": []}, separators=(",", ":")), encoding="utf-8")
    mundo = _como_mundo(raiz, carpeta)
    asegurar_sistema(mundo, raiz, origen)            # su copia del sistema (la elegida de la biblioteca), desde el primer momento
    return mundo


# ───────────────────────────────── explorar la carpeta de un mundo y borrarlo
VISIBLES = {".md", ".json", ".yaml", ".yml", ".txt", ".csv"}      # lo que se puede leer desde la pantalla de mundos
MAX_LECTURA = 200_000
PAPELERA = ".trash"                                                # dentro de la carpeta madre; ningún buscador de O.R.C.O. entra ahí

EXPLICACIONES = {
    "": "La carpeta del mundo. Todo lo de este mundo vive aquí: copiándola entera haces una copia de seguridad o la pasas a otra instalación.",
    "MUNDO.md": "La marca del mundo. Su cabecera (entre las líneas ---) lleva el nombre, el sistema de juego y la descripción; el texto de debajo son notas libres.",
    "Sistema": "La copia del sistema de juego de este mundo: dados, iniciativa, nombres de los campos y esquemas de las fichas. Cambiarla no afecta a otros mundos.",
    "Sistema/sistema.yaml": "Las reglas del sistema escritas como datos. Se edita desde Sistema, en la barra de arriba.",
    "Mapas": "El mapa de hexágonos del mundo (opcional): sin él, el mundo sirve igual para fichas, campañas y notas.",
    "Mapas/Fichas": "Una nota .md por hex que tenga descripción; se edita en el Mapa o en Obsidian.",
    "Bestiario": "Una ficha .md por criatura. Salen en el bestiario de la Mesa. Solo cuentan las notas con cabecera (---) con datos propios.",
    "PJ": "Una ficha .md por personaje jugador.",
    "PNJ": "Una ficha .md por personaje no jugador.",
    "Lugares": "Asentamientos, tabernas, ruinas, templos… generados con las tablas d30 desde la Mesa (o escritos a mano), una nota por lugar.",
    "Campañas": "Una carpeta por campaña, cada una con su CAMPANA.md (fecha, grupos y diario). Varias campañas pueden compartir mundo.",
    "Encuentros": "Tablas de encuentros por terreno, en Markdown.",
    "Calendario.json": "El calendario del mundo: meses, semana, lunas y soles. Se edita en el Mapa, panel Viaje.",
    "Adjuntos": "Imágenes y otros ficheros que usan las notas del mundo.",
    "Mesa": "El historial de la mesa: el chat y las tiradas de este mundo (registro.jsonl) y las sesiones guardadas como nota desde la Mesa.",
    "Mesa/registro.jsonl": "Cada tirada y cada mensaje del chat de la mesa de este mundo, una línea por cosa. Lo escribe O.R.C.O.; se consulta en Mesa → 🎲 Mesa → Historial.",
    "Adjuntos/Retratos": "Los retratos de las fichas del mundo (PJ, PNJ y criaturas), una subcarpeta por tipo. Los pone O.R.C.O. al subir una imagen a una ficha.",
    "Viajes": "El diario de viaje: lo que va pasando cada día de viaje.",
    "Viajes/Diario de viaje.md": "El diario de viaje, una entrada por día.",
    "Tablas": "Las tablas aleatorias del mundo (rumores, clima, encuentros…), una nota por tabla. Se crean y editan en Ajustes → Tablas aleatorias (o en Obsidian) y se tiran en la Mesa, pestaña «🎲 Tablas».",
    "Sistema/Equipo.md": "El catálogo de equipo del mundo, como una tabla. Se edita en la Mesa (pestaña Equipo) o en Obsidian.",
    "Sistema/Categorías de PNJ": "Las categorías del PNJ rápido (Tabernero, Guardia…): características según los DG y equipo según el nivel. Una nota por categoría.",
}
FICHAS_DE = {"Bestiario": "criatura", "PJ": "personaje jugador", "PNJ": "personaje no jugador"}


def _dentro(mundo: dict, rel: str) -> Path:
    """La ruta `rel` dentro de la carpeta del mundo; ValueError si intenta salir de ella."""
    base = Path(mundo["ruta"]).resolve()
    destino = (base / str(rel or "").strip("/")).resolve()
    if destino != base and base not in destino.parents:
        raise ValueError("esa ruta no está dentro del mundo")
    return destino


def explicar(mundo: dict, rel: str, ruta: Path) -> str:
    """Qué es ese fichero o carpeta dentro de un mundo, en una frase."""
    if rel in EXPLICACIONES:
        return EXPLICACIONES[rel]
    partes = rel.split("/")
    nombre = partes[-1]
    if partes[0] == "Mapas" and nombre.endswith("-hex.json") and len(partes) == 2:
        return "El proyecto del mapa: mapas, hexes, regiones, grupos y viaje. Lo escribe el Mapa; mejor no editarlo a mano."
    if partes[0] == "Campañas":
        if nombre == "CAMPANA.md":
            return "La nota de la campaña: su cabecera lleva la fecha, el clima y los grupos que juegan."
        if len(partes) == 2 and ruta.is_dir():
            return "Una campaña: su CAMPANA.md y las notas de sus sesiones."
        if nombre.upper().startswith("SESION"):
            return "Notas de sesión de la campaña."
    if nombre.lower() in ("leeme.md", "readme.md"):
        return "Explicación de la carpeta; no es una ficha."
    if nombre.startswith("_") and ruta.suffix == ".md":
        return "Plantilla o nota de la carpeta: copia el fichero con otro nombre para hacer uno nuevo. Los que empiezan por «_» no salen como fichas."
    if partes[0] in FICHAS_DE and len(partes) == 2 and ruta.suffix == ".md":
        try:
            from systems import fichas
            if fichas.es_ficha(ruta):
                return f"Ficha de {FICHAS_DE[partes[0]]}."
        except ImportError:
            return ""
        return "Una nota, no una ficha: sin cabecera (---) con datos propios se ignora en la Mesa."
    if partes[0] == "Mapas" and partes[1:2] == ["Fichas"]:
        return "Descripción de un hex."
    if partes[0] == "Tablas" and len(partes) == 2 and ruta.suffix == ".md":
        return "Una tabla aleatoria: cada línea «- [ ] …» es una entrada ([x] = ya usada en mesa); el «^t3» del final es su identificador, no lo borres."
    if partes[:2] == ["Sistema", "Categorías de PNJ"] and len(partes) == 3:
        return "Una categoría del PNJ rápido: su cabecera lleva las características (base, bonus por DG y tope) y el equipo con el DG desde el que aparece."
    if partes[0] == "Sistema":
        return "Parte de la copia del sistema de juego."
    return ""


def explorar(mundo: dict, rel: str = "") -> dict:
    """El contenido de una carpeta del mundo, con una explicación de cada cosa."""
    carpeta = _dentro(mundo, rel)
    if not carpeta.is_dir():
        raise ValueError("no es una carpeta")
    base = Path(mundo["ruta"]).resolve()
    rel = "" if carpeta == base else carpeta.relative_to(base).as_posix()
    entradas = []
    for hijo in sorted(carpeta.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
        if hijo.name.startswith("."):
            continue
        try:
            estado = hijo.stat()
        except OSError:
            continue
        r = f"{rel}/{hijo.name}" if rel else hijo.name
        es_dir = hijo.is_dir()
        entradas.append({"nombre": hijo.name, "ruta": r, "tipo": "carpeta" if es_dir else "fichero",
                         "n": sum(1 for x in hijo.iterdir() if not x.name.startswith(".")) if es_dir else None,
                         "tam": None if es_dir else estado.st_size, "modificado": estado.st_mtime,
                         "legible": (not es_dir) and hijo.suffix.lower() in VISIBLES,
                         "explicacion": explicar(mundo, r, hijo)})
    return {"ruta": rel, "explicacion": explicar(mundo, rel, carpeta), "entradas": entradas}


def leer_texto(mundo: dict, rel: str) -> dict:
    ruta = _dentro(mundo, rel)
    if not ruta.is_file() or ruta.suffix.lower() not in VISIBLES:
        raise ValueError("solo se pueden leer ficheros de texto (.md, .json, .yaml, .txt, .csv)")
    tam = ruta.stat().st_size
    with ruta.open("rb") as f:
        crudo = f.read(MAX_LECTURA)
    return {"ruta": rel, "tam": tam, "truncado": tam > MAX_LECTURA, "texto": crudo.decode("utf-8", errors="replace")}


def resumen(raiz: Path, mundo: dict) -> dict:
    """Lo que se perdería de vista al borrar un mundo: ficheros, tamaño, fichas, campañas (dentro y fuera de su carpeta)."""
    base, ficheros, tam = Path(mundo["ruta"]), 0, 0
    for p in base.rglob("*"):
        if p.is_file():
            ficheros += 1
            try:
                tam += p.stat().st_size
            except OSError:
                pass
    fichas_ = {}
    try:
        from systems import fichas
        for carpeta in FICHAS_DE:
            d = base / carpeta
            fichas_[carpeta] = sum(1 for p in d.glob("*.md") if fichas.es_ficha(p)) if d.is_dir() else 0
    except ImportError:
        pass
    camp_dentro, camp_fuera = [], []
    for c in campanas_de(raiz, mundo):
        (camp_dentro if base in c.parents else camp_fuera).append(c.parent.name)
    return {"ficheros": ficheros, "bytes": tam, "fichas": fichas_, "campanas": camp_dentro, "campanas_fuera": camp_fuera,
            "mapas": 0 if mundo["datos"] is None else 1}


def borrar(raiz: Path, mundo: dict) -> Path:
    """Quita el mundo de la lista: su carpeta pasa a <madre>/.trash/<nombre>-<fecha>, de donde se puede recuperar a mano."""
    raiz, carpeta = Path(raiz).resolve(), Path(mundo["ruta"]).resolve()
    if raiz not in carpeta.parents:
        raise ValueError("el mundo no está dentro de la carpeta de trabajo")
    destino = raiz / PAPELERA / f"{carpeta.name}-{time.strftime('%Y%m%d-%H%M%S')}"
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(carpeta), str(destino))
    return destino


# ───────────────────────────────── ajustes del mundo (cabecera de MUNDO.md)
# Herramientas de la Mesa que cada mundo enciende o apaga: id → (nombre, para qué sirve, solo si el sistema lo permite)
HERRAMIENTAS = {
    "antorcha": ("Antorcha", "Cuenta atrás de la luz en la Mesa y la llama en la pantalla de jugadores.", None),
    "encuentros": ("Encuentros", "Pestaña «⚔️ Encuentro» de la Mesa: tira en las tablas de Encuentros/ del mundo, con número, ficha, "
                   "reacción, distancia y sorpresa, y lleva el grupo a la iniciativa.", None),
    "tablas": ("Tablas aleatorias", "Pestaña «🎲 Tablas» de la Mesa, con las tablas de este mundo.", None),
    "equipo": ("Equipo", "Pestaña «🎒 Equipo» de la Mesa: el catálogo de equipo del mundo.", None),
    "pnj_d30": ("Generadores d30", "PNJ rápido y botón «🎲 Generadores d30» de la Mesa: asentamientos, lugares, viaje y mazmorras con las "
                "tablas d30; los lugares se guardan en Lugares/, la gente en PNJ/ y lo del momento va al chat del máster.", None),
    "calculadora_px": ("Calculadora de PX", "Botón «🏆 Calculadora de PX» de la Mesa: reparte los PX de las criaturas vencidas entre los PJ.", "px"),
}


def _sistema_yaml(mundo: dict) -> dict:
    try:
        datos = yaml.safe_load((Path(mundo["ruta"]) / "Sistema" / "sistema.yaml").read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        return {}
    return datos if isinstance(datos, dict) else {}


def _requisito(mundo: dict, requiere: str | None) -> str:
    """«» si el sistema del mundo tiene lo que necesita la herramienta; si no, por qué no."""
    if requiere == "px":                                   # PX en la ficha de criatura y en la de PJ (papel «px»)
        fichas_ = _sistema_yaml(mundo).get("fichas") or {}
        con_px = lambda t: any(isinstance(c, dict) and c.get("papel") == "px" for c in ((fichas_.get(t) or {}).get("campos") or []))
        if not (con_px("criatura") and con_px("pj")):
            return "Tu sistema no tiene un campo de PX (papel «px») en la ficha de criatura y en la de PJ: añádelo en Sistema."
    return ""


def herramientas_sugeridas(mundo: dict) -> dict:
    """Lo que sugiere el sistema del mundo (clave «herramientas» de su sistema.yaml); lo que no diga, encendido."""
    sug = _sistema_yaml(mundo).get("herramientas") or {}
    return {h: bool(sug.get(h, True)) if isinstance(sug, dict) else True for h in HERRAMIENTAS}


def herramientas(mundo: dict | None) -> dict:
    """Qué herramientas tiene encendidas el mundo: lo de su MUNDO.md manda sobre lo que sugiere el sistema."""
    if not mundo:
        return {h: True for h in HERRAMIENTAS}
    propias = _frontmatter(Path(mundo["ruta"]) / "MUNDO.md").get("herramientas") or {}
    salida = herramientas_sugeridas(mundo)
    if isinstance(propias, dict):
        salida.update({h: bool(v) for h, v in propias.items() if h in HERRAMIENTAS})
    for h, (_, _, requiere) in HERRAMIENTAS.items():
        if _requisito(mundo, requiere):
            salida[h] = False
    return salida


def ajustes(raiz: Path, mundo: dict) -> dict:
    fm = _frontmatter(Path(mundo["ruta"]) / "MUNDO.md")
    return {"id": mundo["id"], "nombre": mundo["nombre"], "descripcion": mundo["descripcion"], "genero": str(fm.get("genero") or ""),
            "sistema": mundo["sistema"], "sistema_nombre": nombre_sistema(mundo, raiz), "carpeta": Path(mundo["ruta"]).name,
            "herramientas": herramientas(mundo), "sugeridas": herramientas_sugeridas(mundo),
            "catalogo": [{"id": h, "nombre": n, "ayuda": a, "disponible": not _requisito(mundo, r), "motivo": _requisito(mundo, r)}
                         for h, (n, a, r) in HERRAMIENTAS.items()]}


def guardar_ajustes(mundo: dict, nombre: str | None = None, descripcion: str | None = None, genero: str | None = None,
                    herramientas_: dict | None = None) -> None:
    """Cambia la cabecera de MUNDO.md (nombre, descripción, género, herramientas) sin tocar el resto de la nota."""
    ruta = Path(mundo["ruta"]) / "MUNDO.md"
    texto = ruta.read_text(encoding="utf-8") if ruta.exists() else f"---\n---\n\n# {mundo['nombre']}\n\nNotas del mundo.\n"
    m = re.match(r"^---\s*\n(.*?)\n?---\s*(\n|$)", texto, re.S)
    try:
        fm = (yaml.safe_load(m.group(1)) if m else {}) or {}
    except yaml.YAMLError:
        raise ValueError("la cabecera de MUNDO.md no se puede leer: corrígela a mano en Obsidian")
    if not isinstance(fm, dict):
        fm = {}
    cuerpo = texto[m.end():] if m else texto
    if nombre is not None:
        nombre = re.sub(r"\s+", " ", str(nombre)).strip()[:60]
        if not nombre:
            raise ValueError("el mundo necesita un nombre")
        fm["nombre"] = nombre
    if descripcion is not None:
        fm["descripcion"] = str(descripcion).strip()[:300]
    if genero is not None:
        if genero:
            fm["genero"] = str(genero)
        else:
            fm.pop("genero", None)
    if herramientas_ is not None:
        sug = herramientas_sugeridas(mundo)
        previas = fm.get("herramientas") if isinstance(fm.get("herramientas"), dict) else {}
        pedidas = {**{h: bool(v) for h, v in previas.items() if h in HERRAMIENTAS},
                   **{h: bool(v) for h, v in herramientas_.items() if h in HERRAMIENTAS and not _requisito(mundo, HERRAMIENTAS[h][2])}}
        propias = {h: v for h, v in pedidas.items() if v != sug[h]}
        if propias:
            fm["herramientas"] = propias                     # solo lo que cambia respecto a lo que sugiere el sistema
        else:
            fm.pop("herramientas", None)
    cabecera = yaml.safe_dump(fm, allow_unicode=True, sort_keys=False)
    tmp = ruta.with_suffix(".md.tmp")
    tmp.write_text(f"---\n{cabecera}---\n{cuerpo if cuerpo.startswith(chr(10)) else chr(10) + cuerpo}", encoding="utf-8")
    tmp.replace(ruta)


# ───────────────────────────────── exportar e importar un mundo como .zip
GRIMORIO_EN_ZIP = "_Grimorio"                                     # dentro del .zip: _Grimorio/<id>/ (opcional)
MAX_ZIP = 1024 ** 3                                               # 1 GB descomprimido, como mucho


def exportar(mundo: dict, destino: Path, grimorio: Path | None = None) -> Path:
    """Escribe en `destino` un .zip con la carpeta del mundo (y, si se pide, el grimorio de su sistema en _Grimorio/<id>/)."""
    import zipfile
    base = Path(mundo["ruta"])
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p in sorted(base.rglob("*")):
            rel_ = p.relative_to(base)
            if any(parte.startswith(".") for parte in rel_.parts) or p.is_symlink() or not p.is_file() or p.suffix in (".tmp",):
                continue
            z.write(p, Path(base.name) / rel_)
        if grimorio and grimorio.is_dir():
            for p in sorted(grimorio.rglob("*")):
                if p.is_file() and not p.is_symlink() and not any(x.startswith(".") for x in p.relative_to(grimorio).parts):
                    z.write(p, Path(GRIMORIO_EN_ZIP) / grimorio.name / p.relative_to(grimorio))
    return destino


def importar(raiz: Path, origen_zip: Path, grimorios: Path | None) -> dict:
    """Mete en la carpeta de trabajo el mundo de un .zip hecho con «Descargar el mundo» (o cualquier .zip con una carpeta de mundo).
    Devuelve {"id", "nombre", "carpeta", "grimorio": "instalado" | "ya_estaba" | None}."""
    import zipfile
    raiz = Path(raiz)
    with zipfile.ZipFile(origen_zip) as z:
        nombres = [i for i in z.infolist() if not i.is_dir()]
        if sum(i.file_size for i in nombres) > MAX_ZIP:
            raise ValueError("el .zip es demasiado grande (más de 1 GB descomprimido)")
        for i in nombres:                                           # nada de rutas absolutas, «..» ni enlaces
            partes = Path(i.filename).parts
            if i.filename.startswith(("/", "\\")) or ".." in partes or (i.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError(f"el .zip tiene una ruta no permitida: {i.filename}")
        mundo = [i for i in nombres if not i.filename.startswith(GRIMORIO_EN_ZIP + "/")]
        raices = {Path(i.filename).parts[0] for i in mundo if len(Path(i.filename).parts) > 1}
        if len(raices) != 1:
            raise ValueError("el .zip tiene que traer una sola carpeta de mundo")
        carpeta_zip = raices.pop()
        if not any(Path(i.filename).parts[1:] in (("MUNDO.md",),) or (len(Path(i.filename).parts) == 3 and Path(i.filename).parts[1] == "Mapas"
                   and i.filename.endswith("-hex.json")) for i in mundo):
            raise ValueError("eso no parece un mundo de O.R.C.O. (no trae MUNDO.md)")
        nombre, n = carpeta_zip, 2
        while (raiz / nombre).exists():
            nombre, n = f"{carpeta_zip} ({n})", n + 1
        destino = raiz / nombre
        tmp = raiz / f".importando-{nombre}"
        if tmp.exists():
            shutil.rmtree(tmp)
        for i in mundo:
            rel_ = Path(*Path(i.filename).parts[1:])
            salida = (tmp / rel_)
            salida.parent.mkdir(parents=True, exist_ok=True)
            with z.open(i) as f, open(salida, "wb") as g:
                shutil.copyfileobj(f, g)
        estado_grimorio = None
        en_zip = [i for i in nombres if i.filename.startswith(GRIMORIO_EN_ZIP + "/") and len(Path(i.filename).parts) > 2]
        if en_zip and grimorios is not None:
            sid = Path(en_zip[0].filename).parts[1]
            dest_g = Path(grimorios) / sid
            if dest_g.exists():
                estado_grimorio = "ya_estaba"
            else:
                for i in en_zip:
                    if Path(i.filename).parts[1] != sid:
                        continue
                    salida = dest_g / Path(*Path(i.filename).parts[2:])
                    salida.parent.mkdir(parents=True, exist_ok=True)
                    with z.open(i) as f, open(salida, "wb") as g:
                        shutil.copyfileobj(f, g)
                estado_grimorio = "instalado"
    tmp.rename(destino)
    m = _como_mundo(raiz, destino)
    return {"id": m["id"] if m else nombre, "nombre": m["nombre"] if m else nombre, "carpeta": nombre, "grimorio": estado_grimorio}
