"""Lo que antes vivía en la base de datos y ahora vive en la carpeta del mundo activo, como notas Markdown.

- `Tablas/<nombre>.md`: tablas aleatorias (rumores, clima, encuentros…). Cada entrada es una tarea de Markdown,
  `- [ ] texto ^t3` (marcada `[x]` si ya se usó en mesa); el `^t3` es su identificador y Obsidian no lo enseña.
- `Sistema/Equipo.md`: el catálogo de equipo, como una tabla Markdown.
- `Sistema/Categorías de PNJ/<nombre>.md`: las categorías del PNJ rápido (características por DG y equipo por nivel).

La primera vez que se usa un mundo, lo que hubiera en la base de datos (de versiones anteriores) pasa a ese mundo;
solo ocurre una vez por instalación (instance/datos_bd_migrados.json).
"""
import json
import re
import threading
import unicodedata
from pathlib import Path

import frontmatter

CERROJO = threading.RLock()
MIGRADO = Path(__file__).resolve().parents[1] / "instance" / "datos_bd_migrados.json"
PROHIBIDOS = re.compile(r'[\\/:*?"<>|\x00-\x1f]')


class SinMundo(Exception):
    """No hay mundo activo: no hay dónde leer ni guardar."""


def mundo() -> dict | None:
    try:
        from modulos.hexmapa import servidor as hexmapa
        m = hexmapa.MUNDO
    except Exception:
        return None
    if not m or not m.get("ruta"):
        return None
    _migrar_bd(m)
    return m


def carpeta(*partes: str, crear: bool = False) -> Path:
    m = mundo()
    if not m:
        raise SinMundo("no hay ningún mundo activo")
    p = Path(m["ruta"]).joinpath(*partes)
    if crear:
        p.mkdir(parents=True, exist_ok=True)
    return p


