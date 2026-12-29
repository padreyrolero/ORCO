"""Fichas como Markdown: un .md por PJ, PNJ o criatura, con el frontmatter que marca el sistema del mundo.

    ---
    nombre: Lobo huargo
    dg: 3+3
    ca: 6
    ---
    Texto libre.

    ## Equipo                    ← los campos de tipo tabla van en el cuerpo, bajo un título con su nombre
    | Objeto | Notas |
    |---|---|
    | Cuerda | 15 m |

- El nombre del fichero es el de la ficha, legible (`Lobo huargo.md`), para enlazarla con [[Lobo huargo]] en Obsidian.
- Al guardar se respeta lo que O.R.C.O. no conoce: claves del frontmatter que no están en el esquema y el texto libre.
- Las fichas de antes, con las tablas en el frontmatter, se leen igual; al guardarlas, las tablas pasan al cuerpo.
No depende de Flask.
"""
import os
import re
from pathlib import Path

import yaml

NO_SON_FICHAS = {"leeme.md", "readme.md"}                       # y lo que empieza por «_»: plantillas, notas de la carpeta
PROHIBIDOS = re.compile(r'[\\/:*?"<>|#^\[\]\x00-\x1f]')        # no valen en un fichero o rompen los [[enlaces]] de Obsidian
TITULO = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


class FichaInvalida(ValueError):
    pass


def nombre_fichero(nombre: str) -> str:
    """«Lobo huargo» → «Lobo huargo» (sin los caracteres que no valen en un nombre de fichero ni en un enlace)."""
    limpio = re.sub(r"\s+", " ", PROHIBIDOS.sub(" ", str(nombre or ""))).strip(" .")[:100]
    if not limpio:
        raise FichaInvalida("la ficha necesita un nombre")
    return limpio


