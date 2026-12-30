"""Mapa de relaciones: PJ, PNJ y otras notas del mundo como hexágonos, unidos por las relaciones de sus notas.

Es del máster (no se proyecta) y se entra desde el Mapa. Hay un tablero por campaña (un CAMPANA.md del mundo); si el
mundo no tiene campañas, uno general con el nombre del mundo. Todo sale de las notas y se escribe en ellas
(ver utils/relaciones.py): las relaciones en `relaciones:` y el sitio de cada uno en `relaciones_pos:`.

  GET  /relaciones[?campana=…]          la página
  GET  /api/relaciones?campana=…        {campanas, campana, nodos, disponibles, uniones, menciones}
  POST /api/relaciones/poner            {ruta, campana, c, r}: coloca la nota en el tablero (c = null la quita)
  POST /api/relaciones/relacion         {de, a, texto, tono, quitar?, antes?}: escribe la relación en la nota «de»
  POST /api/relaciones/faccion          {ruta, faccion, quitar?}: añade o quita la facción en la propiedad faccion: de la nota
  GET  /api/relaciones/ficha?ruta=…     lo que se sabe del personaje, para el panel: {info: [{titulo, html}], secciones: [{titulo, datos}]}
  POST /api/relaciones/nueva-faccion    {nombre, color?, miembro?}: crea la nota de la facción en Facciones/ (y apunta al miembro)

Facciones: notas con «tipo: facción». Se pertenece por la propiedad faccion: del personaje o por los [[enlaces]] de «## Miembros»
de la facción (valen las dos). Cada una tiene su color (el «color:» de su nota o uno de PALETA); se dibuja como reborde.
"""
from pathlib import Path

from flask import Blueprint, abort, jsonify, render_template, request

from routes.campana import OCULTOS, dentro, raiz, rel
from utils import relaciones as R

bp = Blueprint("relaciones", __name__)

# Carpetas del mundo que no son de personajes (no se ofrecen para el tablero, aunque se pueden enlazar)
NO_SON_PERSONAJES = {"mapas", "sistema", "tablas", "encuentros", "mesa", "adjuntos", "bestiario"}
IMAGENES = (".png", ".jpg", ".jpeg", ".webp", ".gif")
# Colores de las facciones sin «color:» propio: distintos entre sí y legibles en claro y en oscuro
# (sin el rojo de los PJ ni del tono «mal», que se confundirían)
PALETA = ["#3F767C", "#B07A12", "#6B4FA0", "#2E6B57", "#B0466F", "#3B6BB5", "#7A7F2A", "#A85C2A", "#5B6670", "#8C3B8C"]


def _campanas() -> list[dict]:
    from modulos.hexmapa import mundos
    from modulos.hexmapa import servidor as hexmapa
    if not hexmapa.MUNDO:
        abort(503, "No hay ningún mundo activo: elige uno en Mundos.")
    salida = [{"nombre": p.parent.name, "ruta": p.relative_to(raiz()).as_posix() if raiz() in p.parents else ""}
              for p in mundos.campanas_de(hexmapa.PARTIDAS, hexmapa.MUNDO)]
    return salida or [{"nombre": hexmapa.MUNDO["nombre"], "ruta": ""}]       # sin campañas: un tablero del mundo


def _carpetas_fichas() -> dict[str, str]:
    """{carpeta: tipo} de las fichas de personaje del sistema del mundo (PJ/ → pj, PNJ/ → pnj)."""
    try:
        from database.services.system_state_service import get_active_system_id
        from systems.registry import get_system
        hojas = get_system(get_active_system_id()).get("sheets") or {}
    except Exception:
        hojas = {}
    return {(hojas.get(t) or {}).get("folder", t.upper()).lower(): t for t in ("pj", "pnj")}


def _imagen(meta: dict, cuerpo: str, texto: str) -> str:
    """El retrato de la ficha o la primera imagen que incruste la nota (![[foto.jpg]])."""
    if isinstance(meta.get("portrait_path"), str) and meta["portrait_path"].strip():
        return meta["portrait_path"].strip()
    import re
    from urllib.parse import quote
    m = re.search(r"!\[\[([^\]|#]+\.(?:png|jpe?g|webp|gif))(?:\|[^\]]*)?\]\]", texto, re.I)
    return f"/api/campana/archivo?ruta={quote(m.group(1).strip())}" if m else ""


