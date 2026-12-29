from flask import Blueprint, current_app, jsonify, request

from database.services.character_service import SPEED_SAVE_PASSED, get_active_characters, add_character, soft_delete_character, update_hp, update_stress, update_initiative, get_character
from database.services.game_state_service import get_game_state, touch as touch_state
from systems import fichas
from systems.registry import get_system
from database.services.system_state_service import get_active_system_id
from utils.state_files import save_screen_command
from utils.markdown_content import parse_px

# Flask template registration
bp = Blueprint("api_characters", __name__, url_prefix="/api/characters")


@bp.get("")
def api_get_characters():
    """
    Fetches the list of active characters and the current game state, formats the character data, and returns a JSON response containing character details, current turn, and round number.
    Returns:
        Response: A JSON response with the following structure:
            {
                "characters": [
                    {
                        "id": int,
                        "name": str,
                        "initiative": int,
                        "hp": int,
                        "max_hp": int,
                        "type": str,
                        "order": int,
                        "isCurrent": bool,
                        "portrait_path": Optional[str],
                        "ac": Optional[int]
                    },
                    ...
                ],
                "current_turn": int,
                "round_number": int
            }
    """
    system = get_system(get_active_system_id())
    speed_save = system.get("initiative_mode") == "speed_save"
    characters = get_active_characters(ascending=system.get("initiative_ascending", False))
    game_state = get_game_state()

    players_dir = system["resources"].get("players")

    characters_list = []
    for i, ch in enumerate(characters):
        portrait_path = None
        ac = None
        meta, tipo = None, None
        if ch.type_character == "monster" and ch.monster_slug:
            meta, tipo = fichas.criatura(system, ch.monster_slug)[0], "criatura"
        elif ch.type_character == "player" and ch.monster_slug and players_dir:
            meta, tipo = fichas.jugador(system, ch.monster_slug), "pj"
        if meta:
            portrait_path = meta.get("portrait_path")
            defensa = fichas.papel(system, tipo, "defensa", "ca")
            ac = meta.get("ac") if meta.get("ac") is not None else meta.get(defensa)

        characters_list.append({
            "id": ch.id,
            "name": ch.name,
            "initiative": ch.initiative,
            "hp": ch.health_points,
            "max_hp": ch.max_health_points,
            "stress": ch.stress,
            "max_stress": ch.max_stress,
            "type": ch.type_character,
            "order": i + 1,
            "isCurrent": (i == game_state.current_turn),
            "portrait_path": portrait_path,
            "ac": ac,
            "slug": ch.monster_slug,
            # Mothership: sin valor numérico, solo «pasa/falla la tirada de Velocidad»
            "ini_label": (None if not speed_save else ("👾" if ch.type_character == "monster" else ("⚡" if ch.initiative >= SPEED_SAVE_PASSED else "🐢"))),
            "passed": (ch.initiative >= SPEED_SAVE_PASSED) if speed_save else None,
        })

    return jsonify({
        "success": True,
        "characters": characters_list,
        "current_turn": game_state.current_turn,
        "round_number": game_state.round_number,
        "initiative_mode": system.get("initiative_mode"),
    })


@bp.post("")
def api_add_character():
    """
    Handles the API request to add a new character.
    Parses JSON data from the request body, validates the presence of the "name" field, and adds the character using the provided data. If the "name" field is missing,
    returns a 400 Bad Request response. Upon successful addition, saves the screen command and returns a success response.
    
    Returns:
        Response: A JSON response indicating success or failure, with appropriate HTTP status code.
    """
    data = request.get_json(silent=True) or {}
    if data.get("name"):
        ch = add_character(data)
        touch_state()
        save_screen_command(current_app.config["SCREEN_COMMAND_FILE"], "initiative")
        return jsonify({"success": True, "id": getattr(ch, "id", None)})
    else:
        return jsonify({"success": False}), 400