# ───────────────────────────────── tablas Markdown
def _celdas(linea: str) -> list[str]:
    linea = linea.strip()
    if linea.startswith("|"):
        linea = linea[1:]
    if linea.endswith("|") and not linea.endswith("\\|"):
        linea = linea[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", linea)]


def _es_separador(linea: str) -> bool:
    return bool(re.fullmatch(r"\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*", linea))


def _leer_tabla(lineas: list[str], columnas: list[dict]) -> list[dict]:
    """La primera tabla de estas líneas, como lista de filas {clave: valor}; las cabeceras se casan por nombre o por clave."""
    for i in range(len(lineas) - 1):
        if lineas[i].strip().startswith("|") and _es_separador(lineas[i + 1]):
            cab = [c.lower() for c in _celdas(lineas[i])]
            claves = []
            for h in cab:
                col = next((c for c in columnas if h in (c["label"].lower(), c["key"].lower())), None)
                claves.append(col["key"] if col else None)
            filas = []
            for linea in lineas[i + 2:]:
                if not linea.strip().startswith("|"):
                    break
                valores = _celdas(linea)
                fila = {k: v for k, v in zip(claves, valores) if k}
                if any(str(v).strip() for v in fila.values()):
                    filas.append({c["key"]: fila.get(c["key"], "") for c in columnas})
            return filas
    return []


def _escribir_tabla(filas: list[dict], columnas: list[dict]) -> str:
    esc = lambda v: str(v if v is not None else "").replace("|", "\\|").replace("\n", " ").strip()
    lineas = ["| " + " | ".join(esc(c["label"]) for c in columnas) + " |",
              "|" + "|".join("---" for _ in columnas) + "|"]
    lineas += ["| " + " | ".join(esc(f.get(c["key"], "")) for c in columnas) + " |" for f in filas]
    return "\n".join(lineas)


def _secciones(cuerpo: str, tablas: dict[str, dict]) -> tuple[dict[str, tuple[int, int]], list[str]]:
    """Dónde está en el cuerpo la sección de cada campo tabla: {clave: (línea del título, línea de fin)}."""
    lineas = cuerpo.split("\n")
    por_titulo = {f["label"].strip().lower(): k for k, f in tablas.items()}
    por_titulo.update({k.lower(): k for k in tablas})
    encontradas, abierta = {}, None
    for n, linea in enumerate(lineas):
        m = TITULO.match(linea)
        if not m:
            continue
        nivel = len(m.group(1))
        if abierta and nivel <= abierta[1]:
            encontradas[abierta[0]] = (abierta[2], n)
            abierta = None
        clave = por_titulo.get(m.group(2).strip().lower())
        if clave and clave not in encontradas and nivel >= 2:
            abierta = (clave, nivel, n)
    if abierta:
        encontradas[abierta[0]] = (abierta[2], len(lineas))
    return encontradas, lineas


# ───────────────────────────────── número, texto…
def _valor(campo: dict, v):
    if campo.get("type") == "number" and isinstance(v, str):
        t = v.strip().replace(",", ".")
        if re.fullmatch(r"[+-]?\d+", t):
            return int(t)
        if re.fullmatch(r"[+-]?\d+\.\d+", t):
            return float(t)
    return v


def _partir(texto: str) -> tuple[dict, str]:
    m = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", texto, re.S)
    if not m:
        return {}, texto
    try:
        meta = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as e:
        raise FichaInvalida(f"el frontmatter no se puede leer ({e})")
    if not isinstance(meta, dict):
        meta = {}
    return meta, texto[m.end():]


# ───────────────────────────────── leer y escribir
def leer(ruta: Path, hoja: dict) -> dict:
    """{"meta": frontmatter + tablas + slug, "cuerpo": el texto libre (sin las secciones de tabla)}."""
    ruta = Path(ruta)
    meta, cuerpo = _partir(ruta.read_text(encoding="utf-8"))
    tablas = {f["key"]: f for f in hoja.get("fields", []) if f.get("type") == "table"}
    secciones, lineas = _secciones(cuerpo, tablas)
    for clave, campo in tablas.items():
        if clave in secciones:
            a, b = secciones[clave]
            meta[clave] = _leer_tabla(lineas[a + 1:b], campo.get("columns", []))
        elif not isinstance(meta.get(clave), list):              # las de antes estaban en el frontmatter
            meta[clave] = []
    quitar = sorted(secciones.values(), reverse=True)
    for a, b in quitar:
        del lineas[a:b]
    meta["slug"] = ruta.stem
    meta.setdefault("nombre", ruta.stem)
    from systems import calculados
    calculados.aplicar(hoja, meta)                                # los campos calculados, con su valor
    return {"meta": meta, "cuerpo": "\n".join(lineas).strip("\n")}


def escribir(ruta: Path, hoja: dict, datos: dict, cuerpo: str | None = None) -> None:
    """Guarda la ficha mezclando con lo que ya había: actualiza los campos de `datos` y deja el resto como estaba.
    Si `cuerpo` es None se conserva el texto libre que tuviera."""
    ruta = Path(ruta)
    campos = {f["key"]: f for f in hoja.get("fields", [])}
    tablas = {k: f for k, f in campos.items() if f.get("type") == "table"}
    meta, cuerpo_viejo = ({}, "")
    if ruta.exists():
        meta, cuerpo_viejo = _partir(ruta.read_text(encoding="utf-8"))
    secciones, lineas = _secciones(cuerpo_viejo, tablas)
    filas_viejas = {k: _leer_tabla(lineas[a + 1:b], tablas[k].get("columns", [])) for k, (a, b) in secciones.items()}
    for a, b in sorted(secciones.values(), reverse=True):
        del lineas[a:b]
    libre = "\n".join(lineas).strip("\n") if cuerpo is None else str(cuerpo).strip("\n")

    for k, v in datos.items():
        if k in ("slug",) or k in tablas or campos.get(k, {}).get("type") == "calc":
            continue                                              # los calculados no se guardan: salen de la fórmula
        if k in campos and (v is None or (isinstance(v, str) and not v.strip())):
            meta.pop(k, None)                                     # un campo del esquema vacío no se escribe (Obsidian lo agradece)
            continue
        meta[k] = _valor(campos.get(k, {}), v)
    orden = [k for k in campos if k in meta] + [k for k in meta if k not in campos]   # primero en el orden del esquema
    meta = {k: meta[k] for k in orden}
    for k in tablas:
        if k in datos:
            filas = datos[k] if isinstance(datos[k], list) else []
        elif isinstance(meta.get(k), list):
            filas = meta[k]                                       # formato antiguo: pasa del frontmatter al cuerpo
        else:
            filas = filas_viejas.get(k, [])
        meta.pop(k, None)
        filas_viejas[k] = [f for f in filas if isinstance(f, dict) and any(str(x).strip() for x in f.values())]

    partes = [libre] if libre else []
    for k, campo in tablas.items():                               # en el orden del esquema, al final del texto libre
        if filas_viejas.get(k):
            partes.append(f"## {campo['label']}\n\n{_escribir_tabla(filas_viejas[k], campo.get('columns', []))}")
    cabecera = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False, width=1000)
    texto = f"---\n{cabecera}---\n\n" + "\n\n".join(partes) + ("\n" if partes else "")
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_name(ruta.name + ".tmp")
    tmp.write_text(texto, encoding="utf-8")
    os.chmod(tmp, 0o664)                                          # el WebDAV de Obsidian no lee ficheros 600
    tmp.replace(ruta)


# Claves de frontmatter que ponen Obsidian y sus complementos en cualquier nota: por sí solas no hacen de una nota una ficha
CLAVES_DE_NOTA = {"tags", "tag", "aliases", "alias", "cssclass", "cssclasses", "created", "modified", "date", "updated", "publish"}


