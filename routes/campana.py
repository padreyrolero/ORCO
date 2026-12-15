"""Módulo Campaña de O.R.C.O.: notas Markdown de la carpeta de campañas (compatible con Obsidian).

La carpeta es ORCO_CAMPANAS (en .env); si no está, VAULT_PARTIDAS. Todo lo que se lee y escribe queda dentro de ella.
  GET  /campana                      la página (árbol, editor con vista enriquecida, propiedades, enlaces)
  GET  /api/campana/arbol            carpetas y notas (.md) y adjuntos (imágenes)
  GET  /api/campana/nota?ruta=       texto y fecha de modificación (mtime) de una nota
  PUT  /api/campana/nota             {ruta, texto, mtime}: guarda; 409 si alguien (Obsidian) la cambió desde mtime
  POST /api/campana/nueva            {carpeta, nombre, plantilla}: crea una nota (no pisa ninguna)
  GET  /api/campana/enlaces?ruta=    notas que enlazan a esta con [[...]]
  GET  /api/campana/buscar?q=        por nombre y por contenido
  GET  /api/campana/archivo?ruta=    imágenes y adjuntos, para verlos en el editor
"""
import os
import re
import time
from pathlib import Path

from flask import Blueprint, abort, current_app, jsonify, render_template, request, send_file

bp = Blueprint("campana", __name__)

OCULTOS = {".obsidian", ".trash", ".git", "__pycache__"}
ADJUNTOS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".avif", ".pdf"}
PLANTILLAS = {
    "vacia": "",
    "sesion": "---\ntipo: sesión\nfecha: {hoy}\njugadores: []\n---\n\n# {nombre}\n\n## Resumen\n\n## Escenas\n- [ ] \n\n## PNJ que aparecen\n\n## Botín y consecuencias\n\n## Para la siguiente\n",
    "pj": "---\ntipo: PJ\njugador: \nclase: \nnivel: 1\nmr: 12\n---\n\n# {nombre}\n\n## Quién es\n\n## Equipo\n\n## Vínculos\n\n## Notas del máster\n",
    "pnj": "---\ntipo: PNJ\nlugar: \nfaccion: \nactitud: \n---\n\n# {nombre}\n\n## Aspecto y voz\n\n## Qué quiere\n\n## Qué sabe\n\n## Secretos\n",
    "lugar": "---\ntipo: lugar\nregion: \nhex: \n---\n\n# {nombre}\n\n## Primera impresión\n\n## Qué hay\n\n## Quién vive aquí\n\n## Ganchos\n- [ ] \n",
    "faccion": "---\ntipo: facción\nlider: \nsede: \n---\n\n# {nombre}\n\n## Qué buscan\n\n## Recursos\n\n## Relojes\n- [ ] \n\n## Miembros\n",
}


def raiz() -> Path:
    from modulos.hexmapa import servidor as hexmapa
    if hexmapa.MUNDO:                                          # las notas son las del mundo activo
        return Path(hexmapa.MUNDO["ruta"]).resolve()
    ruta = current_app.config.get("ORCO_CAMPANAS") or os.environ.get("ORCO_CAMPANAS") or os.environ.get("VAULT_PARTIDAS", "")
    if not ruta or not Path(ruta).is_dir():
        abort(503, "Falta ORCO_CAMPANAS en .env (la carpeta de campañas)")
    return Path(ruta).resolve()


def dentro(rel: str) -> Path:
    base = raiz()
    p = (base / (rel or "")).resolve()
    if p != base and base not in p.parents:
        abort(400, "ruta fuera de la carpeta de campañas")
    if any(parte in OCULTOS for parte in p.relative_to(base).parts):
        abort(400, "ruta no permitida")
    return p


def rel(p: Path) -> str:
    return p.relative_to(raiz()).as_posix()


def escribir(p: Path, texto: str):
    """Atómico (temporal + renombrar) y con permisos 664: el WebDAV de Obsidian no lee ficheros 600."""
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(f".{p.name}.orco-tmp")
    tmp.write_text(texto, encoding="utf-8")
    os.chmod(tmp, 0o664)
    os.replace(tmp, p)


@bp.app_context_processor
def datos_orco():                                              # para la barra común y el tema en cualquier plantilla
    tema = request.cookies.get("orco_tema", "claro")
    if tema not in ("claro", "oscuro", "auto", "tomo"):
        tema = "claro"
    return {"orco_hexmapa_url": current_app.config.get("HEXMAPA_URL", ""), "orco_tema": tema,
            "orco_modo": tema if tema in ("oscuro", "auto") else "claro"}


@bp.route("/campana")
def pagina():
    return render_template("campana.html", hexmapa_url=current_app.config.get("HEXMAPA_URL", ""))


