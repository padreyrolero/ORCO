"""Relaciones entre personajes, escritas en sus notas (para el Mapa de relaciones).

En la cabecera de la nota de un PJ, un PNJ o cualquier nota del mundo:

    relaciones:
    - "[[Mirela]] (amor no correspondido, tenso)"
    - "[[Bram]] (amistad, bien)"
    relaciones_pos:
      El vado de las sales: [3, 2]          # dónde está en el tablero de cada campaña (columna, fila del hexágono)

- Cada relación es «[[Nota]] (texto libre, tono)». El tono, opcional y al final del paréntesis, da el color de la línea:
  bien, mal, tenso o familia. Sin paréntesis vale también: «[[Bram]]».
- Se lee también el formato de texto de antes: relaciones: "Tobías (lealtad), Mirela (atracción/desconfianza)",
  con o sin [[ ]].
- Las relaciones son **recíprocas**: basta con escribirla en una de las dos notas. Si las dos la tienen, es la misma línea
  con los dos textos.
- Estar en el tablero de una campaña es tener posición en él (relaciones_pos).
"""
import os
import re
from pathlib import Path

import yaml

CLAVE, CLAVE_POS = "relaciones", "relaciones_pos"
TONOS = ("bien", "mal", "tenso", "familia")
_ENLACE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
_CABECERA = re.compile(r"^---\n(.*?)\n---\n?", re.S)


class NotaInvalida(ValueError):
    pass


# ───────────────────────────────── leer
def cabecera(texto: str) -> tuple[dict, str, bool]:
    """(frontmatter, cuerpo, tenía cabecera). Una cabecera que no es YAML válido lanza NotaInvalida."""
    m = _CABECERA.match(texto)
    if not m:
        return {}, texto, False
    try:
        datos = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as e:
        raise NotaInvalida(f"la cabecera no se puede leer: {e}")
    if not isinstance(datos, dict):
        raise NotaInvalida("la cabecera no es una lista de propiedades")
    return datos, texto[m.end():], True


def _trozos(texto: str) -> list[str]:
    """Parte «A (x, y), B (z)» por las comas de fuera de los paréntesis y los corchetes."""
    out, nivel, actual = [], 0, ""
    for ch in texto:
        if ch in "([":
            nivel += 1
        elif ch in ")]":
            nivel = max(0, nivel - 1)
        if ch in ",;\n" and nivel == 0:
            out.append(actual)
            actual = ""
        else:
            actual += ch
    out.append(actual)
    return [t.strip() for t in out if t.strip()]


def leer_relacion(texto: str) -> dict | None:
    """«[[Mirela]] (amor no correspondido, tenso)» → {"a": "Mirela", "texto": "amor no correspondido", "tono": "tenso"}."""
    texto = str(texto or "").strip()
    if not texto:
        return None
    m = re.match(r"^(.*?)\s*\((.*)\)\s*$", texto, re.S)
    quien, detalle = (m.group(1), m.group(2)) if m else (texto, "")
    enlace = _ENLACE.search(quien)
    nombre = (enlace.group(1) if enlace else quien).strip()
    if not nombre:
        return None
    tono = ""
    partes = [p.strip() for p in detalle.split(",")] if detalle else []
    if partes and partes[-1].lower() in TONOS:
        tono = partes.pop().lower()
    return {"a": nombre, "texto": ", ".join(p for p in partes if p), "tono": tono}


def relaciones_de(meta: dict) -> list[dict]:
    valor = meta.get(CLAVE)
    if isinstance(valor, str):
        crudos = _trozos(valor)
    elif isinstance(valor, list):
        crudos = [str(x) for x in valor if x is not None]
    else:
        crudos = []
    return [r for r in (leer_relacion(c) for c in crudos) if r]


def escribir_relacion(nombre: str, texto: str = "", tono: str = "") -> str:
    detalle = ", ".join(x for x in (str(texto or "").strip(), tono if tono in TONOS else "") if x)
    return f"[[{nombre}]]" + (f" ({detalle})" if detalle else "")


def menciones(cuerpo: str) -> set[str]:
    """Las notas que menciona el texto con [[ ]] (uniones sin tipo); sin las imágenes (![[…]])."""
    return {m.group(1).strip() for m in _ENLACE.finditer(cuerpo or "")
            if not cuerpo[max(0, m.start() - 1):m.start()] == "!" and not re.search(r"\.(png|jpe?g|gif|webp|svg|pdf)$", m.group(1), re.I)}


def posicion(meta: dict, campana: str) -> tuple[int, int] | None:
    pos = meta.get(CLAVE_POS)
    if isinstance(pos, dict):
        p = pos.get(campana)
        if isinstance(p, (list, tuple)) and len(p) == 2 and all(isinstance(x, int) and not isinstance(x, bool) for x in p):
            return int(p[0]), int(p[1])
    return None


# ───────────────────────────────── facciones
# Una facción es una nota con «tipo: facción» (la plantilla de Campaña). Se pertenece a ella de dos formas, que valen las dos:
#   en el personaje:   faccion: "[[Hermandad del Puente]]"   (o una lista, para varias; también «facciones:»)
#   en la facción:     ## Miembros  - [[Tobías]]
# Si la nota de la facción tiene «color: "#3f767c"», es su color en el tablero.
CLAVE_FACCION = "faccion"
_COLOR = re.compile(r"^#[0-9a-fA-F]{6}$")