@bp.delete("/<int:char_id>")
def api_delete_character(char_id: int):
    """
    Deletes a character by performing a soft delete operation.
    Args:
        char_id (int): The unique identifier of the character to delete.
    Returns:
        Response: A Flask JSON response indicating success or failure.
            - If the character is not found or cannot be deleted, returns a 404 response with {"success": False}.
            - If the deletion is successful, saves the screen command and returns {"success": True}.
    """
    if soft_delete_character(char_id):
        touch_state()
        save_screen_command(current_app.config["SCREEN_COMMAND_FILE"], "initiative")
        return jsonify({"success": True})
    else:
        return jsonify({"success": False}), 404


@bp.put("/<int:char_id>/stress")
def api_update_stress(char_id: int):
    data = request.get_json(silent=True) or {}
    if "stress" in data:
        if update_stress(char_id, data["stress"]):
            touch_state()
            save_screen_command(current_app.config["SCREEN_COMMAND_FILE"], "initiative")
            return jsonify({"success": True})
        else:
            return jsonify({"success": False}), 404
    else:
        return jsonify({"success": False}), 400


@bp.put("/<int:char_id>/hp")
def api_update_hp(char_id: int):
    """
    Update the HP (health points) of a character via API.
    Args:
        char_id (int): The unique identifier of the character to update.
    Returns:
        tuple: A tuple containing:
            - dict: A JSON response with a "success" key indicating operation status.
            - int: HTTP status code (200 on success, 400 if "hp" is missing, 404 if character not found).
    Request Body:
        - hp (required): The new HP value for the character.
         - Saves a screen command with type "initiative" to the screen command file.
    """
    data = request.get_json(silent=True) or {}
    if "hp" in data:
        if update_hp(char_id, data["hp"]):
            touch_state()
            save_screen_command(current_app.config["SCREEN_COMMAND_FILE"], "initiative")
            return jsonify({"success": True})
        else:
            return jsonify({"success": False}), 404
    else:
        return jsonify({"success": False}), 400


@bp.put("/<int:char_id>/initiative")
def api_update_initiative(char_id: int):
    data = request.get_json(silent=True) or {}
    if "passed" in data and "initiative" not in data:
        data["initiative"] = 1 if data["passed"] else 0
    if "initiative" in data:
        if update_initiative(char_id, data["initiative"]):
            touch_state()
            save_screen_command(current_app.config["SCREEN_COMMAND_FILE"], "initiative")
            return jsonify({"success": True})
        else:
            return jsonify({"success": False}), 404
    else:
        return jsonify({"success": False}), 400


@bp.get("/<int:char_id>/sheet")
def api_get_character_sheet(char_id: int):
    """
    Devuelve la ficha (metadata + html) del monstruo o jugador vinculado a
    este combatiente, para mostrar un resumen de stats/ataques cuando tiene
    el turno activo.
    """
    ch = get_character(char_id)
    if not ch:
        return jsonify({"success": False}), 404
    if not ch.monster_slug:
        return jsonify({"success": True, "sheet": None})

    system = get_system(get_active_system_id())
    if ch.type_character == "monster":
        metadata, html = fichas.criatura(system, ch.monster_slug)
    elif system["resources"].get("players"):
        metadata, html = fichas.detalle(system["resources"]["players"], ch.monster_slug, system["sheets"]["pj"])
    else:
        return jsonify({"success": True, "sheet": None})
    if not metadata:
        return jsonify({"success": True, "sheet": None})

    # Los datos de combate por papeles del sistema (se llamen como se llamen los campos); las criaturas del grimorio
    # sin esquema se quedan sin ellos y la Mesa usa los nombres de siempre (hp, ca, thac0…).
    tipos = ["pj"] if ch.type_character != "monster" else ["criatura", "pnj"]
    papeles = []
    for papel, defecto in (("vida_max", "PG"), ("defensa", "CA"), ("ataque", "Ataque"), ("nivel", "Nivel"), ("px", "PX")):
        for tipo in tipos:
            hoja = system["sheets"].get(tipo) or {}
            clave = hoja.get("roles", {}).get(papel)
            if clave and metadata.get(clave) not in (None, ""):
                campo = next((f for f in hoja.get("fields", []) if f["key"] == clave), {})
                papeles.append({"papel": papel, "etiqueta": campo.get("label") or defecto, "valor": metadata[clave]})
                break
    # Y las características del sistema que tenga la ficha, con su modificador (FUE 16 +2)
    from systems.caracteristicas import modificador, para_resumen
    cars = para_resumen(system)
    caracteristicas = []
    for k, c in cars.items():
        if k == "_tablas" or metadata.get(k) in (None, ""):
            continue
        m = modificador(c, metadata.get(k), cars.get("_tablas"))
        caracteristicas.append({"etiqueta": c.get("short") or c.get("label") or k, "valor": metadata[k],
                                "mod": None if m is None else ("+" if m > 0 else "−" if m < 0 else "±") + str(abs(m))})
    return jsonify({"success": True, "sheet": {"metadata": metadata, "html": html, "papeles": papeles,
                                               "caracteristicas": caracteristicas}})


