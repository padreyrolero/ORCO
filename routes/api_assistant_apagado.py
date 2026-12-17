"""El asistente con IA cuando no está instalado (sin requirements-ia.txt): responde «no disponible» en vez de un 404,
para que la Mesa lo diga así en lugar de mostrar un error."""
from flask import Blueprint, jsonify

bp = Blueprint("api_assistant_apagado", __name__, url_prefix="/api/assistant")


@bp.get("/status")
def status():
    return jsonify({"ollama_ready": False, "chroma_ready": False, "indexed_pdfs": 0, "indexed_grimoire": 0, "instalado": False})


@bp.get("/models")
def models():
    return jsonify({"ollama": [], "claude": [], "has_claude_key": False, "instalado": False})


@bp.get("/ollama/recommended")
def recomendados():
    return jsonify([])
