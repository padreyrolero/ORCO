"""Categorías del PNJ rápido (Tabernero, Guardia…). Viven en `Sistema/Categorías de PNJ/` del mundo activo.

El id de una categoría es el nombre de su nota en minúsculas y sin acentos («bandido-mercenario»). Un mundo sin
categorías no tiene ninguna hasta que se crean (o se piden las 4 de ejemplo con sembrar_ejemplo).
"""
import random
from dataclasses import dataclass, field
from pathlib import Path

from utils import mundo_datos as md


@dataclass
class Categoria:
    id: str
    nombre: str
    sistema: str
    stats_config: dict
    equipo_basico: str
    equipo: list = field(default_factory=list)
    ruta: Path | None = None

    def stats_dict(self) -> dict:
        return dict(self.stats_config or {})

    def calcular_stats(self, dg: int) -> dict:
        """Valor de cada característica = min(base + bonus_dg * DG, tope)."""
        resultado = {}
        for attr, cfg in self.stats_dict().items():
            cfg = cfg or {}
            valor = cfg.get("base", 0) + cfg.get("bonus_dg", 0) * dg
            if cfg.get("tope") is not None:
                valor = min(valor, cfg["tope"])
            resultado[attr] = valor
        return resultado

    def equipo_por_dg(self, dg: int) -> list[str]:
        """Objetos de la categoría cuyo nivel mínimo sea <= DG, por nivel."""
        return [e["objeto"] for e in sorted(self.equipo, key=lambda e: int(e.get("desde_dg") or 1))
                if int(e.get("desde_dg") or 1) <= dg]


def sembrar_ejemplo() -> int:
    """Crea en el mundo activo las categorías de ejemplo que falten (y su equipo). Devuelve cuántas creó."""
    with md.CERROJO:
        existentes = {c["id"] for c in md.leer_categorias()}
        creadas = 0
        from database.seed import PNJ_CATEGORIAS_EJEMPLO
        from database.services import equipo_service
        for c in PNJ_CATEGORIAS_EJEMPLO:
            if md.slug(md.nombre_fichero(c["nombre"])[:-3]) in existentes:
                continue
            for objeto, _ in c["equipo"]:
                equipo_service.get_or_create_item(objeto)
            md.escribir_categoria(None, c["nombre"], c["stats_config"], [{"objeto": o, "desde_dg": n} for o, n in c["equipo"]])
            creadas += 1
        return creadas


def _sembrar_ejemplo() -> None:
    from database.seed import PNJ_CATEGORIAS_EJEMPLO
    from database.services import equipo_service
    for c in PNJ_CATEGORIAS_EJEMPLO:
        for objeto, _ in c["equipo"]:
            equipo_service.get_or_create_item(objeto)
        md.escribir_categoria(None, c["nombre"], c["stats_config"],
                              [{"objeto": o, "desde_dg": n} for o, n in c["equipo"]])


def list_categorias(sistema: str | None = None) -> list[Categoria]:
    with md.CERROJO:
        try:
            datos = md.leer_categorias()
        except md.SinMundo:
            return []
    sistema_mundo = (md.mundo() or {}).get("sistema") or ""
    return [Categoria(c["id"], c["nombre"], sistema_mundo, c["stats_config"], c["equipo_basico"], c["equipo"], c["ruta"])
            for c in datos]


def get_categoria(categoria_id: str) -> Categoria | None:
    return next((c for c in list_categorias() if c.id == str(categoria_id)), None)


def add_categoria(nombre: str, stats_config: dict, equipo_basico: str, sistema: str | None = None) -> Categoria | None:
    with md.CERROJO:
        try:
            list_categorias()
            ruta = md.escribir_categoria(None, nombre, stats_config or {}, [], equipo_basico or "")
        except md.SinMundo:
            return None
        return get_categoria(md.slug(ruta.stem))


def update_categoria(categoria_id: str, nombre: str | None = None, stats_config: dict | None = None,
                     equipo_basico: str | None = None) -> Categoria | None:
    with md.CERROJO:
        cat = get_categoria(categoria_id)
        if not cat:
            return None
        ruta = md.escribir_categoria(None, (nombre or "").strip() or cat.nombre,   # ValueError si el nombre ya es de otra
                                     cat.stats_config if stats_config is None else stats_config, cat.equipo,
                                     cat.equipo_basico if equipo_basico is None else equipo_basico, cat.ruta)
        return get_categoria(md.slug(ruta.stem))


def delete_categoria(categoria_id: str) -> bool:
    with md.CERROJO:
        cat = get_categoria(categoria_id)
        if not cat or not cat.ruta:
            return False
        cat.ruta.unlink(missing_ok=True)
        return True


def categoria_al_azar(sistema: str | None = None) -> Categoria | None:
    cats = list_categorias()
    return random.choice(cats) if cats else None


def generar_pnj(categoria_id: str, dg: int) -> dict | None:
    cat = get_categoria(categoria_id)
    if not cat:
        return None
    return {
        "categoria": cat.nombre,
        "dg": dg,
        "stats": cat.calcular_stats(dg),
        "equipo": cat.equipo_por_dg(dg),
    }


def descripcion_plantilla(nombre: str, categoria: str, rasgos: list[dict]) -> str:
    """Compone una descripción simple (sin IA) a partir de las frases de los
    rasgos seleccionados."""
    if not rasgos:
        return f"{nombre} es {categoria.lower()}. No se ha marcado ningún rasgo distintivo."
    frases = [r["frase"] for r in rasgos]
    if len(frases) == 1:
        cuerpo = frases[0]
    else:
        cuerpo = ", ".join(frases[:-1]) + " y " + frases[-1]
    return f"{nombre} es {categoria.lower()}: {cuerpo}."
