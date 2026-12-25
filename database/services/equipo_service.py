"""Catálogo de equipo del mundo activo (`Sistema/Equipo.md`) y su reparto en las categorías de PNJ.

El id de un objeto es su nombre en minúsculas y sin acentos («cuchillo-de-cocina»).
"""
from dataclasses import dataclass

from utils import mundo_datos as md


@dataclass
class Objeto:
    id: str
    nombre: str
    descripcion: str | None
    precio: float | None
    sistema: str
    categoria: str | None


@dataclass
class Asignacion:
    equipo_id: str
    nombre: str
    nivel_minimo: int


def _sistema() -> str:
    return (md.mundo() or {}).get("sistema") or ""


def _objeto(i: dict) -> Objeto:
    return Objeto(md.slug(i["nombre"]), i["nombre"], i.get("descripcion"), i.get("precio"), _sistema(), i.get("categoria"))


def _leer() -> list[dict]:
    try:
        return md.leer_equipo()
    except md.SinMundo:
        return []


def list_equipo(sistema: str | None = None) -> list[Objeto]:
    return [_objeto(i) for i in sorted(_leer(), key=lambda i: i["nombre"].lower())]


def get_item(item_id: str) -> Objeto | None:
    return next((o for o in list_equipo() if o.id == item_id), None)


def get_or_create_item(nombre: str, descripcion: str | None = None, precio: float | None = None,
                       sistema: str | None = None, categoria: str | None = None) -> Objeto | None:
    with md.CERROJO:
        items = _leer()
        nombre = md._una_linea(nombre)
        existente = next((i for i in items if md.slug(i["nombre"]) == md.slug(nombre)), None)
        if existente:
            return _objeto(existente)
        nuevo = {"nombre": nombre, "descripcion": descripcion, "precio": precio, "categoria": categoria}
        try:
            md.escribir_equipo(None, items + [nuevo])
        except md.SinMundo:
            return None
        return _objeto(nuevo)


def _renombrar_en_categorias(viejo: str, nuevo: str | None) -> None:
    """Cambia (o quita, si nuevo es None) un objeto en el equipo de todas las categorías de PNJ."""
    for c in md.leer_categorias():
        if not any(md.slug(e["objeto"]) == md.slug(viejo) for e in c["equipo"]):
            continue
        equipo = [e if md.slug(e["objeto"]) != md.slug(viejo) else {**e, "objeto": nuevo}
                  for e in c["equipo"] if nuevo is not None or md.slug(e["objeto"]) != md.slug(viejo)]
        md.escribir_categoria(None, c["nombre"], c["stats_config"], equipo, c["equipo_basico"], c["ruta"])


def update_item(item_id: str, nombre: str | None = None, descripcion: str | None = None,
                precio: float | None = None, categoria: str | None = None) -> Objeto | None:
    with md.CERROJO:
        items = _leer()
        item = next((i for i in items if md.slug(i["nombre"]) == item_id), None)
        if not item:
            return None
        viejo = item["nombre"]
        if nombre is not None and md._una_linea(nombre):
            item["nombre"] = md._una_linea(nombre)
        if descripcion is not None:
            item["descripcion"] = descripcion
        if precio is not None:
            item["precio"] = precio
        if categoria is not None:
            item["categoria"] = categoria
        md.escribir_equipo(None, items)
        if item["nombre"] != viejo:
            _renombrar_en_categorias(viejo, item["nombre"])
        return _objeto(item)


def delete_item(item_id: str) -> bool:
    with md.CERROJO:
        items = _leer()
        item = next((i for i in items if md.slug(i["nombre"]) == item_id), None)
        if not item:
            return False
        md.escribir_equipo(None, [i for i in items if i is not item])
        _renombrar_en_categorias(item["nombre"], None)
        return True


def _categoria(categoria_id: str) -> dict | None:
    try:
        return next((c for c in md.leer_categorias() if c["id"] == categoria_id), None)
    except md.SinMundo:
        return None


def asignar_a_categoria(categoria_id: str, equipo_id: str, nivel_minimo: int = 1) -> bool:
    with md.CERROJO:
        cat, obj = _categoria(categoria_id), get_item(equipo_id)
        if not cat or not obj:
            return False
        equipo = [e for e in cat["equipo"] if md.slug(e["objeto"]) != equipo_id]
        equipo.append({"objeto": obj.nombre, "desde_dg": int(nivel_minimo or 1)})
        equipo.sort(key=lambda e: (int(e.get("desde_dg") or 1), e["objeto"].lower()))
        md.escribir_categoria(None, cat["nombre"], cat["stats_config"], equipo, cat["equipo_basico"], cat["ruta"])
        return True


def desasignar_de_categoria(categoria_id: str, equipo_id: str) -> bool:
    with md.CERROJO:
        cat = _categoria(categoria_id)
        if not cat:
            return False
        equipo = [e for e in cat["equipo"] if md.slug(e["objeto"]) != equipo_id]
        if len(equipo) == len(cat["equipo"]):
            return False
        md.escribir_categoria(None, cat["nombre"], cat["stats_config"], equipo, cat["equipo_basico"], cat["ruta"])
        return True


def list_asignaciones_categoria(categoria_id: str) -> list[Asignacion]:
    cat = _categoria(categoria_id)
    if not cat:
        return []
    return sorted((Asignacion(md.slug(e["objeto"]), e["objeto"], int(e.get("desde_dg") or 1)) for e in cat["equipo"]),
                  key=lambda a: (a.nivel_minimo, a.nombre.lower()))
