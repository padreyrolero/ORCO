import os

from flask import Blueprint, current_app, jsonify, request

from systems import fichas
from systems.registry import get_system
from database.services.system_state_service import get_active_system_id

bp = Blueprint("api_players", __name__, url_prefix="/api/players")


@bp.get("/character-data/<system_id>")
def api_character_data(system_id: str):
    """Datos estructurados (razas/clases/pericias) para asistir la creación de
    personajes. De momento solo existe el dataset de AD&D2e."""
    ADND2E_FAMILY = {"adnd2e"}
    if system_id not in ADND2E_FAMILY:
        return jsonify({"available": False})

    from systems import reglas_adnd2e                          # de las tablas de referencia del sistema
    r = reglas_adnd2e.datos(get_system(system_id))
    RAZAS_ADND2E, CLASES_ADND2E, PERICIAS_NO_ARMA, GRUPOS_PERICIA_POR_CLASE = r.RAZAS_ADND2E, r.CLASES_ADND2E, r.PERICIAS_NO_ARMA, r.GRUPOS_PERICIA_POR_CLASE
    GAC0_POR_NIVEL, PG_INFO_POR_GRUPO, CON_MOD_PG, SLOTS_ARMA_POR_GRUPO = r.GAC0_POR_NIVEL, r.PG_INFO_POR_GRUPO, r.CON_MOD_PG, r.SLOTS_ARMA_POR_GRUPO
    ARMAS_ADND2E, IDIOMAS_POR_INT, HABILIDADES_CLASE, CONJUROS_ADND2E = r.ARMAS_ADND2E, r.IDIOMAS_POR_INT, r.HABILIDADES_CLASE, r.CONJUROS_ADND2E
    CLASES_CONJURADORAS, CONJUROS_SLOTS_MAGO, CONJUROS_SLOTS_CLERIGO = r.CLASES_CONJURADORAS, r.CONJUROS_SLOTS_MAGO, r.CONJUROS_SLOTS_CLERIGO

    return jsonify({
        "available": True,
        "razas": RAZAS_ADND2E,
        "clases": CLASES_ADND2E,
        "pericias": PERICIAS_NO_ARMA,
        "grupos_por_clase": GRUPOS_PERICIA_POR_CLASE,
        "gac0_por_nivel": GAC0_POR_NIVEL,
        "pg_info_por_grupo": PG_INFO_POR_GRUPO,
        "con_mod_pg": CON_MOD_PG,
        "slots_arma_por_grupo": SLOTS_ARMA_POR_GRUPO,
        "armas": ARMAS_ADND2E,
        "idiomas_por_int": IDIOMAS_POR_INT,
        "habilidades_clase": HABILIDADES_CLASE,
        "conjuros": CONJUROS_ADND2E,
        "clases_conjuradoras": CLASES_CONJURADORAS,
        "conjuros_slots_mago": CONJUROS_SLOTS_MAGO,
        "conjuros_slots_clerigo": CONJUROS_SLOTS_CLERIGO,
    })


@bp.get("/catalogo-armas")
def api_catalogo_armas():
    """Catálogo de armas del Manual de Jugador AD&D2e (Tabla de Armas), para
    autorrellenar filas de la tabla 'Armas de combate' de la ficha. Solo trae
    los datos propios del arma (no #AT/Aj.daño/GACO, que dependen del
    personaje, no del arma)."""
    import json
    path = os.path.join(current_app.root_path, "resources", "adnd2e", "reference",
                         "armas_armaduras_manual.json")
    if not os.path.exists(path):
        return jsonify({"armas": []})

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    alcances = {a["nombre"]: a for a in data.get("alcance_armas_proyectil_metros", {}).get("items", [])}

    armas = []
    for a in data.get("armas", []):
        alcance = alcances.get(a["nombre"])
        alcance_txt = ""
        if alcance:
            alcance_txt = f"{alcance.get('corto') or ''}/{alcance.get('medio') or ''}/{alcance.get('largo') or ''}"
        armas.append({
            "arma": a["nombre"],
            "peso": a.get("peso_kg"),
            "talla": a.get("tamaño"),
            "tipo": a.get("tipo"),
            "velocidad": a.get("velocidad"),
            "dano_pm_g": f"{a.get('dano_pm', '')}/{a.get('dano_g', '')}",
            "alcance": alcance_txt,
        })

    return jsonify({"armas": armas})


def _players_dir() -> str:
    system = get_system(get_active_system_id())
    return system["resources"].get("players", "")


def _hoja() -> dict:
    return get_system(get_active_system_id())["sheets"]["pj"]


def _slug(nombre: str) -> str:
    """El nombre del fichero de la ficha: el del personaje, legible (Thorin Escudo de Roble.md)."""
    return fichas.nombre_fichero(nombre)


def _save_player(players_dir: str, slug: str, data: dict) -> None:
    # Mezcla con lo que hubiera: solo cambian los campos que llegan; el texto libre de la ficha y las claves que este
    # formulario no conoce (p. ej. portrait_path, que escribe la subida de imagen) se conservan.
    fichas.escribir(fichas.ruta_de(players_dir, slug), _hoja(), data)


@bp.get("")
def api_get_players():
    system = get_system(get_active_system_id())
    players = fichas.listar(_players_dir(), _hoja())
    vida = fichas.papel(system, "pj", "vida_max", "hp_max")       # los PG máximos, se llame como se llame el campo
    for p in players:
        p["_vida_max"] = p.get(vida)
    return jsonify({"success": True, "players": players})


@bp.post("")
def api_create_player():
    data = request.get_json(silent=True) or {}
    nombre = (data.get("nombre") or "").strip()
    if not nombre:
        return jsonify({"success": False, "error": "nombre requerido"}), 400

    players_dir = _players_dir()
    try:
        slug = _slug(nombre)
    except fichas.FichaInvalida as e:
        return jsonify({"success": False, "error": str(e)}), 400

    filepath = os.path.join(players_dir, f"{slug}.md")
    if os.path.exists(filepath):
        return jsonify({"success": False, "error": "Ya existe un jugador con ese nombre"}), 409

    _save_player(players_dir, slug, data)
    return jsonify({"success": True, "slug": slug})


@bp.put("/<slug>")
def api_update_player(slug: str):
    data = request.get_json(silent=True) or {}
    players_dir = _players_dir()
    filepath = fichas.ruta_de(players_dir, slug)

    if filepath is None or not filepath.exists():
        return jsonify({"success": False, "error": "Jugador no encontrado"}), 404

    _save_player(players_dir, slug, data)
    return jsonify({"success": True})


@bp.delete("/<slug>")
def api_delete_player(slug: str):
    players_dir = _players_dir()
    filepath = fichas.ruta_de(players_dir, slug)

    if filepath is None or not filepath.exists():
        return jsonify({"success": False, "error": "Jugador no encontrado"}), 404

    os.remove(filepath)
    return jsonify({"success": True})
