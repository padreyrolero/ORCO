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
    "sesion": "---\ntipo: sesión\nfecha: {hoy}\njugadores: []\n---\n\n## Resumen\n\n## Escenas\n- [ ] \n\n## PNJ que aparecen\n\n## Botín y consecuencias\n\n## Para la siguiente\n",
    "pj": "---\ntipo: PJ\njugador: \nclase: \nnivel: 1\nmr: 12\n---\n\n## Quién es\n\n## Equipo\n\n## Vínculos\n\n## Notas del máster\n",
    "pnj": "---\ntipo: PNJ\nlugar: \nfaccion: \nactitud: \n---\n\n## Aspecto y voz\n\n## Qué quiere\n\n## Qué sabe\n\n## Secretos\n",
    "lugar": "---\ntipo: lugar\nregion: \nhex: \n---\n\n## Primera impresión\n\n## Qué hay\n\n## Quién vive aquí\n\n## Ganchos\n- [ ] \n",
    "faccion": "---\ntipo: facción\nlider: \nsede: \n---\n\n## Qué buscan\n\n## Recursos\n\n## Relojes\n- [ ] \n\n## Miembros\n",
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
    base, notas, adjuntos, carpetas = raiz(), [], [], []
    for carpeta, dirs, ficheros in os.walk(base):
        dirs[:] = sorted(d for d in dirs if d not in OCULTOS and not d.startswith("."))
        carpetas += [rel(Path(carpeta) / d) for d in dirs]                 # también las vacías (PNJ/, Bestiario/…)
        for f in sorted(ficheros):
            p = Path(carpeta) / f
            if f.startswith("."):
                continue
            if p.suffix.lower() == ".md":
                notas.append({"ruta": rel(p), "nombre": p.stem, "mtime": p.stat().st_mtime})
            elif p.suffix.lower() in ADJUNTOS:
                adjuntos.append(rel(p))
    return jsonify({"raiz": base.name, "notas": notas, "adjuntos": adjuntos, "carpetas": carpetas})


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
    escribir(p, plantilla.format(nombre=nombre, hoy=time.strftime("%Y-%m-%d")) if plantilla else "")   # el título es el nombre de la nota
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


@bp.get("/api/campana/esquema")
def esquema():
    """Si la nota es una ficha del mundo (PJ/, PNJ/, Bestiario/… según su sistema), sus campos en orden, para el formulario de propiedades."""
    p = dentro(request.args.get("ruta", ""))
    try:
        from database.services.system_state_service import get_active_system_id
        from systems.registry import get_system
        sistema = get_system(get_active_system_id())
    except Exception:
        return jsonify({"tipo": None})
    carpeta = p.parent.relative_to(raiz()).as_posix() if p.parent != raiz() else ""
    for tipo, hoja in (sistema.get("sheets") or {}).items():
        if carpeta == hoja.get("folder"):
            from systems import caracteristicas
            claves = {c["key"] for c in hoja.get("fields") or []}
            return jsonify({"tipo": tipo, "nombre": hoja.get("name", tipo), "campos": [
                {"clave": c["key"], "nombre": c.get("label") or c["key"], "tipo": c.get("type", "text"), "grupo": c.get("group") or "",
                 "opciones": c.get("options") or [], **({"formula": c["formula"]} if c.get("formula") else {})}
                for c in hoja.get("fields") or [] if c.get("type") != "table"],
                "caracteristicas": [c for c in caracteristicas.para_navegador(sistema) if c["clave"] in claves]})
    return jsonify({"tipo": None})


@bp.post("/api/campana/calcular")
def calcular():
    """{ruta, props}: los campos calculados de esa ficha con las propiedades que tiene ahora el editor (sin guardar).
    → {valores: {clave: valor}, fallos: {clave: motivo}}"""
    from database.services.system_state_service import get_active_system_id
    from systems import calculados
    from systems.registry import get_system
    d = request.get_json(silent=True) or {}
    p = dentro(d.get("ruta", ""))
    sistema = get_system(get_active_system_id())
    carpeta = p.parent.relative_to(raiz()).as_posix() if p.parent != raiz() else ""
    hoja = next((h for h in (sistema.get("sheets") or {}).values() if h.get("folder") == carpeta), None)
    props = d.get("props") if isinstance(d.get("props"), dict) else {}
    if not hoja or not hoja.get("calculo"):
        return jsonify({"valores": {}, "fallos": {}})
    meta = dict(props)
    fallos = calculados.aplicar(hoja, meta)
    claves = [c["key"] for c in hoja["fields"] if c.get("type") == "calc"]
    return jsonify({"valores": {k: meta.get(k) for k in claves if k not in fallos or meta.get(k) not in (None, "")}, "fallos": fallos})


@bp.post("/api/campana/tirar-caracteristicas")
def tirar_caracteristicas():
    """Tira las características del sistema activo (las que pida el navegador, o todas): {clave: {valor, detalle}}."""
    from database.services.system_state_service import get_active_system_id
    from systems import caracteristicas
    from systems.registry import get_system
    pedidas = set((request.get_json(silent=True) or {}).get("claves") or [])
    lista = [c for c in (get_system(get_active_system_id()).get("caracteristicas") or {}).get("lista", [])
             if not pedidas or c["key"] in pedidas]
    return jsonify({c["key"]: t for c in lista if (t := caracteristicas.tirar(c))})