@bp.get("/xp-summary")
def api_xp_summary():
    """
    Catálogo para la calculadora de PX (reglas AD&D2e): todos los monstruos
    (con su PX de ficha) y todos los jugadores (con clase y elegibilidad de
    bono) del sistema activo. El DM construye el encuentro a mano en el
    modal añadiendo de aquí — independiente de quién esté en la iniciativa.
    """
    system = get_system(get_active_system_id())
    players_dir = system["resources"].get("players")
    px_criatura = fichas.papel(system, "criatura", "px", "px")
    from systems import reglas_adnd2e                          # el bono de +10 % PX, de la tabla «Clases» del sistema
    es_elegible_bono_px = reglas_adnd2e.datos(system).es_elegible_bono_px

    monsters = []
    for meta in fichas.criaturas(system):
        px = parse_px(meta.get(px_criatura, meta.get("px")))
        monsters.append({
            "slug": meta.get("slug"), "name": meta.get("nombre"),
            "px": px, "px_raw": meta.get(px_criatura, meta.get("px")),
        })

    players = []
    if players_dir:
        for meta in fichas.jugadores(system):
            clase = meta.get("clase")
            players.append({
                "slug": meta.get("slug"), "name": meta.get("nombre"),
                "clase": clase, "bono_elegible": es_elegible_bono_px(clase, meta),
            })

    return jsonify({"monsters": monsters, "players": players})


@bp.post("/xp-award")
def api_xp_award():
    """Aplica una cantidad de PX individualizada a la ficha de cada jugador
    indicado (se suma a su `experiencia` actual). El importe por jugador ya
    viene calculado del frontend (incluye el bono de +10% si aplica)."""
    data = request.get_json(silent=True) or {}
    awards_raw = data.get("awards") or []

    awards = []
    for item in awards_raw:
        slug = (item or {}).get("slug")
        try:
            amount = int((item or {}).get("amount") or 0)
        except (TypeError, ValueError):
            amount = 0
        if slug and amount > 0:
            awards.append((slug, amount))

    if not awards:
        return jsonify({"success": False, "error": "Faltan jugadores o la cantidad de PX"}), 400

    system = get_system(get_active_system_id())
    players_dir = system["resources"].get("players")
    if not players_dir:
        return jsonify({"success": False, "error": "Este sistema no tiene jugadores"}), 400

    clave_px = fichas.papel(system, "pj", "px", "experiencia")
    resultados = []
    for slug, amount in awards:
        filepath = fichas.ruta_de(players_dir, slug)
        if filepath is None or not filepath.exists():
            continue
        meta = fichas.jugador(system, slug) or {}
        try:
            actual = int(meta.get(clave_px) or 0)
        except (TypeError, ValueError):
            actual = 0
        nuevo = actual + amount
        fichas.escribir(filepath, system["sheets"]["pj"], {clave_px: nuevo})
        resultados.append({"slug": slug, "experiencia_anterior": actual, "experiencia": nuevo})

    return jsonify({"success": True, "resultados": resultados})