def es_faccion(meta: dict) -> bool:
    return str(meta.get("tipo") or "").strip().lower() in ("facción", "faccion")


def facciones_de(meta: dict) -> list[str]:
    """Los nombres de las facciones que declara la nota de un personaje (en el orden en que las escribe)."""
    salida = []
    for clave in (CLAVE_FACCION, "facciones", "facción"):
        valor = meta.get(clave)
        crudos = _trozos(valor) if isinstance(valor, str) else [str(x) for x in valor if x is not None] if isinstance(valor, list) else []
        for c in crudos:
            m = _ENLACE.search(c)
            nombre = (m.group(1) if m else c).strip()
            if nombre and nombre.lower() not in {s.lower() for s in salida}:
                salida.append(nombre)
    return salida


def miembros_de(cuerpo: str) -> list[str]:
    """Los [[enlaces]] del apartado «## Miembros» de la nota de una facción."""
    m = re.search(r"^#{1,6}\s*Miembros\s*$(.*?)(?=^#{1,6}\s|\Z)", cuerpo or "", re.M | re.S | re.I)
    return [x.group(1).strip() for x in _ENLACE.finditer(m.group(1))] if m else []


def color_de(meta: dict) -> str | None:
    c = str(meta.get("color") or "").strip()
    return c if _COLOR.match(c) else None


def poner_faccion(ruta: Path, faccion: str, quitar: bool = False) -> None:
    """Añade o quita «[[faccion]]» en la propiedad faccion: de la nota (pasa a lista si hacía falta)."""
    def cambio(meta):
        lista = [x for x in facciones_de(meta) if x.lower() != faccion.lower()]
        if not quitar:
            lista.append(faccion)
        for clave in ("facciones", "facción"):
            meta.pop(clave, None)
        meta[CLAVE_FACCION] = [f"[[{x}]]" for x in lista]
    cambiar(ruta, cambio)


# ───────────────────────────────── escribir (solo la cabecera; el resto de la nota queda igual)
class _Par(list):
    """[columna, fila]: se escribe en una línea ([3, 2])."""


class _Volcador(yaml.SafeDumper):
    pass


_Volcador.add_representer(_Par, lambda d, v: d.represent_sequence("tag:yaml.org,2002:seq", v, flow_style=True))


def _volcar(meta: dict, cuerpo: str, tenia: bool, original: str) -> str:
    if not meta:                                                 # sin propiedades: sin cabecera
        return cuerpo.lstrip("\n") if tenia else original
    if isinstance(meta.get(CLAVE_POS), dict):
        meta[CLAVE_POS] = {k: _Par(v) if isinstance(v, list) else v for k, v in meta[CLAVE_POS].items()}
    cab = yaml.dump(meta, Dumper=_Volcador, allow_unicode=True, sort_keys=False, width=1000)
    if tenia:
        return f"---\n{cab}---\n" + cuerpo
    return f"---\n{cab}---\n\n" + original.lstrip("\n")       # nota sin cabecera: se le pone una arriba


def cambiar(ruta: Path, cambio) -> dict:
    """Lee la nota, aplica cambio(meta) (que modifica el diccionario) y la guarda de forma atómica, con permisos 664
    y conservando el grupo (el WebDAV de Obsidian). Devuelve el meta nuevo."""
    ruta = Path(ruta)
    original = ruta.read_text(encoding="utf-8")
    meta, cuerpo, tenia = cabecera(original)
    cambio(meta)
    for k in (CLAVE, CLAVE_POS, CLAVE_FACCION):                   # vacías: fuera, para no dejar propiedades sin nada
        if k in meta and meta[k] in (None, "", [], {}):
            del meta[k]
    texto = _volcar(meta, cuerpo, tenia, original)
    tmp = ruta.with_name(f".{ruta.name}.orco-tmp")
    tmp.write_text(texto, encoding="utf-8")
    try:
        st = ruta.stat()
        os.chown(tmp, -1, st.st_gid)
    except OSError:
        pass
    os.chmod(tmp, 0o664)
    os.replace(tmp, ruta)
    return meta


def poner_posicion(ruta: Path, campana: str, c: int | None, r: int | None = None) -> None:
    """Coloca la nota en el tablero de la campaña (c, r) o la quita (c=None)."""
    def cambio(meta):
        pos = meta.get(CLAVE_POS) if isinstance(meta.get(CLAVE_POS), dict) else {}
        if c is None:
            pos.pop(campana, None)
        else:
            pos[campana] = [int(c), int(r)]
        meta[CLAVE_POS] = pos
    cambiar(ruta, cambio)


def poner_relacion(ruta: Path, con: str, texto: str = "", tono: str = "", quitar: bool = False, antes: str | None = None) -> None:
    """Añade, cambia o quita en la nota la relación con «con» (por nombre de nota). Si la nota las tenía en el formato de
    texto de antes, pasan a lista. `antes`: el nombre con el que estaba escrita (si se ha cambiado de nota)."""
    def cambio(meta):
        lista = relaciones_de(meta)
        viejo = (antes or con).lower()
        lista = [x for x in lista if x["a"].lower() != viejo and x["a"].lower() != con.lower()]
        if not quitar:
            lista.append({"a": con, "texto": texto, "tono": tono})
        meta[CLAVE] = [escribir_relacion(x["a"], x["texto"], x["tono"]) for x in lista]
    cambiar(ruta, cambio)