@bp.post("/api/campana/renombrar")
def renombrar():
    """Cambia el nombre de una nota y actualiza los [[enlaces]] que la apuntan en las demás notas del mundo."""
    d = request.get_json(force=True)
    p = dentro(d.get("ruta", ""))
    nuevo = re.sub(r'[\\/:*?"<>|#^\[\]]', "", str(d.get("nombre", ""))).strip()[:120]
    if not p.is_file() or p.suffix.lower() != ".md":
        abort(404)
    if not nuevo:
        abort(400, "falta el nombre")
    destino = p.with_name(nuevo + ".md")
    if destino.exists() and destino.resolve() != p.resolve():
        abort(409, "ya hay una nota con ese nombre en esa carpeta")
    viejo = p.stem
    p.rename(destino)
    homonimas = [q for q in raiz().rglob(viejo + ".md") if not any(x in OCULTOS for x in q.parts)]
    if homonimas:                                              # otra nota se llama igual: [[viejo]] puede ser de ella; no se toca
        return jsonify({"ruta": rel(destino), "mtime": destino.stat().st_mtime, "enlaces_cambiados": 0,
                        "aviso": f"hay otra nota llamada «{viejo}» ({rel(homonimas[0])}): los enlaces no se han cambiado"})
    patron = re.compile(r"(!?\[\[)" + re.escape(viejo) + r"((?:#[^\]|]*)?(?:\|[^\]]*)?\]\])", re.I)
    cambiadas = 0
    for q in raiz().rglob("*.md"):
        if any(x in OCULTOS for x in q.parts):
            continue
        try:
            texto = q.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        nuevo_texto = patron.sub(lambda m: m.group(1) + nuevo + m.group(2), texto)
        if nuevo_texto != texto:
            escribir(q, nuevo_texto)
            cambiadas += 1
    return jsonify({"ruta": rel(destino), "mtime": destino.stat().st_mtime, "enlaces_cambiados": cambiadas})


@bp.get("/api/campana/personajes")
def personajes():
    """Los PJ y PNJ del mundo (las fichas de sus carpetas, según su sistema), para la sección «Personajes» de Campaña."""
    try:
        from database.services.system_state_service import get_active_system_id
        from systems import fichas
        from systems.registry import get_system
        sistema = get_system(get_active_system_id())
    except Exception:
        return jsonify({"tipos": []})
    salida = []
    for tipo in ("pj", "pnj"):
        hoja = (sistema.get("sheets") or {}).get(tipo)
        if not hoja:
            continue
        carpeta = raiz() / hoja.get("folder", tipo.upper())
        notas = []
        if carpeta.is_dir():
            for p in sorted(carpeta.glob("*.md"), key=lambda p: p.stem.lower()):
                try:
                    if fichas.es_ficha(p):
                        notas.append({"ruta": rel(p), "nombre": p.stem})
                except Exception:
                    continue
        salida.append({"tipo": tipo, "nombre": hoja.get("name", tipo), "carpeta": hoja.get("folder"), "notas": notas})
    return jsonify({"tipos": salida})


@bp.post("/api/campana/duplicar")
def duplicar():
    """Copia una nota en su misma carpeta con otro nombre (para usar una como plantilla: un PNJ, una sesión, un lugar…)."""
    d = request.get_json(force=True)
    p = dentro(d.get("ruta", ""))
    if not p.is_file() or p.suffix.lower() != ".md":
        abort(404)
    nombre = re.sub(r'[\\/:*?"<>|#^\[\]]', "", str(d.get("nombre", ""))).strip()[:120]
    if not nombre:
        abort(400, "falta el nombre")
    destino = p.with_name(nombre + ".md")
    if destino.exists():
        return jsonify({"error": "ya hay una nota con ese nombre en esa carpeta"}), 409
    texto = p.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", texto, re.S)                 # si la cabecera lleva «nombre:», pasa a ser el nuevo
    if m and re.search(r"^nombre:", m.group(1), re.M):
        cab = re.sub(r"^nombre:.*$", "nombre: " + yaml_texto(nombre), m.group(1), count=1, flags=re.M)
        texto = f"---\n{cab}\n---\n" + texto[m.end():]
    escribir(destino, texto)
    return jsonify({"ruta": rel(destino)})


@bp.post("/api/campana/borrar")
def borrar():
    """Quita una nota (o un adjunto): no se borra, pasa a la papelera de la carpeta de trabajo (.trash/), con su ruta dentro del
    mundo, de donde se puede recuperar a mano. Nada de O.R.C.O. mira dentro de la papelera."""
    import shutil
    d = request.get_json(force=True)
    p = dentro(d.get("ruta", ""))
    if not p.is_file():
        abort(404)
    try:
        from modulos.hexmapa import servidor as hexmapa
        madre = Path(hexmapa.PARTIDAS).resolve() if hexmapa.MUNDO else raiz()
    except Exception:
        madre = raiz()
    base = raiz()
    nombre_mundo = base.name if base != madre else "notas"
    destino = madre / ".trash" / f"{nombre_mundo}-notas-{time.strftime('%Y%m%d')}" / p.relative_to(base)
    if destino.exists():
        destino = destino.with_name(f"{destino.stem} ({time.strftime('%H%M%S')}){destino.suffix}")
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(p), str(destino))
    return jsonify({"ok": True, "papelera": destino.relative_to(madre).as_posix()})


def yaml_texto(v: str) -> str:
    import yaml
    return yaml.safe_dump(v, allow_unicode=True, default_flow_style=True).strip().removesuffix("\n...").removesuffix("...").strip()