def es_ficha(ruta: Path) -> bool:
    """Un .md es una ficha si lleva frontmatter con algún dato propio (nombre, dg, ca…). Una nota cualquiera de la carpeta
    (sin frontmatter o solo con etiquetas) no lo es. Si el frontmatter no se puede leer, cuenta como ficha para que se avise."""
    if ruta.suffix != ".md" or ruta.name.lower() in NO_SON_FICHAS or ruta.name.startswith("_"):
        return False
    try:
        meta, _ = _partir(ruta.read_text(encoding="utf-8"))
    except OSError:
        return False
    except FichaInvalida:
        return True
    return any(str(k).lower() not in CLAVES_DE_NOTA for k in meta)


def listar(carpeta: Path, hoja: dict) -> list[dict]:
    """Los meta de todas las fichas de la carpeta, por nombre. Una ficha ilegible se salta (y se avisa)."""
    carpeta = Path(carpeta)
    if not carpeta.is_dir():
        return []
    fichas = []
    for ruta in sorted(carpeta.glob("*.md")):
        if not es_ficha(ruta):
            continue
        try:
            fichas.append(leer(ruta, hoja)["meta"])
        except (OSError, FichaInvalida) as e:
            print(f"O.R.C.O.: no se puede leer la ficha {ruta}: {e}", flush=True)
    return sorted(fichas, key=lambda m: str(m.get("nombre", "")).lower())


def ruta_de(carpeta, slug: str) -> Path | None:
    """La ruta de la ficha «slug» dentro de la carpeta, o None si el nombre intenta salir de ella."""
    slug = str(slug or "")
    if not slug or slug.startswith(".") or "/" in slug or "\\" in slug or "\x00" in slug:
        return None
    return Path(carpeta) / f"{slug}.md"


def detalle(carpeta, slug: str, hoja: dict) -> tuple[dict | None, str | None]:
    """(meta, html del texto libre) de una ficha, como get_markdown_detail; (None, None) si no existe."""
    import markdown
    ruta = ruta_de(carpeta, slug)
    if ruta is None or not ruta.is_file():
        return None, None
    try:
        ficha = leer(ruta, hoja)
    except (OSError, FichaInvalida):
        return None, None
    return ficha["meta"], markdown.markdown(ficha["cuerpo"], extensions=["tables"])


# ───────────────────────────────── con el sistema activo (el diccionario de registry.get_system)
def jugadores(system: dict) -> list[dict]:
    return listar(system["resources"].get("players", ""), system["sheets"]["pj"])


def jugador(system: dict, slug: str) -> dict | None:
    return detalle(system["resources"].get("players", ""), slug, system["sheets"]["pj"])[0]


def criaturas(system: dict) -> list[dict]:
    """Bestiario de la Mesa: las criaturas del mundo (Bestiario/*.md, con «origen: mundo») y el grimorio del sistema.
    Si una está en los dos sitios, manda la del mundo."""
    from utils.markdown_content import load_markdown_content
    propias = []
    carpeta = system.get("world_dirs", {}).get("criatura")
    if carpeta:
        propias = listar(carpeta, system["sheets"]["criatura"])
        for m in propias:
            m["origen"] = "mundo"
    clave = lambda s: re.sub(r"\s+", " ", str(s or "")).strip().lower()
    vistas = {m["slug"] for m in propias} | {clave(m.get("nombre")) for m in propias}
    todas = propias + [m for m in load_markdown_content(system["resources"]["monsters"])
                       if m["slug"] not in vistas and clave(m.get("nombre")) not in vistas]
    return sorted(todas, key=lambda m: str(m.get("nombre", "")).lower())


def criatura(system: dict, slug: str) -> tuple[dict | None, str | None]:
    """(meta, html) de una criatura (o un PNJ) del mundo; si no, del grimorio."""
    from utils.markdown_content import get_markdown_detail
    for tipo in ("criatura", "pnj"):                              # los PNJ del mundo también entran en combate
        carpeta = system.get("world_dirs", {}).get(tipo)
        if carpeta:
            meta, html = detalle(carpeta, slug, system["sheets"][tipo])
            if meta:
                return meta, html
    grimorio = system["resources"]["monsters"]
    if ruta_de(grimorio, slug) is None:
        return None, None
    return get_markdown_detail(grimorio, slug)


def papel(system: dict, tipo: str, nombre: str, defecto: str | None = None) -> str | None:
    """La clave del campo que hace un papel en un tipo de ficha (p. ej. papel(s, "pj", "defensa") → "ca")."""
    return system["sheets"].get(tipo, {}).get("roles", {}).get(nombre, defecto)
