"""Tablas de referencia de un sistema de juego: una nota Markdown por tabla, con una tabla Markdown dentro.

    ---
    tipo: tabla de referencia
    descripcion: Ajustes por Fuerza
    ---
    | Fuerza | Prob. golpe | Aj. daño |
    |---|---|---|
    | 3 | -3 | -1 |
    | 4-5 | -2 | -1 |

La primera columna dice la fila: un texto («Combatiente»), un número («3») o un tramo («4-5», «19+»). Las celdas con un
número se leen como número; «—» o vacía, como «no hay». El nombre de la tabla es el del fichero.

Se leen en capas, y cada una manda sobre la anterior (por nombre de tabla):
  1. las de serie del sistema (sistemas/<sistema>/Tablas de referencia/), de ejemplo;
  2. las privadas (ORCO_TABLAS_PRIVADAS/<id del sistema>/), p. ej. las completas de un manual, que no se publican;
  3. las del mundo (<mundo>/Sistema/Tablas de referencia/), si el usuario edita alguna.
"""
import os
import re
from pathlib import Path

CARPETA = "Tablas de referencia"
NADA = {"", "—", "–", "-", "n/a"}


def _celdas(linea: str) -> list[str]:
    linea = linea.strip()
    if linea.startswith("|"):
        linea = linea[1:]
    if linea.endswith("|") and not linea.endswith("\\|"):
        linea = linea[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", linea)]


def valor(texto: str):
    """«3» → 3, «-1.5» → -1.5, «—» → None, el resto tal cual. La coma no es decimal: «1,4» es un texto (p. ej. «niveles 1 y 4»)."""
    t = str(texto).strip()
    if t.lower() in NADA:
        return None
    m = re.fullmatch(r"([+\-−]?)\s*(\d+)(?:\.(\d+))?", t)
    if m:
        n = float(f"{m.group(2)}.{m.group(3)}") if m.group(3) else int(m.group(2))
        return -n if m.group(1) in ("-", "−") else n
    return t


def leer_nota(ruta: Path) -> dict | None:
    """{nombre, descripcion, columnas, filas} de la primera tabla Markdown de la nota (None si no tiene)."""
    try:
        texto = Path(ruta).read_text(encoding="utf-8")
    except OSError:
        return None
    meta, cuerpo = {}, texto
    m = re.match(r"^---\n(.*?)\n---\n?", texto, re.S)
    if m:
        cuerpo = texto[m.end():]
        for linea in m.group(1).splitlines():
            if ":" in linea:
                k, v = linea.split(":", 1)
                meta[k.strip()] = v.strip().strip("'\"")
    lineas = cuerpo.splitlines()
    for i in range(len(lineas) - 1):
        if lineas[i].strip().startswith("|") and re.fullmatch(r"\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*", lineas[i + 1]):
            columnas = _celdas(lineas[i])
            filas = []
            for linea in lineas[i + 2:]:
                if not linea.strip().startswith("|"):
                    break
                c = _celdas(linea)
                filas.append((c + [""] * len(columnas))[:len(columnas)])
            return {"nombre": Path(ruta).stem, "descripcion": meta.get("descripcion", ""), "columnas": columnas, "filas": filas}
    return None


def leer_carpeta(carpeta) -> dict:
    carpeta = Path(carpeta)
    if not carpeta.is_dir():
        return {}
    salida = {}
    for p in sorted(carpeta.glob("*.md")):
        if p.name.startswith(("_", ".")) or p.stem.upper() == "LEEME":
            continue
        t = leer_nota(p)
        if t:
            t["ruta"] = str(p)
            salida[t["nombre"]] = t
    return salida


def carpeta_privada(sistema_id: str) -> Path | None:
    base = os.environ.get("ORCO_TABLAS_PRIVADAS")
    return Path(base).expanduser() / sistema_id if base else None


_cache: dict = {}


def _firma(carpetas) -> tuple:
    f = []
    for c in carpetas:
        if c and Path(c).is_dir():
            f.append((str(c), max([p.stat().st_mtime for p in Path(c).glob("*.md")] + [Path(c).stat().st_mtime])))
        else:
            f.append((str(c), None))
    return tuple(f)


def capas(sistema_id: str, serie: Path | None, mundo: Path | None) -> dict:
    """Todas las tablas del sistema con la capa de la que salen («serie», «privada», «mundo»). Con caché por fecha."""
    carpetas = [serie / CARPETA if serie else None, carpeta_privada(sistema_id), mundo / CARPETA if mundo else None]
    clave = (sistema_id,) + _firma(carpetas)
    if clave in _cache:
        return _cache[clave]
    salida = {}
    for origen, c in zip(("serie", "privada", "mundo"), carpetas):
        for nombre, t in (leer_carpeta(c) if c else {}).items():
            salida[nombre] = {**t, "origen": origen}
    if len(_cache) > 20:
        _cache.clear()
    _cache[clave] = salida
    return salida


# ───────────────────────────────── buscar en una tabla
def _encaja(celda: str, buscado) -> bool:
    t = str(celda).strip()
    if isinstance(buscado, (int, float)) and not isinstance(buscado, bool):
        m = re.fullmatch(r"(-?\d+)\s*(?:-\s*(-?\d+)|(\+))?", t)
        if m:
            a = int(m.group(1))
            if m.group(3):
                return buscado >= a
            b = int(m.group(2)) if m.group(2) else a
            return min(a, b) <= buscado <= max(a, b)
        return False
    return t.lower() == str(buscado).strip().lower()


def fila(tabla: dict, buscado, ajustar: bool = True) -> dict | None:
    """La fila cuya primera columna encaja con «buscado» como {columna: valor}. Con un número fuera de la tabla y
    ajustar=True, la primera o la última fila numérica (como «una FUE 2 cuenta como 3»)."""
    if not tabla:
        return None
    num = buscado
    if isinstance(buscado, str) and re.fullmatch(r"-?\d+", buscado.strip()):
        num = int(buscado)
    for f in tabla["filas"]:
        if _encaja(f[0], num):
            return {c: valor(v) for c, v in zip(tabla["columnas"], f)}
    if ajustar and isinstance(num, (int, float)):
        numericas = []
        for f in tabla["filas"]:
            m = re.match(r"\s*(-?\d+)", str(f[0]))
            if m:
                numericas.append((int(m.group(1)), f))
        if numericas:
            numericas.sort(key=lambda x: x[0])
            f = numericas[0][1] if num < numericas[0][0] else numericas[-1][1]
            return {c: valor(v) for c, v in zip(tabla["columnas"], f)}
    return None


def celda(tabla: dict, buscado, columna: str, ajustar: bool = True):
    f = fila(tabla, buscado, ajustar)
    if not f:
        return None
    if columna in f:
        return f[columna]
    baja = {k.lower(): v for k, v in f.items()}
    return baja.get(str(columna).lower())


# ───────────────────────────────── escribir (para el conversor y el editor)
def _texto(v) -> str:
    if v is None:
        return "—"
    if isinstance(v, bool):
        return "sí" if v else "no"
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v).replace("|", "\\|").replace("\n", " ")


def a_markdown(columnas: list, filas: list, descripcion: str = "") -> str:
    cab = f"---\ntipo: tabla de referencia\ndescripcion: {descripcion}\n---\n\n" if descripcion else "---\ntipo: tabla de referencia\n---\n\n"
    lineas = ["| " + " | ".join(_texto(c) for c in columnas) + " |", "|" + "|".join("---" for _ in columnas) + "|"]
    lineas += ["| " + " | ".join(_texto(x) for x in f) + " |" for f in filas]
    return cab + "\n".join(lineas) + "\n"
