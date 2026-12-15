"""Integración entre los módulos de O.R.C.O. (Mapa, Campaña, Mesa).
  GET /api/orco/monstruo?nombre=Lobo   busca la criatura: primero en el bestiario de la campaña (ORCO_BESTIARIO, el JSON
                                       de Foundry con pg_dado, ca, thac0…), luego en el grimorio del sistema activo.
                                       «Necrófago (Ghoul)» prueba «Necrófago (Ghoul)», «Ghoul» y «Necrófago».
"""
import json
import os
import re
import unicodedata
from pathlib import Path

from flask import Blueprint, current_app, jsonify, request, session

from systems.registry import get_system
from utils.markdown_content import load_markdown_content

bp = Blueprint("orco", __name__, url_prefix="/api/orco")


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def _bestiario():
    from modulos.hexmapa import servidor as hexmapa
    mundo = hexmapa.MUNDO
    ruta = os.environ.get("ORCO_BESTIARIO") or (str(mundo["ruta"] / "Bestiario/bestiario_es.json") if mundo else "")
    try:
        datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
        return datos if isinstance(datos, list) else []
    except (OSError, ValueError):
        return []


@bp.get("/monstruo")
def monstruo():
    nombre = request.args.get("nombre", "")
    partes = [nombre] + re.findall(r"\(([^)]+)\)", nombre) + [re.sub(r"\s*\(.*?\)", "", nombre)]
    buscados = [_norm(p) for p in partes if _norm(p)]
    for b in buscados:                                         # el bestiario de la campaña manda: es el que usan las tablas
        for m in _bestiario():
            if b in (_norm(m.get("nombre")), _norm(re.sub(r"\s*\(.*?\)", "", m.get("nombre", "")))):
                return jsonify({"encontrado": True, "fuente": "bestiario", "slug": None, "nombre": m["nombre"], "pg_dado": m.get("pg_dado") or "1d8",
                                "ca": m.get("ca"), "thac0": m.get("thac0"), "ataques": m.get("ataques"), "xp": m.get("xp")})
    sistema = get_system(session.get("active_system") or "adnd2e") or get_system("adnd2e")
    carpeta = sistema["resources"]["monsters"]
    if not os.path.isdir(carpeta):
        carpeta = get_system("adnd2e")["resources"]["monsters"]
    todos = load_markdown_content(carpeta)
    for b in buscados:                                         # primero exacto, luego «empieza por» (Lobo → Lobo, no Lobo huargo)
        for m in todos:
            if b in (_norm(m.get("nombre")), _norm(m.get("title")), _norm(m.get("slug"))):
                return jsonify({"encontrado": True, "slug": m.get("slug"), "nombre": m.get("nombre") or m.get("title"),
                                "dg": str(m.get("dg") or m.get("hp_roll") or "1"), "ca": m.get("ca") or m.get("ac")})
    for b in buscados:
        for m in todos:
            if _norm(m.get("nombre")).startswith(b + " "):
                return jsonify({"encontrado": True, "slug": m.get("slug"), "nombre": m.get("nombre"), "dg": str(m.get("dg") or "1"), "ca": m.get("ca")})
    return jsonify({"encontrado": False, "nombre": nombre, "dg": "1"})
