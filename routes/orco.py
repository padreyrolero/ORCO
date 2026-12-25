"""Integración entre los módulos de O.R.C.O. (Mapa, Campaña, Mesa).
  GET /api/orco/monstruo?nombre=Lobo   busca la criatura: primero en el Bestiario del mundo (un .md por criatura, con el
                                       esquema de su sistema), luego en el JSON antiguo (ORCO_BESTIARIO o
                                       Bestiario/bestiario_es.json, mientras exista) y por último en el grimorio del sistema.
                                       «Necrófago (Ghoul)» prueba «Necrófago (Ghoul)», «Ghoul» y «Necrófago».
"""
import json
import os
import re
import unicodedata
from pathlib import Path

from flask import Blueprint, jsonify, request

from database.services.system_state_service import get_active_system_id
from systems import fichas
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
    return jsonify(buscar_monstruo(request.args.get("nombre", "")))


def buscar_monstruo(nombre: str) -> dict:
    partes = [nombre] + re.findall(r"\(([^)]+)\)", nombre) + [re.sub(r"\s*\(.*?\)", "", nombre)]
    buscados = [_norm(p) for p in partes if _norm(p)]
    sistema = get_system(get_active_system_id())
    nombres = lambda m: (_norm(m.get("nombre")), _norm(re.sub(r"\s*\(.*?\)", "", str(m.get("nombre", "")))), _norm(m.get("slug")))

    carpeta = sistema.get("world_dirs", {}).get("criatura")           # 1. las fichas del mundo: mandan
    if carpeta:
        papel = lambda p, d: fichas.papel(sistema, "criatura", p, d)
        propias = fichas.listar(carpeta, sistema["sheets"]["criatura"])
        for b in buscados:
            for m in propias:
                if b in nombres(m):
                    return ({"encontrado": True, "fuente": "mundo", "slug": m["slug"], "nombre": m.get("nombre"),
                                    "pg_dado": str(m.get(papel("dado_vida", "pg_dado")) or m.get(papel("nivel", "dg")) or "1d8"),
                                    "dg": str(m.get(papel("nivel", "dg")) or "1"), "ca": m.get(papel("defensa", "ca")),
                                    "thac0": m.get(papel("ataque", "thac0")), "ataques": m.get("ataques"), "xp": m.get(papel("px", "px")),
                            "danio": m.get("daño"), "moral": m.get("moral"), "movimiento": m.get("movimiento")})
    for b in buscados:                                                  # 2. el JSON de antes (exportación de Foundry)
        for m in _bestiario():
            if b in nombres(m)[:2]:
                return ({"encontrado": True, "fuente": "bestiario", "slug": None, "nombre": m["nombre"], "pg_dado": m.get("pg_dado") or "1d8",
                                "ca": m.get("ca"), "thac0": m.get("thac0"), "ataques": m.get("ataques"), "xp": m.get("xp")})
    carpeta = sistema["resources"]["monsters"]                          # 3. el grimorio del sistema
    if not os.path.isdir(carpeta):
        carpeta = get_system("adnd2e")["resources"]["monsters"]
    todos = load_markdown_content(carpeta)
    for b in buscados:                                         # primero exacto, luego «empieza por» (Lobo → Lobo, no Lobo huargo)
        for m in todos:
            if b in (_norm(m.get("nombre")), _norm(m.get("title")), _norm(m.get("slug"))):
                return ({"encontrado": True, "slug": m.get("slug"), "nombre": m.get("nombre") or m.get("title"),
                                "dg": str(m.get("dg") or m.get("hp_roll") or "1"), "ca": m.get("ca") or m.get("ac")})
    for b in buscados:
        for m in todos:
            if _norm(m.get("nombre")).startswith(b + " "):
                return ({"encontrado": True, "slug": m.get("slug"), "nombre": m.get("nombre"), "dg": str(m.get("dg") or "1"), "ca": m.get("ca")})
    return ({"encontrado": False, "nombre": nombre, "dg": "1"})


# ───────────────────────── encuentros en la Mesa (tablas de Encuentros/ del mundo activo, en clave OSR)
import random

import yaml

DADOS_RE = re.compile(r"(\d*)d(\d+)\s*([+-]\s*\d+)?", re.I)


def _tirar(expr: str) -> tuple[int, str]:
    """Tira «2d4+1», «1d6 carros + 2d4 escoltas»… Devuelve el total de la primera tirada y el texto con cada tirada resuelta."""
    total = None

    def uno(m):
        nonlocal total
        n, c, k = int(m.group(1) or 1), int(m.group(2)), int((m.group(3) or "0").replace(" ", ""))
        t = sum(random.randint(1, c) for _ in range(n)) + k
        if total is None:
            total = t
        return f"{m.group(0).strip()} = {t}"
    texto = DADOS_RE.sub(uno, expr)
    if total is None:
        total = int(expr) if expr.strip().isdigit() else 0
    return total, texto


def _pg(dados: str) -> int:
    """PG tirados desde «2d8+2» o desde los DG de AD&D («3+1», «1/2», «8»): como el Mapa."""
    d = (dados or "1").replace(" ", "")
    m = re.fullmatch(r"(\d+)d(\d+)([+-]\d+)?", d)
    if m:
        return max(1, sum(random.randint(1, int(m.group(2))) for _ in range(int(m.group(1)))) + int(m.group(3) or 0))
    if d == "1/2":
        return random.randint(1, 4)
    g = re.fullmatch(r"(\d+)([+-]\d+)?", d)
    n, k = (int(g.group(1)), int(g.group(2) or 0)) if g else (1, 0)
    return max(1, sum(random.randint(1, 8) for _ in range(n)) + k)


