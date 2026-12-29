"""La «mesa»: tiradas de dados y chat compartidos, jugadores conectados y resumen de ficha por sistema."""
import os

from flask import Blueprint, current_app, jsonify, request

from database.services.character_service import get_character
from database.services.system_state_service import get_active_system_id
from systems.registry import get_system
from utils.dice import DiceError, parse_and_roll
from systems import fichas
from utils.sheet_summary import summarize
from database.services.mundo_actual import mundo_actual
from utils.table_state import add_roll, drop_presence, get_presence, get_rolls, touch_presence

bp = Blueprint("api_table", __name__, url_prefix="/api/table")


def _log_path():
    return os.path.join(os.path.dirname(current_app.config["SCREEN_COMMAND_FILE"]), "dice_log.jsonl")


def _apuntar(r: dict) -> dict:
    """Guarda una tirada o un mensaje en el registro de la mesa, con su mundo (cada mundo tiene su chat), y en el historial
    del propio mundo (Mesa/registro.jsonl), que viaja con él."""
    from modulos.hexmapa import servidor as hexmapa
    from utils import historial_mesa
    guardado = add_roll(_log_path(), dict(r, mundo=mundo_actual()))
    historial_mesa.apuntar(hexmapa.MUNDO, guardado)
    return guardado


def _mundo_y_reparto():
    """El mundo activo; la primera vez, reparte entre los mundos lo que había en el registro común de antes."""
    from modulos.hexmapa import mundos, servidor as hexmapa
    from pathlib import Path
    from utils import historial_mesa
    historial_mesa.repartir_registro_viejo(Path(_log_path()), hexmapa.PARTIDAS, mundos.buscar_mundo)
    return hexmapa.MUNDO


@bp.get("/historial")
def api_historial():
    """Los días con mesa del mundo activo (chat y tiradas por día). Solo para el máster: no está en el enlace público."""
    from utils import historial_mesa
    m = _mundo_y_reparto()
    if not m:
        return jsonify({"success": False, "error": "no hay ningún mundo activo"}), 409
    return jsonify({"success": True, "mundo": m["nombre"], "dias": historial_mesa.dias(m)})


@bp.get("/historial/<dia>")
def api_historial_dia(dia):
    from utils import historial_mesa
    import re as _re
    m = _mundo_y_reparto()
    if not m or not _re.fullmatch(r"\d{4}-\d{2}-\d{2}", dia):
        return jsonify({"success": False}), 404
    return jsonify({"success": True, "dia": dia, "entradas": historial_mesa.del_dia(m, dia)})


@bp.post("/historial/<dia>/nota")
def api_historial_nota(dia):
    """Guarda lo de ese día como nota Markdown del mundo (Mesa/Sesión <dia>.md) y devuelve su ruta para abrirla en Campaña."""
    from utils import historial_mesa
    import re as _re
    m = _mundo_y_reparto()
    if not m or not _re.fullmatch(r"\d{4}-\d{2}-\d{2}", dia):
        return jsonify({"success": False}), 404
    p = historial_mesa.como_nota(m, dia)
    return jsonify({"success": True, "nota": p.relative_to(m["ruta"]).as_posix()})


def _clean(text, n):
    return str(text or "").strip()[:n]


@bp.post("/roll")
def api_roll():
    data = request.get_json(silent=True) or {}
    try:
        res = parse_and_roll(data.get("expr", ""))
    except DiceError as e:
        return jsonify({"success": False, "error": str(e)}), 400

    char_id = data.get("char_id")
    who = _clean(data.get("who"), 40) or "Máster"
    if char_id is not None:
        ch = get_character(int(char_id)) if str(char_id).lstrip("-").isdigit() else None
        if ch:
            who, char_id = ch.name, ch.id
        else:
            char_id = None

    outcome, target = None, None
    t = data.get("target")
    if isinstance(t, dict) and t.get("op") in (">=", "<=") and str(t.get("value", "")).lstrip("-").isdigit():
        target = {"op": t["op"], "value": int(t["value"])}
        total = res["total"]
        outcome = "success" if (total >= target["value"] if target["op"] == ">=" else total <= target["value"]) else "failure"

    roll = {
        "kind": "roll", "who": who, "char_id": char_id, "client": _clean(data.get("client_id"), 64), "label": _clean(data.get("label"), 60), "expr": res["expr"], "text": res["text"],
        "total": res["total"], "mod": res["mod"], "terms": res["terms"], "crit": res["crit"], "outcome": outcome, "target": target,
    }
    return jsonify({"success": True, "roll": _apuntar(roll)})


