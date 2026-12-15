import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
# Ruta "por defecto" de campañas (opcional). Si no está configurada, cada
# sistema queda sin campaña por defecto — el usuario puede registrar sus
# propias carpetas desde el botón "+ Añadir campaña" de la pestaña Campañas.
VAULT_PARTIDAS = os.environ.get("VAULT_PARTIDAS", "")


def _vault_partidas_sub(*parts: str) -> str:
    """os.path.join que no degenera en ruta relativa cuando VAULT_PARTIDAS
    está vacío — en ese caso, sin campaña por defecto para ese sistema."""
    return os.path.join(VAULT_PARTIDAS, *parts) if VAULT_PARTIDAS else ""

_FIELDS_ADND2E = [
    {"key": "nombre",  "label": "Nombre", "type": "text", "required": True},
    {"key": "campaña", "label": "Campaña", "type": "text"},
    {"key": "jugador", "label": "Jugador", "type": "text"},
    {"key": "raza",    "label": "Raza",   "type": "text"},
    {"key": "clase",   "label": "Clase",  "type": "text"},
    {"key": "nivel",   "label": "Nivel",  "type": "number"},
    {"key": "alineamiento", "label": "Alineamiento", "type": "select", "options": [
        "Legal Bueno", "Neutral Bueno", "Caótico Bueno",
        "Legal Neutral", "Neutral Puro", "Caótico Neutral",
        "Legal Malvado", "Neutral Malvado", "Caótico Malvado"]},
    {"key": "hp_max",  "label": "PG Máx", "type": "number"},
    {"key": "ca",      "label": "CA",     "type": "number"},
    {"key": "armadura_ladron", "label": "Armadura (solo afecta a habilidades de ladrón)", "type": "select",
     "options": ["Sin armadura", "Cuero acolchado o tachonado", "Cota de mallas élfica"]},
    {"key": "thac0",   "label": "GAC0",  "type": "number"},
    {"key": "experiencia", "label": "Experiencia (PX)", "type": "number"},
    {"key": "deidad", "label": "Deidad", "type": "text"},
    {"key": "altura", "label": "Altura", "type": "text"},
    {"key": "peso", "label": "Peso", "type": "text"},
    {"key": "edad", "label": "Edad", "type": "text"},
    {"key": "pais_origen", "label": "País origen", "type": "text", "group": "Identidad"},
    {"key": "sexo", "label": "Sexo", "type": "select", "group": "Identidad",
     "options": ["Masculino", "Femenino", "Otro"]},
    {"key": "categoria_social", "label": "Cat. Social", "type": "text", "group": "Identidad"},
    {"key": "rango_nacimiento", "label": "Rango nacim.", "type": "text", "group": "Identidad"},
    {"key": "pelo", "label": "Pelo", "type": "text", "group": "Identidad"},
    {"key": "ojos", "label": "Ojos", "type": "text", "group": "Identidad"},
    {"key": "aspecto", "label": "Aspecto", "type": "text", "group": "Identidad"},
    {"key": "honor", "label": "Honor", "type": "number", "group": "Identidad"},
    {"key": "honor_base", "label": "Honor base", "type": "number", "group": "Identidad"},
    {"key": "ajuste_reaccion", "label": "Ajuste reacción", "type": "number", "group": "Identidad"},
    {"key": "familia", "label": "Familia", "type": "text", "group": "Identidad"},
    {"key": "feudo_patron", "label": "Feudo/Patrón", "type": "text", "group": "Identidad"},
    {"key": "raza_clan", "label": "Raza/Clan", "type": "text", "group": "Identidad"},
    {"key": "status", "label": "Status", "type": "text", "group": "Identidad"},
    {"key": "num_hermanos", "label": "Núm. hermanos", "type": "number", "group": "Identidad"},
    {"key": "mov_indice_base", "label": "Índice base", "type": "number", "group": "Movimiento"},
    {"key": "mov_ligero", "label": "Ligero", "type": "number", "group": "Movimiento"},
    {"key": "mov_moderado", "label": "Moderado", "type": "number", "group": "Movimiento"},
    {"key": "mov_fuerte", "label": "Fuerte", "type": "number", "group": "Movimiento"},
    {"key": "mov_severo", "label": "Severo", "type": "number", "group": "Movimiento"},
    {"key": "prov_agua_vino", "label": "Agua/vino", "type": "number", "group": "Provisiones"},
    {"key": "prov_raciones", "label": "Raciones", "type": "number", "group": "Provisiones"},
    {"key": "prov_comida", "label": "Comida", "type": "number", "group": "Provisiones"},
    {"key": "fue", "label": "FUE", "type": "number", "group": "Atributos"},
    {"key": "des", "label": "DES", "type": "number", "group": "Atributos"},
    {"key": "con", "label": "CON", "type": "number", "group": "Atributos"},
    {"key": "int", "label": "INT", "type": "number", "group": "Atributos"},
    {"key": "sab", "label": "SAB", "type": "number", "group": "Atributos"},
    {"key": "car", "label": "CAR", "type": "number", "group": "Atributos"},
    {"key": "st_muerte", "label": "Muerte/Veneno", "type": "number", "group": "Salvaciones"},
    {"key": "st_varita", "label": "Varita", "type": "number", "group": "Salvaciones"},
    {"key": "st_petrificacion", "label": "Petri./Polimorfia", "type": "number", "group": "Salvaciones"},
    {"key": "st_aliento", "label": "Aliento", "type": "number", "group": "Salvaciones"},
    {"key": "st_conjuros", "label": "Conjuros", "type": "number", "group": "Salvaciones"},
    {"key": "ataques", "label": "Ataques", "type": "textarea"},
    {"key": "pericias", "label": "Pericias (no armas)", "type": "textarea"},
    {"key": "pericias_armas", "label": "Pericias en armas", "type": "textarea"},
    {"key": "idiomas", "label": "Idiomas", "type": "textarea"},
    {"key": "conjuros", "label": "Conjuros", "type": "textarea"},
    {"key": "ataques_especiales", "label": "Ataques especiales", "type": "textarea"},
    {"key": "habilidades_especiales", "label": "Habilidades especiales (adicionales)", "type": "textarea"},
    {"key": "municion", "label": "Munición", "type": "textarea"},
    {"key": "tesoro_monedas", "label": "Tesoro: Monedas", "type": "textarea"},
    {"key": "tesoro_gemas", "label": "Tesoro: Gemas", "type": "textarea"},
    {"key": "tesoro_otros", "label": "Tesoro: Otros objetos valiosos", "type": "textarea"},
    {"key": "notas",   "label": "Notas",   "type": "textarea"},
    {"key": "armas_combate", "label": "Armas de combate", "type": "table", "min_rows": 5, "columns": [
        {"key": "arma", "label": "Arma"},
        {"key": "num_at", "label": "#AT"},
        {"key": "aj_dano", "label": "Aj.daño"},
        {"key": "gaco", "label": "GACO"},
        {"key": "dano_pm_g", "label": "Daño PM/G"},
        {"key": "alcance", "label": "Alcance"},
        {"key": "peso", "label": "Peso"},
        {"key": "talla", "label": "Talla"},
        {"key": "tipo", "label": "Tipo"},
        {"key": "velocidad", "label": "Velocidad"},
    ]},
    {"key": "equipo", "label": "Equipo", "type": "table", "min_rows": 6, "columns": [
        {"key": "objeto", "label": "Objeto"},
        {"key": "localizacion", "label": "Localiz."},
        {"key": "peso", "label": "Peso"},
    ]},
    {"key": "servidores", "label": "Servidores / Animales compañeros", "type": "table", "min_rows": 3, "columns": [
        {"key": "nombre", "label": "Nombre"},
        {"key": "ca", "label": "CA"},
        {"key": "raza_categ", "label": "Raza/Categ."},
        {"key": "dg_niv", "label": "DG/Niv."},
        {"key": "num_at", "label": "#AT"},
        {"key": "gaco", "label": "GACO"},
        {"key": "dano_efectos", "label": "Daño/Efectos"},
        {"key": "pg", "label": "pg"},
        {"key": "habilidades", "label": "Habilidades"},
        {"key": "antecedentes", "label": "Antecedentes"},
    ]},
]