def _notas() -> list[dict]:
    """Todas las notas del mundo con lo que necesita el tablero (las ilegibles se saltan)."""
    base, fichas_tipo, salida = raiz(), _carpetas_fichas(), []
    for p in sorted(base.rglob("*.md")):
        partes = p.relative_to(base).parts
        if any(x in OCULTOS or x.startswith(".") for x in partes) or p.name.startswith("_"):
            continue
        try:
            texto = p.read_text(encoding="utf-8")
            meta, cuerpo, _ = R.cabecera(texto)
        except (OSError, UnicodeDecodeError, R.NotaInvalida):
            continue
        carpeta = partes[0].lower() if len(partes) > 1 else ""
        tipo = "faccion" if R.es_faccion(meta) else fichas_tipo.get(carpeta) if len(partes) == 2 else None
        nombre = str(meta.get("nombre") or p.stem).strip()
        salida.append({"ruta": rel(p), "stem": p.stem, "nombre": nombre, "tipo": tipo or "nota", "meta": meta,
                       "cuerpo": cuerpo, "imagen": _imagen(meta, cuerpo, texto), "carpeta": carpeta})
    return salida


def _facciones(notas: list[dict], por_nombre: dict) -> tuple[list[dict], dict]:
    """([{id, nombre, ruta, color, miembros}], {ruta del miembro: {id de la facción: "nota"|"faccion"|"las dos"}}).
    Una facción que solo aparece en faccion: de alguien, sin nota propia, también cuenta (sin ruta)."""
    fac, de_quien = {}, {}

    def facc(nombre):
        nota = por_nombre.get(nombre.lower())
        if nota and nota["tipo"] == "faccion":
            clave = nota["nombre"].lower()
            fac.setdefault(clave, {"id": clave, "nombre": nota["nombre"], "ruta": nota["ruta"], "color": R.color_de(nota["meta"])})
        else:
            clave = nombre.lower()
            fac.setdefault(clave, {"id": clave, "nombre": nombre, "ruta": None, "color": None})
        return clave

    def apuntar(ruta, clave, origen):
        d = de_quien.setdefault(ruta, {})
        d[clave] = "las dos" if d.get(clave) not in (None, origen) else origen

    for n in notas:
        if n["tipo"] == "faccion":
            facc(n["stem"])
            for nombre in R.miembros_de(n["cuerpo"]):
                otro = por_nombre.get(nombre.lower())
                if otro and otro["ruta"] != n["ruta"]:
                    apuntar(otro["ruta"], n["nombre"].lower(), "faccion")
        else:
            for nombre in R.facciones_de(n["meta"]):
                apuntar(n["ruta"], facc(nombre), "nota")
    lista = sorted(fac.values(), key=lambda f: f["nombre"].lower())
    for i, f in enumerate(lista):
        f["color"] = f["color"] or PALETA[i % len(PALETA)]
        f["miembros"] = sum(1 for d in de_quien.values() if f["id"] in d)
    return lista, de_quien


@bp.get("/relaciones")
def pagina():
    return render_template("relaciones.html")


@bp.get("/api/relaciones")
def datos():
    campanas = _campanas()
    pedida = request.args.get("campana")
    campana = next((c for c in campanas if c["nombre"] == pedida), campanas[0])["nombre"]
    notas = _notas()
    por_nombre = {}
    for n in notas:                                              # [[Mirela]] busca por nombre de fichero y por «nombre:»
        por_nombre.setdefault(n["stem"].lower(), n)
        por_nombre.setdefault(n["nombre"].lower(), n)
    facciones, de_quien = _facciones(notas, por_nombre)
    nodos, disponibles = [], []
    for n in notas:
        pos = R.posicion(n["meta"], campana)
        suyas = de_quien.get(n["ruta"], {})
        ficha = {"ruta": n["ruta"], "nombre": n["nombre"], "tipo": n["tipo"], "imagen": n["imagen"],
                 "facciones": list(suyas), "origen": suyas}
        if n["tipo"] == "faccion":
            ficha["faccion"] = n["nombre"].lower()
        if pos:
            nodos.append({**ficha, "c": pos[0], "r": pos[1]})
        elif n["tipo"] in ("pj", "pnj", "faccion") or suyas or (R.CLAVE in n["meta"] and n["carpeta"] not in NO_SON_PERSONAJES):
            disponibles.append(ficha)
    en_tablero = {x["ruta"] for x in nodos}
    uniones, menciones = {}, set()
    for n in notas:
        if n["ruta"] not in en_tablero:
            continue
        for r in R.relaciones_de(n["meta"]):
            otro = por_nombre.get(r["a"].lower())
            if not otro or otro["ruta"] == n["ruta"] or otro["ruta"] not in en_tablero:
                continue
            clave = tuple(sorted((n["ruta"], otro["ruta"])))
            u = uniones.setdefault(clave, {"a": clave[0], "b": clave[1], "textos": []})
            u["textos"].append({"de": n["ruta"], "a": otro["ruta"], "nombre_a": otro["stem"], "escrito": r["a"],
                               "texto": r["texto"], "tono": r["tono"]})
        for nombre in R.menciones(n["cuerpo"]):
            otro = por_nombre.get(nombre.lower())
            if n["tipo"] == "faccion" and otro and n["nombre"].lower() in de_quien.get(otro["ruta"], {}):
                continue                                         # «## Miembros» de la facción: ya lo dice el reborde
            if otro and otro["ruta"] != n["ruta"] and otro["ruta"] in en_tablero:
                menciones.add(tuple(sorted((n["ruta"], otro["ruta"]))))
    for u in uniones.values():                                   # el color de la línea: el tono que haya (si hay dos, el primero)
        u["tono"] = next((t["tono"] for t in u["textos"] if t["tono"]), "")
    return jsonify({"campanas": campanas, "campana": campana, "tonos": list(R.TONOS), "facciones": facciones,
                    "nodos": sorted(nodos, key=lambda x: x["nombre"].lower()),
                    "disponibles": sorted(disponibles, key=lambda x: (x["tipo"] != "pj", x["tipo"] != "pnj", x["nombre"].lower())),
                    "uniones": list(uniones.values()),
                    "menciones": [{"a": a, "b": b} for a, b in sorted(menciones) if (a, b) not in uniones]})


