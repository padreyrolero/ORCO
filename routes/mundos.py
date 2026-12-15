"""Mundos de O.R.C.O.: listar los de la carpeta madre, cambiar de mundo y crear uno nuevo con su primer mapa en blanco.

  GET  /api/mundos           {activo, raiz, sistemas, mundos: [{id, nombre, sistema, descripcion}]}
  POST /api/mundos/activar   {id}: el Mapa, el bestiario y el sistema de juego pasan a ser los de ese mundo
  POST /api/mundos/nuevo     {nombre, sistema, descripcion, ancho, alto, millas, terreno, titulo?}: crea carpeta + mapa y lo activa
El mundo activo es uno solo para todos los dispositivos conectados (Mesa, Mapa, pantalla de jugadores).
"""
from flask import Blueprint, jsonify, request

from database.services.system_state_service import set_active_system_id
from modulos.hexmapa import mundos, servidor as hexmapa

bp = Blueprint("mundos", __name__, url_prefix="/api/mundos")


def _vista(m: dict) -> dict:
    return {"id": m["id"], "nombre": m["nombre"], "sistema": m["sistema"], "sistema_nombre": mundos.SISTEMAS.get(m["sistema"], m["sistema"]),
            "descripcion": m["descripcion"]}


def _activar(m: dict) -> None:
    hexmapa.usar_mundo(m)
    mundos.fijar_activo(m["id"])
    set_active_system_id(m["sistema"])               # la Mesa pasa al sistema del mundo


@bp.get("")
def listar():
    return jsonify({"activo": hexmapa.MUNDO["id"] if hexmapa.MUNDO else None, "raiz": str(hexmapa.PARTIDAS),
                    "sistemas": mundos.SISTEMAS, "mundos": [_vista(m) for m in mundos.listar(hexmapa.PARTIDAS)]})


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
    try:
        m = hexmapa.crear_mundo(str(d.get("nombre", "")), str(d.get("sistema") or mundos.SISTEMA_DEFECTO), str(d.get("descripcion", "")),
                                {"ancho": d.get("ancho", 60), "alto": d.get("alto", 40), "millas": d.get("millas", 12),
                                 "terreno": d.get("terreno", "grassland"), "titulo": str(d.get("titulo", "")), "borde": bool(d.get("borde"))})
    except (ValueError, KeyError, TypeError) as e:
        return jsonify({"error": str(e)}), 400
    _activar(m)
    return jsonify({"ok": True, "activo": m["id"], "mundo": _vista(m)}), 201