SYSTEMS = {
    "adnd2e": {
        "id": "adnd2e",
        "name": "Advanced D&D 2ª Edición",
        "initiative_ascending": True,
        "short_name": "AD&D 2e",
        "description": "La era dorada del rol. Reglas clásicas, bestiarios legendarios y mazmorreos sin cuartel.",
        "theme": "orco",              # O.R.C.O.: hoja de exploración (antes "adnd2e", tomo antiguo)
        "icon": "📜",
        "resources": {
            "monsters": os.path.join(BASE_DIR, "resources", "adnd2e", "monsters"),
            "spells":   os.path.join(BASE_DIR, "resources", "adnd2e", "spells"),
            "rules":    os.path.join(BASE_DIR, "resources", "adnd2e", "rules"),
            "players":  os.path.join(BASE_DIR, "resources", "adnd2e", "players"),
        },
        "tab_labels": {
            "monsters": "Bestiario",
            "spells":   "Conjuros",
            "rules":    "Reglas",
        },
        "initiative_label": "Ini",
        "hp_label": "PG",
        "has_stress": False,
        "stress_label": "Estrés",
        "header_title": "DUNGEON MASTER · AD&D 2ª Edición",
        "character_types": ["jugador", "monstruo"],
        "rag_pdf_filter": "adnd2e",
        "assistant_name": "Gygax",
        "assistant_icon": "📜",
        "player_fields": _FIELDS_ADND2E,
        "vault_partidas_path": _vault_partidas_sub("AD&D"),
    },

}

DEFAULT_SYSTEM = "adnd2e"


def get_system(system_id: str) -> dict:
    return SYSTEMS.get(system_id, SYSTEMS[DEFAULT_SYSTEM])


def get_all_systems() -> list[dict]:
    return list(SYSTEMS.values())
