"""Mundos de O.R.C.O.: listar los de la carpeta madre, cambiar de mundo y crear uno nuevo con su primer mapa en blanco.

  GET  /api/mundos           {activo, raiz, sistemas, mundos: [{id, nombre, sistema, descripcion}]}
  POST /api/mundos/activar   {id}: el Mapa, el bestiario y el sistema de juego pasan a ser los de ese mundo
  POST /api/mundos/nuevo     {nombre, sistema, descripcion, ancho, alto, millas, terreno, titulo?}: crea carpeta + mapa y lo activa
  GET  /api/mundos/campanas  las campañas del mundo activo (con sus grupos, fecha y la nota para abrirla en Campaña)
  POST /api/mundos/campanas/nueva  {nombre, grupo?, descripcion?}: campaña nueva en el mundo, con un grupo propio en su mapa
  GET  /api/mundos/bestiario-foundry.json  el bestiario del mundo activo (sus .md) en el JSON que importa la macro de Foundry
  GET  /mundos               la pantalla de inicio (elegir o crear un mundo)
El mundo activo es uno solo para todos los dispositivos conectados (Mesa, Mapa, pantalla de jugadores).
"""
import json

from flask import Blueprint, Response, jsonify, render_template, request

from database.services.system_state_service import get_active_system_id, set_active_system_id
from systems import bestiario, cargador
from systems.registry import get_system
from modulos.hexmapa import mundos, servidor as hexmapa

bp = Blueprint("mundos", __name__, url_prefix="/api/mundos")
pagina = Blueprint("mundos_pagina", __name__)
_mapas_cache: dict = {}                              # fichero → (mtime, nº de mapas raíz)


def _n_mapas(datos) -> int:
    try:
        mtime = datos.stat().st_mtime
        if _mapas_cache.get(datos, (None,))[0] != mtime:
            raiz = [m for m in json.loads(datos.read_text(encoding="utf-8")).get("mapas", []) if not m.get("padre")]
            _mapas_cache[datos] = (mtime, len(raiz))
        return _mapas_cache[datos][1]
    except (OSError, ValueError):
        return 0


def _vista(m: dict) -> dict:
    return {"id": m["id"], "nombre": m["nombre"], "sistema": m["sistema"], "sistema_nombre": mundos.nombre_sistema(m, hexmapa.PARTIDAS),
            "descripcion": m["descripcion"], "mapas": _n_mapas(m["datos"]), "campanas": len(mundos.campanas_de(hexmapa.PARTIDAS, m)),
            "modificado": m["datos"].stat().st_mtime if m["datos"].exists() else None}


def _activar(m: dict) -> None:
    hexmapa.usar_mundo(m)
    mundos.fijar_activo(m["id"])
    set_active_system_id(m["sistema"])               # la Mesa pasa al sistema del mundo


@bp.get("")
def listar():
    return jsonify({"activo": hexmapa.MUNDO["id"] if hexmapa.MUNDO else None, "raiz": str(hexmapa.PARTIDAS),
                    "sistemas": mundos.sistemas(hexmapa.PARTIDAS), "biblioteca": cargador.entradas_biblioteca(hexmapa.PARTIDAS), "terrenos": hexmapa.TERRENOS, "mundos": [_vista(m) for m in mundos.listar(hexmapa.PARTIDAS)]})


@bp.get("/bestiario-foundry.json")
def bestiario_foundry():
    m = hexmapa.MUNDO
    sistema = get_system(get_active_system_id())
    carpeta = sistema.get("world_dirs", {}).get("criatura")
    if not m or not carpeta:
        return jsonify({"error": "no hay ningún mundo activo"}), 404
    datos = json.dumps(bestiario.exportar(carpeta, sistema["sheets"]["criatura"]), ensure_ascii=False, indent=2)
    return Response(datos, mimetype="application/json",
                    headers={"Content-Disposition": "attachment; filename=bestiario_es.json"})


@bp.post("/activar")
def activar():
    m = mundos.buscar_mundo(hexmapa.PARTIDAS, str((request.get_json(silent=True) or {}).get("id", "")))
    if not m:
        return jsonify({"error": "ese mundo no existe"}), 404
    _activar(m)
    return jsonify({"ok": True, "activo": m["id"]})


@bp.post("/nuevo")
def nuevo():
    d = request.get_json(silent=True) or {}
    sistema, origen = str(d.get("sistema") or mundos.SISTEMA_DEFECTO), None
    disenar = sistema.startswith("nuevo:")             # «Diseñar uno nuevo» a partir de esa base: copia con su nombre y al editor
    if disenar:
        sistema = sistema[len("nuevo:"):]
    if ":" in sistema:                                  # un sistema concreto de la biblioteca («serie:AD&D 2e», «tuya:Mi sistema»)
        origen = cargador.carpeta_de(sistema, hexmapa.PARTIDAS)
        if origen is None:
            return jsonify({"error": "ese sistema no está en la biblioteca"}), 400
        sistema = cargador.leer(origen)["id"]
    try:
        m = hexmapa.crear_mundo(str(d.get("nombre", "")), sistema, str(d.get("descripcion", "")),
                                {"ancho": d.get("ancho", 60), "alto": d.get("alto", 40), "millas": d.get("millas", 12),
                                 "terreno": d.get("terreno", "grassland"), "titulo": str(d.get("titulo", "")), "borde": bool(d.get("borde")),
                                 "niebla": bool(d.get("niebla"))}, origen)
    except (ValueError, KeyError, TypeError) as e:
        return jsonify({"error": str(e)}), 400
    if disenar:
        cargador.poner_nombre(m["ruta"] / cargador.CARPETA_MUNDO, f"Sistema de {m['nombre']}")
    _activar(m)
    return jsonify({"ok": True, "activo": m["id"], "mundo": _vista(m), "abrir": "/sistema" if disenar else "/mapa/"}), 201


def _campanas() -> list[dict]:
    """Las campañas del mundo activo, con los grupos que juegan en cada una (nombre y color) y la nota para abrirla en Campaña."""
    base = hexmapa.MUNDO["ruta"]
    grupos = {g["id"]: g for g in ((hexmapa.estado["datos"] or {}).get("grupos") or [])}
    salida = []
    for c in hexmapa.campanas():
        absoluta = hexmapa.PARTIDAS / c["ruta"]
        salida.append({"ruta": c["ruta"], "nombre": c["nombre"], "dia": c["dia"], "mes": c["mes"], "clima": c["clima"],
                       "nota": absoluta.relative_to(base).as_posix() if base in absoluta.parents else None,
                       "grupos": [{"id": g, "nombre": grupos.get(g, {}).get("nombre", g), "color": grupos.get(g, {}).get("color", "#888")}
                                  for g in c["grupos"]]})
    return salida


@bp.get("/campanas")
def campanas():
    if not hexmapa.MUNDO:
        return jsonify({"error": "no hay ningún mundo activo"}), 409
    return jsonify({"mundo": hexmapa.MUNDO["nombre"], "campanas": _campanas()})


@bp.post("/campanas/nueva")
def campana_nueva():
    d = request.get_json(silent=True) or {}
    try:
        hexmapa.crear_campana(str(d.get("nombre", "")), str(d.get("grupo", "")), str(d.get("descripcion", "")))
    except (ValueError, KeyError, TypeError) as e:
        return jsonify({"error": str(e)}), 400
    return jsonify({"ok": True, "campanas": _campanas()}), 201


@pagina.get("/mundos")
def pantalla():
    """La pantalla de inicio: elegir un mundo o crear uno. Es lo que sale después de la intro."""
    return render_template("mundos.html")