@bp.post("/chat")
def api_chat():
    """Mensaje de texto del chat de la mesa. Comparte registro con las tiradas (kind = "msg")."""
    data = request.get_json(silent=True) or {}
    text = _clean(data.get("text"), 1500 if data.get("client_id") == "master" else 300)   # el máster manda también lo del d30
    if not text:
        return jsonify({"success": False, "error": "Mensaje vacío"}), 400
    char_id = data.get("char_id")
    who = _clean(data.get("who"), 40) or "Máster"
    if char_id is not None:
        ch = get_character(int(char_id)) if str(char_id).lstrip("-").isdigit() else None
        who, char_id = (ch.name, ch.id) if ch else (who, None)
    msg = {"kind": "msg", "who": who, "char_id": char_id, "client": _clean(data.get("client_id"), 64), "text": text}
    para = data.get("para")                                     # mensaje secreto: «gm» (al máster) o el id de un personaje
    if para == "gm" or (str(para).isdigit() and get_character(int(para))):
        msg["secreto"] = True
        msg["para"] = "gm" if para == "gm" else int(para)
        if msg["para"] != "gm":
            msg["para_nombre"] = get_character(int(para)).name
    return jsonify({"success": True, "roll": _apuntar(msg)})


def _lo_ve(r, gm: bool, yo):
    """Los mensajes secretos solo los ven el máster, quien lo manda y su destinatario."""
    if not r.get("secreto") or gm:
        return True
    return yo is not None and (r.get("char_id") == yo or r.get("para") == yo)


@bp.get("/rolls")
def api_rolls():
    since = request.args.get("since", type=int)
    todas = get_rolls(_log_path(), since=since, limit=request.args.get("limit", 15, type=int))
    gm, yo = request.args.get("gm") == "1", request.args.get("yo", type=int)
    mundo = mundo_actual()
    rolls = [r for r in todas if r.get("mundo") == mundo and _lo_ve(r, gm, yo)]   # cada mundo, su chat (lo de antes, sin mundo, ya no sale)
    return jsonify({"success": True, "rolls": rolls, "last_id": todas[-1]["id"] if todas else (since or 0)})


@bp.post("/presence")
def api_presence():
    data = request.get_json(silent=True) or {}
    client_id = _clean(data.get("client_id"), 64)
    if not client_id:
        return jsonify({"success": False}), 400
    role = "gm" if data.get("role") == "gm" else "player"
    char_id, name = data.get("char_id"), _clean(data.get("name"), 40)
    if char_id is not None and str(char_id).lstrip("-").isdigit():
        ch = get_character(int(char_id))
        char_id, name = (ch.id, ch.name) if ch else (None, name)
    else:
        char_id = None
    touch_presence(client_id, char_id, name or ("Máster" if role == "gm" else "Jugador"), role)
    return jsonify({"success": True})


@bp.delete("/presence/<client_id>")
def api_presence_drop(client_id):
    drop_presence(_clean(client_id, 64))
    return jsonify({"success": True})


@bp.get("/presence")
def api_presence_list():
    return jsonify({"success": True, "present": get_presence()})


def _cars(system: dict) -> dict:
    from systems.caracteristicas import para_resumen
    return para_resumen(system)


@bp.get("/sheet-pj/<slug>")
def api_sheet_pj(slug: str):
    """La ficha resumida de un PJ del mundo por su fichero, aunque no esté en la iniciativa (el móvil del jugador)."""
    system_id = get_active_system_id()
    system = get_system(system_id)
    meta = fichas.jugador(system, slug)
    if not meta:
        return jsonify({"success": True, "sheet": None, "system": system_id})
    return jsonify({"success": True, "system": system_id, "sheet": summarize(system_id, meta, False, hoja=system.get("sheets", {}).get("pj"), cars=_cars(system))})


@bp.get("/sheet/<int:char_id>")
def api_sheet(char_id: int):
    ch = get_character(char_id)
    if not ch:
        return jsonify({"success": False}), 404
    system_id = get_active_system_id()
    system = get_system(system_id)
    is_monster = ch.type_character == "monster"
    meta = None
    if ch.monster_slug:                                          # criatura: la del mundo, si no la del grimorio
        meta = fichas.criatura(system, ch.monster_slug)[0] if is_monster else fichas.jugador(system, ch.monster_slug)
    if not meta:
        return jsonify({"success": True, "sheet": None, "system": system_id})
    hoja = None if is_monster else system.get("sheets", {}).get("pj")
    return jsonify({"success": True, "system": system_id, "sheet": summarize(system_id, meta, is_monster, hoja=hoja, cars=_cars(system))})