@bp.get("/api/campana/arbol")
def arbol():
    base, notas, adjuntos = raiz(), [], []
    for carpeta, dirs, ficheros in os.walk(base):
        dirs[:] = sorted(d for d in dirs if d not in OCULTOS and not d.startswith("."))
        for f in sorted(ficheros):
            p = Path(carpeta) / f
            if f.startswith("."):
                continue
            if p.suffix.lower() == ".md":
                notas.append({"ruta": rel(p), "nombre": p.stem, "mtime": p.stat().st_mtime})
            elif p.suffix.lower() in ADJUNTOS:
                adjuntos.append(rel(p))
    return jsonify({"raiz": base.name, "notas": notas, "adjuntos": adjuntos})


@bp.get("/api/campana/nota")
def leer_nota():
    p = dentro(request.args.get("ruta", ""))
    if p.suffix.lower() != ".md" or not p.is_file():
        abort(404)
    return jsonify({"ruta": rel(p), "texto": p.read_text(encoding="utf-8"), "mtime": p.stat().st_mtime})


@bp.put("/api/campana/nota")
def guardar_nota():
    d = request.get_json(force=True)
    p = dentro(d.get("ruta", ""))
    if p.suffix.lower() != ".md":
        abort(400, "solo notas .md")
    if p.exists() and d.get("mtime") is not None and abs(p.stat().st_mtime - float(d["mtime"])) > 0.001 and not d.get("forzar"):
        return jsonify({"conflicto": True, "texto": p.read_text(encoding="utf-8"), "mtime": p.stat().st_mtime}), 409
    escribir(p, d.get("texto", ""))
    return jsonify({"ok": True, "mtime": p.stat().st_mtime})


@bp.post("/api/campana/nueva")
def nueva():
    d = request.get_json(force=True)
    nombre = re.sub(r'[\\/:*?"<>|#^\[\]]', "", str(d.get("nombre", ""))).strip()[:120]
    if not nombre:
        abort(400, "falta el nombre")
    p = dentro(f"{d.get('carpeta', '').strip('/')}/{nombre}.md".lstrip("/"))
    if p.exists():
        return jsonify({"ruta": rel(p), "existia": True})
    plantilla = PLANTILLAS.get(d.get("plantilla", "vacia"), "")
    escribir(p, plantilla.format(nombre=nombre, hoy=time.strftime("%Y-%m-%d")) if plantilla else f"# {nombre}\n\n")
    return jsonify({"ruta": rel(p), "existia": False})


@bp.get("/api/campana/enlaces")
def enlaces():
    p = dentro(request.args.get("ruta", ""))
    patron = re.compile(r"\[\[" + re.escape(p.stem) + r"(\|[^\]]*|#[^\]]*)?\]\]", re.I)
    out = []
    for q in raiz().rglob("*.md"):
        if q == p or any(x in OCULTOS for x in q.parts):
            continue
        try:
            texto = q.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        m = patron.search(texto)
        if m:
            linea = texto[max(0, texto.rfind("\n", 0, m.start()) + 1):texto.find("\n", m.end()) if texto.find("\n", m.end()) > 0 else len(texto)]
            out.append({"ruta": rel(q), "nombre": q.stem, "contexto": linea.strip()[:200]})
    return jsonify({"enlaces": sorted(out, key=lambda x: x["nombre"].lower())})


@bp.get("/api/campana/buscar")
def buscar():
    q = request.args.get("q", "").strip().lower()
    if len(q) < 2:
        return jsonify({"resultados": []})
    out = []
    for p in raiz().rglob("*.md"):
        if any(x in OCULTOS for x in p.parts):
            continue
        try:
            texto = p.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        i = texto.lower().find(q)
        if q in p.stem.lower() or i >= 0:
            out.append({"ruta": rel(p), "nombre": p.stem, "contexto": texto[max(0, i - 60):i + 100].replace("\n", " ") if i >= 0 else ""})
        if len(out) >= 60:
            break
    out.sort(key=lambda x: (q not in x["nombre"].lower(), x["nombre"].lower()))
    return jsonify({"resultados": out})


@bp.get("/api/campana/archivo")
def archivo():
    ruta = request.args.get("ruta", "")
    p = dentro(ruta)
    if not p.is_file():                                        # ![[foto.png]]: Obsidian lo busca en todo el vault por nombre
        nombre = Path(ruta).name
        p = next((x for x in raiz().rglob(nombre) if x.is_file() and not any(o in OCULTOS for o in x.parts)), None)
        if not p:
            abort(404)
    if p.suffix.lower() not in ADJUNTOS:
        abort(400)
    return send_file(p)
