import os

from utils import carpeta_trabajo as _carpeta_trabajo

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', '')

    os.makedirs(INSTANCE_DIR, exist_ok=True)
    if not SECRET_KEY:
        _ruta_clave = os.path.join(INSTANCE_DIR, "secret_key")
        if not os.path.exists(_ruta_clave):
            import secrets
            with open(_ruta_clave, "w") as _f:
                _f.write(secrets.token_hex(32))
        with open(_ruta_clave) as _f:
            SECRET_KEY = _f.read().strip()

    SQLALCHEMY_DATABASE_URI = (
        "sqlite:///" + os.path.join(INSTANCE_DIR, "app.db")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    DEBUG = False
    TESTING = False

    UPLOAD_DIR = os.path.join(BASE_DIR, "static", "uploads")
    MONSTERS_DIR = os.path.join(BASE_DIR, "resources", "monsters")
    SPELLS_DIR = os.path.join(BASE_DIR, "resources", "spells")
    RULES_DIR = os.path.join(BASE_DIR, "resources", "rules")

    WHITEBOARD_STATE_FILE = os.path.join(INSTANCE_DIR, "whiteboard_state.json")
    SCREEN_COMMAND_FILE = os.path.join(INSTANCE_DIR, "screen_command.json")

    # RAG / Asistente IA
    CHROMA_DIR          = os.path.join(INSTANCE_DIR, "chroma_db")
    # Por defecto asume que rol-biblioteca está clonado como carpeta hermana
    # de este proyecto (mismo padre) — se puede sobreescribir con la env var
    # si tu instalación tiene otra disposición.
    BIBLIOTECA_PATH     = os.environ.get(
        "BIBLIOTECA_PATH",
        os.path.join(os.path.dirname(BASE_DIR), "rol-biblioteca", "biblioteca"),
    )
    BIBLIOTECA_URL      = os.environ.get("BIBLIOTECA_URL", "http://localhost:8765")
    # O.R.C.O.: carpeta de campañas (notas .md, compatible con Obsidian) y Hexmapa (módulo Mapa, de momento aparte)
    # la carpeta elegida en la pantalla de mundos (se recuerda en instance/) manda; ORCO_CAMPANAS del .env es la inicial
    ORCO_CAMPANAS       = str(_carpeta_trabajo.guardada() or "") or os.environ.get("ORCO_CAMPANAS") or os.environ.get("VAULT_PARTIDAS") or os.path.join(BASE_DIR, "ejemplo", "Partidas")
    HEXMAPA_URL         = os.environ.get("HEXMAPA_URL", "").rstrip("/")
    OLLAMA_URL          = "http://localhost:11434"
    OLLAMA_CHAT_MODEL   = "qwen2.5:7b-instruct-q4_K_M"
    OLLAMA_EMBED_MODEL  = "nomic-embed-text"
    RAG_K               = 2
    RAG_CHUNK_SIZE      = 600
    RAG_CHUNK_OVERLAP   = 60

    # Carpetas de la biblioteca a indexar (relativas a BIBLIOTECA_PATH)
    RAG_INDEX_FOLDERS = [
        "Dungeons & Dragons/AD&D 2ª edición/Core y Suplementos",
    ]


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


class ProductionConfig(Config):
    DEBUG = False