def slug(texto: str) -> str:
    t = unicodedata.normalize("NFKD", str(texto or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-") or "sin-nombre"


def nombre_fichero(nombre: str) -> str:
    limpio = re.sub(r"\s+", " ", PROHIBIDOS.sub(" ", str(nombre or ""))).strip(" .")[:100]
    return (limpio or "Sin nombre") + ".md"


def leer(ruta: Path) -> frontmatter.Post:
    return frontmatter.load(str(ruta))


def escribir(ruta: Path, post: frontmatter.Post) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_suffix(".md.tmp")
    tmp.write_text(frontmatter.dumps(post, sort_keys=False, allow_unicode=True) + "\n", encoding="utf-8")
    tmp.replace(ruta)


# ---------- paso único desde la base de datos ----------

def _migrar_bd(m: dict) -> None:
    """Lo que hubiera en la base de datos (tablas, equipo y categorías de PNJ) pasa al primer mundo que se use."""
    if MIGRADO.exists():
        return
    with CERROJO:
        if MIGRADO.exists():
            return
        try:
            from flask import has_app_context
            if not has_app_context():
                return
            resumen = _volcar_bd(Path(m["ruta"]))
        except Exception as e:                       # sin tablas viejas o base de datos rara: no bloquear
            print(f"[mundo_datos] no se pudo pasar la base de datos al mundo: {e}", flush=True)
            return
        MIGRADO.parent.mkdir(parents=True, exist_ok=True)
        MIGRADO.write_text(json.dumps({"mundo": m.get("id"), **resumen}, ensure_ascii=False), encoding="utf-8")
        print(f"[mundo_datos] base de datos pasada a «{m.get('nombre')}»: {resumen}", flush=True)


def _volcar_bd(raiz: Path) -> dict:
    from sqlalchemy import inspect, text
    from extensions import db
    tablas_bd = set(inspect(db.engine).get_table_names())
    q = lambda sql, **kw: db.session.execute(text(sql), kw).mappings().all()   # noqa: E731
    resumen = {"tablas": 0, "equipo": 0, "categorias": 0}

    if {"generator_tables", "generator_entries"} <= tablas_bd:
        for t in q("SELECT id, slug, nombre, dado FROM generator_tables"):
            filas = q("SELECT texto, usado FROM generator_entries WHERE table_id = :i ORDER BY orden, id", i=t["id"])
            if not filas:
                continue
            destino = raiz / "Tablas" / nombre_fichero(t["nombre"])
            if destino.exists() or _ruta_tabla(raiz, t["slug"]):
                continue
            post = frontmatter.Post("", tipo="tabla", slug=t["slug"], dado=int(t["dado"] or 30))
            post.content = f"# {t['nombre']}\n\n" + "\n".join(
                f"- [{'x' if f['usado'] else ' '}] {_una_linea(f['texto'])} ^t{i}" for i, f in enumerate(filas, 1))
            escribir(destino, post)
            resumen["tablas"] += 1

    if "equipo_items" in tablas_bd and not (raiz / "Sistema" / "Equipo.md").exists():
        items = q("SELECT nombre, descripcion, precio, categoria FROM equipo_items ORDER BY nombre")
        if items:
            escribir_equipo(raiz, [dict(i) for i in items])
            resumen["equipo"] = len(items)

    cats_dir = raiz / "Sistema" / "Categorías de PNJ"
    if {"pnj_categorias", "pnj_categoria_equipo"} <= tablas_bd and not cats_dir.exists():
        for c in q("SELECT id, nombre, stats_config, equipo_basico FROM pnj_categorias ORDER BY nombre"):
            equipo = q("SELECT e.nombre, a.nivel_minimo FROM pnj_categoria_equipo a JOIN equipo_items e ON e.id = a.equipo_id "
                       "WHERE a.categoria_id = :i ORDER BY a.nivel_minimo, e.nombre", i=c["id"])
            try:
                stats = json.loads(c["stats_config"] or "{}")
            except ValueError:
                stats = {}
            escribir_categoria(raiz, c["nombre"], stats, [{"objeto": e["nombre"], "desde_dg": int(e["nivel_minimo"] or 1)} for e in equipo],
                               c["equipo_basico"] or "")
            resumen["categorias"] += 1
    return resumen


def _una_linea(texto) -> str:
    return re.sub(r"\s+", " ", str(texto or "")).strip()


# ---------- tablas aleatorias ----------

def _ruta_tabla(raiz: Path, slug_: str) -> Path | None:
    d = raiz / "Tablas"
    if not d.is_dir():
        return None
    for f in sorted(d.glob("*.md")):
        try:
            meta = leer(f).metadata
        except Exception:
            continue
        if meta.get("slug") == slug_ or (not meta.get("slug") and slug(f.stem) == slug(slug_)):
            return f
    return None


def ruta_tabla(slug_: str) -> Path | None:
    return _ruta_tabla(carpeta(), slug_)


def crear_tabla(slug_: str, nombre: str, dado: int = 30, textos: list[str] | None = None) -> Path:
    destino = carpeta("Tablas", crear=True) / nombre_fichero(nombre)
    if destino.exists():
        destino = destino.with_name(f"{destino.stem} ({slug_}).md")
    post = frontmatter.Post("", tipo="tabla", slug=slug_, dado=int(dado or 30))
    post.content = f"# {nombre}\n\n" + "\n".join(f"- [ ] {_una_linea(t)} ^t{i}" for i, t in enumerate(textos or [], 1))
    escribir(destino, post)
    return destino


RE_ENTRADA = re.compile(r"^(\s*)(?:[-*+]\s+\[( |x|X)\]\s+|[-*+]\s+|\d+[.)]\s+)(.*?)(?:\s+\^(t\d+))?\s*$")


def leer_tabla(ruta: Path) -> tuple[frontmatter.Post, list[str], list[dict]]:
    """La nota, sus líneas y sus entradas [{"bid", "texto", "usado", "linea"}]. Las entradas sin identificador lo reciben."""
    post = leer(ruta)
    lineas = post.content.split("\n")
    entradas = []
    for i, l in enumerate(lineas):
        m = RE_ENTRADA.match(l)
        if not m or m.group(1) or not m.group(3).strip():
            continue
        entradas.append({"bid": m.group(4), "texto": m.group(3).strip(), "usado": (m.group(2) or " ").lower() == "x", "linea": i})
    # las que no tienen identificador (escritas a mano) o lo repiten (copiadas) reciben uno nuevo
    todos, vistos, cambiado, n = {e["bid"] for e in entradas if e["bid"]}, set(), False, 1
    for e in entradas:
        if not e["bid"] or e["bid"] in vistos:
            while f"t{n}" in todos:
                n += 1
            e["bid"] = f"t{n}"
            todos.add(e["bid"])
            lineas[e["linea"]] = linea_entrada(e)
            cambiado = True
        vistos.add(e["bid"])
    if cambiado:
        post.content = "\n".join(lineas)
        escribir(ruta, post)
    return post, lineas, entradas


def linea_entrada(e: dict) -> str:
    return f"- [{'x' if e['usado'] else ' '}] {_una_linea(e['texto'])} ^{e['bid']}"


def nuevo_bid(entradas: list[dict]) -> str:
    n = max((int(e["bid"][1:]) for e in entradas if e["bid"] and e["bid"][1:].isdigit()), default=0)
    return f"t{n + 1}"


# ---------- equipo ----------

def ruta_equipo(raiz: Path | None = None) -> Path:
    return (raiz or carpeta()) / "Sistema" / "Equipo.md"


def _celda(v) -> str:
    return _una_linea("" if v is None else v).replace("|", "\\|")


def leer_equipo(raiz: Path | None = None) -> list[dict]:
    ruta = ruta_equipo(raiz)
    if not ruta.exists():
        return []
    items, cabecera = [], None
    for l in leer(ruta).content.splitlines():
        l = l.strip()
        if not l.startswith("|"):
            continue
        celdas = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", l.strip("|"))]
        if all(re.fullmatch(r":?-*:?", c) for c in celdas):
            continue
        if cabecera is None:
            cabecera = [slug(c) for c in celdas]
            continue
        fila = dict(zip(cabecera, celdas + [""] * len(cabecera)))
        nombre = fila.get("objeto") or fila.get("nombre") or ""
        if not nombre:
            continue
        try:
            precio = float(fila.get("precio", "").replace(",", ".")) if fila.get("precio") else None
        except ValueError:
            precio = None
        items.append({"nombre": nombre, "categoria": fila.get("categoria") or None, "precio": precio,
                      "descripcion": fila.get("descripcion") or None})
    return items


def escribir_equipo(raiz: Path | None, items: list[dict]) -> None:
    ruta = ruta_equipo(raiz)
    post = leer(ruta) if ruta.exists() else frontmatter.Post("", tipo="equipo")
    precio = lambda p: "" if p is None else (f"{p:g}" if isinstance(p, (int, float)) else str(p))   # noqa: E731
    tabla = ["| Objeto | Categoría | Precio | Descripción |", "| --- | --- | --- | --- |"] + [
        f"| {_celda(i['nombre'])} | {_celda(i.get('categoria'))} | {_celda(precio(i.get('precio')))} | {_celda(i.get('descripcion'))} |"
        for i in sorted(items, key=lambda i: i["nombre"].lower())]
    # se conserva lo que haya antes y después de la tabla
    lineas = post.content.split("\n") if post.content else []
    idx = [n for n, l in enumerate(lineas) if l.strip().startswith("|")]
    if idx:
        lineas[idx[0]:idx[-1] + 1] = tabla
    else:
        lineas = ["# Equipo", "", "Catálogo de equipo del mundo. Las categorías de PNJ lo usan para el equipo según el nivel.", ""] + tabla
    post.content = "\n".join(lineas)
    escribir(ruta, post)


# ---------- categorías de PNJ ----------

def carpeta_categorias(raiz: Path | None = None) -> Path:
    return (raiz or carpeta()) / "Sistema" / "Categorías de PNJ"


def leer_categorias(raiz: Path | None = None) -> list[dict]:
    d = carpeta_categorias(raiz)
    if not d.is_dir():
        return []
    salida = []
    for f in sorted(d.glob("*.md"), key=lambda f: f.stem.lower()):
        try:
            post = leer(f)
        except Exception:
            continue
        meta = post.metadata
        cuerpo = re.sub(r"^# .*\n?", "", post.content.strip(), count=1).strip()
        salida.append({"id": slug(f.stem), "nombre": meta.get("nombre") or f.stem, "ruta": f,
                       "stats_config": meta.get("caracteristicas") or {},
                       "equipo": [e for e in (meta.get("equipo") or []) if isinstance(e, dict) and e.get("objeto")],
                       "equipo_basico": cuerpo})
    return salida


def escribir_categoria(raiz: Path | None, nombre: str, stats: dict, equipo: list[dict], equipo_basico: str = "",
                       ruta: Path | None = None) -> Path:
    destino = carpeta_categorias(raiz) / nombre_fichero(nombre)
    if destino.exists() and (not ruta or destino.resolve() != Path(ruta).resolve()):
        raise ValueError(f"ya hay una categoría llamada «{str(nombre).strip()}»")
    post = frontmatter.Post("", tipo="categoría de PNJ", nombre=str(nombre).strip(), caracteristicas=stats or {},
                            equipo=[{"objeto": e["objeto"], "desde_dg": int(e.get("desde_dg") or 1)} for e in equipo])
    post.content = f"# {str(nombre).strip()}\n" + (f"\n{equipo_basico.strip()}\n" if equipo_basico.strip() else "")
    escribir(destino, post)
    if ruta and ruta.exists() and ruta.resolve() != destino.resolve():
        ruta.unlink()
    return destino


# ---------- tablas de un mundo cualquiera (pantalla de mundos) ----------

DADOS = (4, 6, 8, 10, 12, 20, 30, 100)


def tablas_de(raiz: Path) -> list[dict]:
    """Las tablas del mundo: [{slug, nombre, dado, tipo, genero, entradas, usadas, fichero}]."""
    d = raiz / "Tablas"
    if not d.is_dir():
        return []
    salida = []
    for f in sorted(d.glob("*.md"), key=lambda f: f.stem.lower()):
        try:
            post, _, filas = leer_tabla(f)
        except Exception:
            continue
        meta = post.metadata
        titulo = re.search(r"^# (.+)$", post.content, re.M)
        salida.append({"slug": meta.get("slug") or slug(f.stem), "nombre": (titulo.group(1).strip() if titulo else f.stem),
                       "dado": int(meta.get("dado") or 30), "tipo": meta.get("tipo_tabla") or "", "genero": meta.get("genero") or "",
                       "entradas": len(filas), "usadas": sum(e["usado"] for e in filas), "fichero": f.name})
    return salida


def tabla_de(raiz: Path, slug_: str) -> tuple[Path, frontmatter.Post, list[str], list[dict]] | None:
    ruta = _ruta_tabla(raiz, slug_)
    if not ruta:
        return None
    post, lineas, filas = leer_tabla(ruta)
    return ruta, post, lineas, filas


def slug_nuevo(raiz: Path, nombre: str) -> str:
    base = "tabla_" + slug(nombre).replace("-", "_")
    s, n = base, 2
    while _ruta_tabla(raiz, s):
        s, n = f"{base}_{n}", n + 1
    return s


def guardar_tabla(raiz: Path, slug_: str | None, nombre: str, dado: int, textos: list[str],
                  tipo: str = "", genero: str = "") -> str:
    """Crea o rehace una tabla con esas entradas (una por elemento). Las que ya estaban conservan su identificador y su marca."""
    nombre = _una_linea(nombre) or "Tabla sin nombre"
    textos = [_una_linea(t) for t in textos if _una_linea(t)]
    hallada = tabla_de(raiz, slug_) if slug_ else None
    if hallada:
        ruta, post, lineas, filas = hallada
    else:
        slug_ = slug_nuevo(raiz, nombre)
        ruta, post, lineas, filas = None, frontmatter.Post("", tipo="tabla", slug=slug_), [], []
    post.metadata.update({"tipo": "tabla", "slug": slug_, "dado": int(dado or 30)})
    for clave, valor in (("tipo_tabla", tipo), ("genero", genero)):
        if valor:
            post.metadata[clave] = valor
    previas = {}
    for e in filas:
        previas.setdefault(e["texto"], []).append(e)
    nuevas, usados = [], {e["bid"] for e in filas}
    n = 1
    for t in textos:
        if previas.get(t):
            e = previas[t].pop(0)
        else:
            while f"t{n}" in usados:
                n += 1
            e = {"bid": f"t{n}", "texto": t, "usado": False}
            usados.add(e["bid"])
        nuevas.append(linea_entrada(e))
    # se conserva el texto de la nota que no son entradas (introducción, notas), con el título al día
    resto = [l for i, l in enumerate(lineas) if i not in {e["linea"] for e in filas}]
    while resto and not resto[-1].strip():
        resto.pop()
    resto = [l for l in resto if not l.startswith("# ")]
    while resto and not resto[0].strip():
        resto.pop(0)
    post.content = "\n".join([f"# {nombre}", ""] + (resto + [""] if resto else []) + nuevas)
    destino = raiz / "Tablas" / nombre_fichero(nombre)
    if ruta and destino != ruta and destino.exists():
        destino = ruta                                      # otro fichero con ese nombre: se queda donde estaba
    elif not ruta and destino.exists():
        destino = destino.with_name(f"{destino.stem} ({slug_}).md")
    escribir(destino, post)
    if ruta and ruta != destino:
        ruta.unlink(missing_ok=True)
    return slug_


def borrar_tabla(raiz: Path, slug_: str, papelera: Path) -> bool:
    ruta = _ruta_tabla(raiz, slug_)
    if not ruta:
        return False
    papelera.mkdir(parents=True, exist_ok=True)
    destino = papelera / f"{raiz.name} - {ruta.name}"
    n = 2
    while destino.exists():
        destino, n = papelera / f"{raiz.name} - {ruta.stem} ({n}).md", n + 1
    ruta.replace(destino)
    return True
