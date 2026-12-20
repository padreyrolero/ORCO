"""Peticiones del jugador que acepta o rechaza el máster: curarse y cambiar campos de su ficha.

  POST /api/peticiones                    {char_id, tipo: "cura", cantidad} | {char_id, tipo: "campo", clave, valor}
  GET  /api/peticiones?estado=pendiente   las del mundo activo (el máster); ?char_id=N las de un personaje (su móvil)
  POST /api/peticiones/<id>/aceptar       se aplica (PG en la iniciativa, o el campo en el .md del PJ)
  POST /api/peticiones/<id>/rechazar
El daño no pasa por aquí: el jugador se lo apunta al momento.
"""
from flask import Blueprint, current_app, jsonify, request

from database.models.peticion import Peticion
from database.services.character_service import get_character, update_hp
from database.services.mundo_actual import mundo_actual
from database.services.system_state_service import get_active_system_id
from extensions import db
from database.services.game_state_service import touch as touch_state
from utils.state_files import save_screen_command
from systems import fichas
from systems.registry import get_system

bp = Blueprint("api_peticiones", __name__, url_prefix="/api/peticiones")


def _hoja_pj():
    system = get_system(get_active_system_id())
    return system, system["sheets"]["pj"]


def _campo(hoja, clave):
    """El campo editable de la ficha (no las tablas ni el nombre, que es el nombre del fichero)."""
    f = next((f for f in hoja.get("fields", []) if f.get("key") == clave), None)
    return f if f and f.get("type") != "table" and clave != "nombre" else None


@bp.post("")
def crear():
    data = request.get_json(silent=True) or {}
    try:
        ch = get_character(int(data.get("char_id")))
    except (TypeError, ValueError):
        ch = None
    if not ch or ch.mundo != mundo_actual() or ch.type_character != "player":
        return jsonify({"success": False, "error": "Ese personaje no está en la partida"}), 404
    tipo = data.get("tipo")
    p = Peticion(mundo=ch.mundo, char_id=ch.id, quien=ch.name, tipo=tipo)
    if tipo == "cura":
        try:
            cantidad = int(data.get("cantidad"))
        except (TypeError, ValueError):
            cantidad = 0
        if cantidad <= 0:
            return jsonify({"success": False, "error": "¿Cuántos PG?"}), 400
        p.etiqueta, p.antes, p.nuevo = "PG", str(ch.health_points), str(cantidad)
    elif tipo == "campo":
        system, hoja = _hoja_pj()
        f = _campo(hoja, data.get("clave"))
        if not f or not ch.monster_slug:
            return jsonify({"success": False, "error": "Ese campo no se puede cambiar"}), 400
        valor = str(data.get("valor") if data.get("valor") is not None else "").strip()[:4000]
        if f.get("type") == "number" and valor and not valor.lstrip("-").isdigit():
            return jsonify({"success": False, "error": f"«{f.get('label')}» tiene que ser un número"}), 400
        actual = (fichas.jugador(system, ch.monster_slug) or {}).get(f["key"])
        p.clave, p.etiqueta, p.antes, p.nuevo = f["key"], f.get("label") or f["key"], "" if actual is None else str(actual), valor
    else:
        return jsonify({"success": False, "error": "Petición no válida"}), 400
    db.session.add(p)
    db.session.commit()
    return jsonify({"success": True, "peticion": p.to_dict()})


@bp.get("")
def listar():
    q = Peticion.query.filter_by(mundo=mundo_actual())
    if request.args.get("char_id", type=int) is not None:
        q = q.filter_by(char_id=request.args.get("char_id", type=int))
    if request.args.get("estado"):
        q = q.filter_by(estado=request.args["estado"])
    return jsonify({"success": True, "peticiones": [p.to_dict() for p in q.order_by(Peticion.id.desc()).limit(30)]})


def _pendiente(pid):
    p = Peticion.query.get(pid)
    return p if p and p.estado == "pendiente" and p.mundo == mundo_actual() else None


@bp.post("/<int:pid>/aceptar")
def aceptar(pid):
    p = _pendiente(pid)
    if not p:
        return jsonify({"success": False, "error": "Ya no está pendiente"}), 404
    ch = get_character(p.char_id)
    if not ch:
        p.estado = "rechazada"
        db.session.commit()
        return jsonify({"success": False, "error": "Ese personaje ya no está en la partida"}), 404
    if p.tipo == "cura":
        maximo = ch.max_health_points or 0
        nuevo = ch.health_points + int(p.nuevo)
        update_hp(ch.id, min(nuevo, maximo) if maximo > 0 else nuevo)
    else:
        system, hoja = _hoja_pj()
        ruta = fichas.ruta_de(system["resources"].get("players", ""), ch.monster_slug or "")
        if ruta is None or not ruta.is_file() or not _campo(hoja, p.clave):
            return jsonify({"success": False, "error": "No encuentro la ficha de ese personaje"}), 404
        fichas.escribir(ruta, hoja, {p.clave: p.nuevo})
        if p.clave == fichas.papel(system, "pj", "vida_max", "hp_max") and str(p.nuevo).isdigit():
            ch.max_health_points = int(p.nuevo)             # los PG máximos de la iniciativa siguen a la ficha
    p.estado = "aceptada"
    db.session.commit()
    touch_state()
    save_screen_command(current_app.config["SCREEN_COMMAND_FILE"], "initiative")
    return jsonify({"success": True, "peticion": p.to_dict()})


@bp.post("/<int:pid>/rechazar")
def rechazar(pid):
    p = _pendiente(pid)
    if not p:
        return jsonify({"success": False, "error": "Ya no está pendiente"}), 404
    p.estado = "rechazada"
    db.session.commit()
    return jsonify({"success": True, "peticion": p.to_dict()})