def _nota(ruta: str) -> Path:
    p = dentro(ruta)
    if not p.is_file() or p.suffix.lower() != ".md":
        abort(404, "no encuentro esa nota")
    return p


def _campana_valida(nombre: str) -> str:
    if nombre not in {c["nombre"] for c in _campanas()}:
        abort(400, "esa campaña no es de este mundo")
    return nombre


@bp.post("/api/relaciones/poner")
def poner():
    d = request.get_json(silent=True) or {}
    p, campana = _nota(str(d.get("ruta") or "")), _campana_valida(str(d.get("campana") or ""))
    c, r = d.get("c"), d.get("r")
    if c is not None and not (isinstance(c, int) and isinstance(r, int) and -500 <= c <= 500 and -500 <= r <= 500):
        abort(400, "posición no válida")
    try:
        R.poner_posicion(p, campana, c, r)
    except R.NotaInvalida as e:
        abort(409, f"{p.stem}: {e}")
    return jsonify({"ok": True})


@bp.post("/api/relaciones/relacion")
def relacion():
    d = request.get_json(silent=True) or {}
    de, a = _nota(str(d.get("de") or "")), _nota(str(d.get("a") or ""))
    if de == a:
        abort(400, "una nota no se relaciona consigo misma")
    texto = " ".join(str(d.get("texto") or "").split())[:160].replace("(", "").replace(")", "")
    tono = str(d.get("tono") or "")
    if tono and tono not in R.TONOS:
        abort(400, "tono desconocido")
    try:
        R.poner_relacion(de, a.stem, texto, tono, quitar=bool(d.get("quitar")), antes=d.get("antes") or None)
    except R.NotaInvalida as e:
        abort(409, f"{de.stem}: {e}")
    return jsonify({"ok": True})


@bp.post("/api/relaciones/faccion")
def faccion():
    d = request.get_json(silent=True) or {}
    p = _nota(str(d.get("ruta") or ""))
    nombre = " ".join(str(d.get("faccion") or "").replace("[", "").replace("]", "").split())[:80]
    if not nombre:
        abort(400, "falta el nombre de la facción")
    try:
        R.poner_faccion(p, nombre, quitar=bool(d.get("quitar")))
    except R.NotaInvalida as e:
        abort(409, f"{p.stem}: {e}")
    return jsonify({"ok": True})


# Propiedades que son del tablero o técnicas: no salen en la ficha resumida
_NO_EN_FICHA = {R.CLAVE, R.CLAVE_POS, R.CLAVE_FACCION, "facciones", "portrait_path", "nombre", "tipo", "slug", "tags", "aliases",
                "cssclasses", "hexmapa_grupos"}


