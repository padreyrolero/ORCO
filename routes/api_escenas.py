"""Escenas de la Mesa: una combinación preparada de lo que ve la tele, lo que suena y la antorcha, para montarla con un
clic en la pestaña Escenario. Se guardan por mundo en instance/escenas.json ({mundo: [escena, …]}).

Escena: {id, nombre, tele: {tipo, ruta, nombre} | null, ambiente: categoría | null, pista: fichero | null,
         antorcha: minutos | null}
"""
import json
import os
import uuid

from pathlib import Path

from flask import Blueprint, abort, current_app, jsonify, request, send_file

from database.services.mundo_actual import mundo_actual

bp = Blueprint("api_escenas", __name__, url_prefix="/api/escenas")
# Explorador de la pestaña Escenario: lo ya subido (static/uploads) y la carpeta del mundo activo, para proyectarlo
ficheros_bp = Blueprint("escenario_ficheros", __name__)

_TIPOS_TELE = {"imagen", "video", "youtube", "html", "iniciativa", "mapa", "pizarra", "negro"}


def _fichero() -> str:
    return os.path.join(os.path.dirname(current_app.config["SCREEN_COMMAND_FILE"]), "escenas.json")


def _leer() -> dict:
    try:
        with open(_fichero(), encoding="utf-8") as f:
            datos = json.load(f)
        return datos if isinstance(datos, dict) else {}
    except (OSError, ValueError):
        return {}


def _guardar(datos: dict) -> None:
    ruta = _fichero()
    tmp = ruta + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
    os.replace(tmp, ruta)


def _limpiar(data: dict) -> dict:
    tele = data.get("tele")
    if isinstance(tele, dict) and tele.get("tipo") in _TIPOS_TELE:
        tele = {"tipo": tele["tipo"], "ruta": str(tele.get("ruta") or "")[:500], "nombre": str(tele.get("nombre") or "")[:150]}
    else:
        tele = None
    antorcha = data.get("antorcha")
    try:
        antorcha = max(1, min(999, int(antorcha))) if antorcha else None
    except (TypeError, ValueError):
        antorcha = None
    return {
        "nombre": str(data.get("nombre") or "").strip()[:80],
        "tele": tele,
        "ambiente": (str(data.get("ambiente")).strip()[:40] or None) if data.get("ambiente") else None,
        "pista": (str(data.get("pista")).strip()[:300] or None) if data.get("pista") else None,
        "antorcha": antorcha,
    }


@bp.get("")
def listar():
    return jsonify(_leer().get(mundo_actual(), []))


@bp.post("")
def crear():
    escena = _limpiar(request.get_json(silent=True) or {})
    if not escena["nombre"]:
        return jsonify({"error": "La escena necesita un nombre"}), 400
    if not (escena["tele"] or escena["ambiente"] or escena["pista"] or escena["antorcha"]):
        return jsonify({"error": "La escena está vacía: pon algo en la tele, música o la antorcha"}), 400
    escena["id"] = uuid.uuid4().hex[:10]
    datos = _leer()
    datos.setdefault(mundo_actual(), []).append(escena)
    _guardar(datos)
    return jsonify(escena), 201


@bp.put("/<escena_id>")
def cambiar(escena_id):
    """Renombra: {nombre}."""
    data = request.get_json(silent=True) or {}
    datos = _leer()
    lista = datos.get(mundo_actual(), [])
    escena = next((e for e in lista if e.get("id") == escena_id), None)
    if not escena:
        return jsonify({"error": "No existe esa escena"}), 404
    nombre = str(data.get("nombre") or "").strip()[:80]
    if nombre:
        escena["nombre"] = nombre
    _guardar(datos)
    return jsonify(escena)


@bp.delete("/<escena_id>")
def borrar(escena_id):
    datos = _leer()
    lista = datos.get(mundo_actual(), [])
    nueva = [e for e in lista if e.get("id") != escena_id]
    if len(nueva) == len(lista):
        return jsonify({"error": "No existe esa escena"}), 404
    datos[mundo_actual()] = nueva
    _guardar(datos)
    return jsonify({"success": True})


# ───────────────────────────── explorador de ficheros ─────────────────────────────
_IMAGEN = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".svg"}
_VIDEO = {".mp4", ".webm", ".mov", ".m4v"}
_HTML = {".html", ".htm"}
_OCULTAS = {".obsidian", ".trash", ".git", "node_modules", "__pycache__"}


def _tipo(p: Path, con_html: bool) -> str | None:
    ext = p.suffix.lower()
    if ext in _IMAGEN:
        return "imagen"
    if ext in _VIDEO:
        return "video"
    if con_html and ext in _HTML:
        return "html"
    return None


def _raiz(nombre: str) -> Path | None:
    if nombre == "subidas":
        return Path(current_app.config["UPLOAD_DIR"]).resolve()
    if nombre == "mundo":
        from modulos.hexmapa import servidor as hexmapa
        return Path(hexmapa.MUNDO["ruta"]).resolve() if hexmapa.MUNDO else None
    return None


def _dentro(base: Path, ruta: str) -> Path | None:
    p = (base / (ruta or "")).resolve()
    return p if p == base or base in p.parents else None


@ficheros_bp.get("/api/escenario/explorar")
def explorar():
    """Una carpeta del explorador: {raiz: subidas|mundo, ruta} → {carpetas, ficheros: [{nombre, tipo, url}]}."""
    raiz = request.args.get("raiz", "subidas")
    base = _raiz(raiz)
    if base is None or not base.is_dir():
        return jsonify({"carpetas": [], "ficheros": [], "error": "Sin carpeta"})
    d = _dentro(base, request.args.get("ruta", ""))
    if d is None or not d.is_dir():
        return jsonify({"error": "No existe esa carpeta"}), 404
    carpetas, ficheros = [], []
    for p in sorted(d.iterdir(), key=lambda x: x.name.lower()):
        if p.name.startswith(".") or p.name in _OCULTAS:
            continue
        rel = p.relative_to(base).as_posix()
        if p.is_dir():
            if raiz == "subidas" and p.name == "audio":          # la música va al carril de Sonido
                continue
            carpetas.append({"nombre": p.name, "ruta": rel})
            continue
        tipo = _tipo(p, con_html=(raiz == "subidas"))
        if tipo:
            url = f"/static/uploads/{rel}" if raiz == "subidas" else f"/mundo/medios/{rel}"
            ficheros.append({"nombre": p.stem, "tipo": tipo, "url": url})
    return jsonify({"ruta": d.relative_to(base).as_posix() if d != base else "", "carpetas": carpetas, "ficheros": ficheros})


@ficheros_bp.get("/mundo/medios/<path:ruta>")
def medio_del_mundo(ruta):
    """Una imagen o un vídeo de dentro de la carpeta del mundo activo (nada fuera de ella, nada que no sea imagen o vídeo)."""
    base = _raiz("mundo")
    p = _dentro(base, ruta) if base else None
    if p is None or not p.is_file() or not _tipo(p, con_html=False) or any(x.startswith(".") for x in p.relative_to(base).parts):
        abort(404)
    return send_file(p, max_age=60)