def _tablas_encuentros() -> list[dict]:
    from modulos.hexmapa import servidor as hexmapa
    carpeta = (hexmapa.MUNDO["ruta"] / "Encuentros") if hexmapa.MUNDO else None
    if not carpeta or not carpeta.is_dir():
        return []
    salida = []
    for ruta in sorted(carpeta.glob("*.md")):
        texto = ruta.read_text(encoding="utf-8", errors="replace")
        m = re.match(r"^---\s*\n(.*?)\n---\s*\n", texto, re.S)
        cuerpo = texto[m.end():] if m else texto
        dado, filas = "", []
        for linea in cuerpo.splitlines():
            celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
            if not linea.strip().startswith("|") or len(celdas) < 2:
                continue
            if not filas and not dado and DADOS_RE.fullmatch(celdas[0].lower()):
                dado = celdas[0].lower()                                    # la cabecera: «| 2d10 | Encuentro | …»
            elif re.fullmatch(r"\d+(\s*[-–]\s*\d+)?", celdas[0]):
                a, b = (re.split(r"\s*[-–]\s*", celdas[0]) + [""])[:2]
                cien = lambda x: 100 if x == "00" else 10 if x == "0" else int(x)        # «96-00» en d100, «0» en d10
                filas.append({"de": cien(a), "a": cien(b or a), "encuentro": celdas[1], "numero": celdas[2] if len(celdas) > 2 else "",
                              "notas": celdas[3] if len(celdas) > 3 else ""})
        if filas:
            titulo = re.search(r"^# (.+)$", cuerpo, re.M)
            nombre = (titulo.group(1) if titulo else ruta.stem).replace("Encuentros:", "").replace("Encuentros -", "").strip()
            salida.append({"id": ruta.stem, "nombre": nombre, "dado": dado or f"1d{max(f['a'] for f in filas)}", "filas": filas})
    return salida


def _reglas() -> str:
    sistema = get_system(get_active_system_id())
    return "adnd2e" if sistema.get("rag_pdf_filter") == "adnd2e" else "bx"


def _reaccion(reglas: str) -> str:
    if reglas == "adnd2e":                                              # 2d10, como el Mapa (Guía del DM, 2.ª ed.)
        n = random.randint(1, 10) + random.randint(1, 10)
        r = "amistosa" if n <= 6 else "indiferente" if n <= 11 else "cautelosa" if n <= 14 else "amenazante" if n <= 16 or n == 18 else "hostil"
        return f"2d10 = {n} → {r}"
    n = random.randint(1, 6) + random.randint(1, 6)                     # B/X
    r = "hostil, ataca" if n == 2 else "desfavorable" if n <= 5 else "incierta" if n <= 8 else "favorable" if n <= 11 else "entusiasta"
    return f"2d6 = {n} → {r}"


def _sorpresa(reglas: str) -> str:
    caras, umbral = (10, 3) if reglas == "adnd2e" else (6, 2)
    g, m = random.randint(1, caras), random.randint(1, caras)
    return (f"grupo 1d{caras} = {g}{' (sorprendido)' if g <= umbral else ''} · "
            f"criaturas 1d{caras} = {m}{' (sorprendidas)' if m <= umbral else ''}  ·  sorpresa con 1-{umbral}")


def _distancia(reglas: str) -> str:
    if reglas == "adnd2e":
        t = sum(random.randint(1, 4) for _ in range(6))
        return f"6d4 × 10 = {t * 10} yardas (al aire libre)"
    t = sum(random.randint(1, 6) for _ in range(4))
    d = sum(random.randint(1, 6) for _ in range(2))
    return f"exterior 4d6 × 10 = {t * 10} yardas · mazmorra 2d6 × 10 = {d * 10} pies"


@bp.get("/encuentros")
def encuentros():
    return jsonify({"tablas": [{"id": t["id"], "nombre": t["nombre"], "dado": t["dado"], "filas": len(t["filas"])} for t in _tablas_encuentros()],
                    "reglas": _reglas()})


@bp.post("/encuentro")
def encuentro():
    pedido = str((request.get_json(silent=True) or {}).get("tabla") or "")
    tabla = next((t for t in _tablas_encuentros() if t["id"] == pedido), None)
    if not tabla:
        return jsonify({"error": "esa tabla de encuentros no existe en este mundo"}), 404
    tirada, texto = _tirar(tabla["dado"])
    fila = next((f for f in tabla["filas"] if f["de"] <= tirada <= f["a"]), None)
    if not fila:
        return jsonify({"error": f"{texto}: no hay fila para ese resultado en la tabla"}), 422
    reglas = _reglas()
    numero = fila["numero"].strip()
    cuantos, numero_texto = _tirar(numero) if numero and numero not in ("—", "-") else (0, "")
    ficha = buscar_monstruo(fila["encuentro"]) if cuantos > 0 else {"encontrado": False}
    grupo = []
    if cuantos > 0:
        base = ficha.get("nombre") or fila["encuentro"]
        grupo = [{"nombre": f"{base} {i + 1}" if cuantos > 1 else base, "pg": _pg(ficha.get("pg_dado") or ficha.get("dg"))}
                 for i in range(min(cuantos, 40))]
    return jsonify({"tabla": tabla["nombre"], "tirada": texto, "encuentro": fila["encuentro"], "numero": numero_texto or numero,
                    "cuantos": cuantos, "notas": fila["notas"], "ficha": ficha, "grupo": grupo,
                    "reaccion": _reaccion(reglas), "sorpresa": _sorpresa(reglas), "distancia": _distancia(reglas), "reglas": reglas})