def _html(texto: str) -> str:
    """El Markdown de una nota como HTML para el panel: sin imágenes, los [[enlaces]] como texto y sin HTML propio
    (un mundo importado de otra persona no puede meter código en la página)."""
    import re
    import markdown
    t = str(texto or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = re.sub(r"!\[\[[^\]]*\]\]|!\[[^\]]*\]\([^)]*\)", "", t)
    t = re.sub(r"\[\[([^\]|#]+)(?:#[^\]|]*)?\|([^\]]+)\]\]", r"\2", t)
    t = re.sub(r"\[\[([^\]|#]+)(?:#[^\]]*)?\]\]", r"\1", t)
    t = re.sub(r"^\s*---+\s*$", "", t, flags=re.M)                     # separadores sueltos
    t = re.sub(r"^\*\*([^*]+)\*\*::", r"**\1**:", t, flags=re.M)        # campos de Dataview (**CA**:: 13)
    t = re.sub(r"\n{3,}", "\n\n", t).strip()
    return markdown.markdown(t, extensions=["tables", "sane_lists"]) if t else ""


@bp.get("/api/relaciones/ficha")
def ficha():
    """Lo que se sabe del personaje: primero sus textos (los campos de texto largo de su ficha, como la historia, y el
    texto de la nota, con su formato); después el resumen de su ficha (PJ y PNJ con el esquema de su sistema y el
    modificador de sus características; el resto, sus propiedades sencillas)."""
    p = _nota(request.args.get("ruta", ""))
    try:
        meta, cuerpo, _ = R.cabecera(p.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, R.NotaInvalida) as e:
        abort(409, str(e))
    tipo = _carpetas_fichas().get(p.parent.name.lower()) if p.parent.parent == raiz() else None
    info, secciones = [], []
    if tipo:
        from database.services.system_state_service import get_active_system_id
        from systems import fichas
        from systems.caracteristicas import para_resumen
        from systems.registry import get_system
        from utils.sheet_summary import desde_esquema
        sistema = get_system(get_active_system_id())
        hoja = (sistema.get("sheets") or {}).get(tipo) or {}
        try:
            leida = fichas.leer(p, hoja)                                   # con sus tablas y sus campos calculados
            meta, cuerpo = leida["meta"], leida["cuerpo"]
        except Exception:
            pass
        for f in hoja.get("fields", []):                                    # historia, trasfondo, notas…
            if f.get("type") == "textarea" and str(meta.get(f["key"]) or "").strip():
                info.append({"titulo": f.get("label") or f["key"], "html": _html(meta[f["key"]])})
        for s in desde_esquema(hoja, meta, para_resumen(sistema)):
            datos = [{"k": it["label"], "v": it["value"], "mod": it.get("mod"), "ancho": bool(it.get("wide"))}
                     for it in s["items"] if it.get("type") != "textarea" and it.get("label")
                     and str(it.get("value") or "").strip() not in ("", "—")]
            if datos:
                secciones.append({"titulo": s["title"], "datos": datos})
    else:
        datos = [{"k": k.replace("_", " ").capitalize(), "v": str(v)} for k, v in meta.items()
                 if k not in _NO_EN_FICHA and isinstance(v, (str, int, float)) and not isinstance(v, bool) and str(v).strip()
                 and len(str(v)) <= 160]
        if datos:
            secciones.append({"titulo": "Datos", "datos": datos})
    html = _html(cuerpo)
    if html:
        info.append({"titulo": "Nota", "html": html})
    return jsonify({"info": info, "secciones": secciones})


@bp.post("/api/relaciones/nueva-faccion")
def nueva_faccion():
    """Crea la nota de una facción (la plantilla de Campaña, con su color) en Facciones/ del mundo; si llega «miembro»
    (la ruta de un personaje), le apunta la facción en su nota."""
    import re
    from routes.campana import PLANTILLAS, escribir
    d = request.get_json(silent=True) or {}
    nombre = re.sub(r'[\\/:*?"<>|#^\[\]]', "", " ".join(str(d.get("nombre") or "").split()))[:80].strip(" .")
    if not nombre:
        abort(400, "falta el nombre de la facción")
    color = str(d.get("color") or "").strip()
    if color and not R._COLOR.match(color):
        abort(400, "color no válido")
    destino = raiz() / "Facciones" / f"{nombre}.md"
    if destino.exists():
        abort(409, f"ya hay una nota «{nombre}» en Facciones")
    texto = PLANTILLAS["faccion"]
    if color:
        texto = texto.replace("tipo: facción\n", f'tipo: facción\ncolor: "{color}"\n', 1)
    escribir(destino, texto)
    if d.get("miembro"):
        try:
            R.poner_faccion(_nota(str(d["miembro"])), nombre)
        except R.NotaInvalida as e:
            abort(409, str(e))
    return jsonify({"ok": True, "ruta": rel(destino), "nombre": nombre})
