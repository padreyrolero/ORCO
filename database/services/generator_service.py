"""Tablas aleatorias editables (rumores, ganchos, clima…). Viven en `Tablas/` del mundo activo (ver utils/mundo_datos.py).

El id de una entrada es «<slug>:<tN>»: el slug de la tabla y el identificador de la línea en la nota.
"""
import random
from dataclasses import dataclass
from pathlib import Path

import frontmatter

from utils import mundo_datos as md


@dataclass
class Entrada:
    id: str
    texto: str
    orden: int
    usado: bool


def _entradas(slug: str, ruta: Path) -> list[Entrada]:
    _, _, filas = md.leer_tabla(ruta)
    return [Entrada(f"{slug}:{e['bid']}", e["texto"], i, e["usado"]) for i, e in enumerate(filas, 1)]


def _ruta(slug: str) -> Path | None:
    try:
        return md.ruta_tabla(slug)
    except md.SinMundo:
        return None


def _semilla(slug: str, rules_dir: str | None) -> Path | None:
    """Si el grimorio tiene la regla `<slug>.md` con su tabla, se copia al mundo como nota de Tablas/."""
    if not rules_dir:
        return None
    regla = Path(rules_dir) / f"{slug}.md"
    if not regla.is_file():
        return None
    try:
        post = frontmatter.load(str(regla))
        from database.seed import _parse_markdown_table_second_column
        textos = _parse_markdown_table_second_column(post.content)
        nombre = post.metadata.get("nombre") or post.metadata.get("title") or slug
        return md.crear_tabla(slug, nombre, int(post.metadata.get("dado") or 30), textos)
    except (md.SinMundo, OSError, ValueError):
        return None


def list_entries(slug: str, rules_dir: str | None = None) -> list[Entrada]:
    with md.CERROJO:
        ruta = _ruta(slug) or _semilla(slug, rules_dir)
        return _entradas(slug, ruta) if ruta else []


def _nombre_de_slug(slug: str) -> str:
    return slug.removeprefix("generador_").replace("_", " ").strip().capitalize() or slug


def add_entry(slug: str, texto: str) -> Entrada | None:
    with md.CERROJO:
        ruta = _ruta(slug)
        if not ruta:
            try:
                ruta = md.crear_tabla(slug, _nombre_de_slug(slug))
            except md.SinMundo:
                return None
        post, lineas, filas = md.leer_tabla(ruta)
        nueva = {"bid": md.nuevo_bid(filas), "texto": texto.strip(), "usado": False}
        pos = filas[-1]["linea"] + 1 if filas else len(lineas)
        if not filas and lineas and lineas[-1].strip():
            lineas.append("")
            pos += 1
        lineas.insert(pos, md.linea_entrada(nueva))
        post.content = "\n".join(lineas)
        md.escribir(ruta, post)
        return Entrada(f"{slug}:{nueva['bid']}", nueva["texto"], len(filas) + 1, False)


def _localizar(entry_id: str):
    slug, _, bid = str(entry_id).rpartition(":")
    ruta = _ruta(slug) if slug else None
    if not ruta:
        return None
    post, lineas, filas = md.leer_tabla(ruta)
    for i, e in enumerate(filas, 1):
        if e["bid"] == bid:
            return ruta, post, lineas, e, i, slug
    return None


def update_entry(entry_id: str, texto: str | None = None, usado: bool | None = None) -> Entrada | None:
    with md.CERROJO:
        hallado = _localizar(entry_id)
        if not hallado:
            return None
        ruta, post, lineas, e, orden, slug = hallado
        if texto is not None and texto.strip():
            e["texto"] = texto.strip()
        if usado is not None:
            e["usado"] = bool(usado)
        lineas[e["linea"]] = md.linea_entrada(e)
        post.content = "\n".join(lineas)
        md.escribir(ruta, post)
        return Entrada(f"{slug}:{e['bid']}", e["texto"], orden, e["usado"])


def delete_entry(entry_id: str) -> bool:
    with md.CERROJO:
        hallado = _localizar(entry_id)
        if not hallado:
            return False
        ruta, post, lineas, e, _, _ = hallado
        del lineas[e["linea"]]
        post.content = "\n".join(lineas)
        md.escribir(ruta, post)
        return True


def reset_usados(slug: str) -> None:
    """Desmarca todas las entradas de una tabla (para empezar una sesión nueva)."""
    with md.CERROJO:
        ruta = _ruta(slug)
        if not ruta:
            return
        post, lineas, filas = md.leer_tabla(ruta)
        for e in filas:
            e["usado"] = False
            lineas[e["linea"]] = md.linea_entrada(e)
        post.content = "\n".join(lineas)
        md.escribir(ruta, post)


def roll(slug: str, evitar_usadas: bool = True) -> Entrada | None:
    """
    Elige una entrada al azar. Si evitar_usadas y quedan sin usar, solo entre esas (para no repetir en la misma
    sesión); si están todas usadas, entre todas. Marca la elegida como usada.
    """
    entradas = list_entries(slug)
    if not entradas:
        return None
    pool = [e for e in entradas if not e.usado] if evitar_usadas else entradas
    elegido = random.choice(pool or entradas)
    return update_entry(elegido.id, usado=True)
