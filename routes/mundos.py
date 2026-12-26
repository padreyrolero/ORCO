"""Mundos de O.R.C.O.: listar los de la carpeta madre, cambiar de mundo y crear uno nuevo con su primer mapa en blanco.

  GET  /api/mundos           {activo, raiz, sistemas, mundos: [{id, nombre, sistema, descripcion}]}
  POST /api/mundos/activar   {id}: el Mapa, el bestiario y el sistema de juego pasan a ser los de ese mundo
  POST /api/mundos/nuevo     {nombre, sistema, descripcion, ancho, alto, millas, terreno, titulo?}: crea carpeta + mapa y lo activa
  GET  /api/mundos/campanas  las campañas del mundo activo (con sus grupos, fecha y la nota para abrirla en Campaña)
  POST /api/mundos/campanas/nueva  {nombre, grupo?, descripcion?}: campaña nueva en el mundo, con un grupo propio en su mapa
  GET  /api/mundos/bestiario-foundry.json  el bestiario del mundo activo (sus .md) en el JSON que importa la macro de Foundry
  GET  /api/mundos/ajustes?id=       nombre, descripción, género, sistema y herramientas de la Mesa del mundo
  POST /api/mundos/ajustes           {id, nombre?, descripcion?, genero?, herramientas?}: los guarda en la cabecera de MUNDO.md
  GET  /api/mundos/tablas?id=        las tablas aleatorias del mundo (y los tipos y géneros del generador)
  GET  /api/mundos/tablas/<slug>?id= una tabla con sus entradas
  POST /api/mundos/tablas/guardar    {id, slug?, nombre, dado, tipo?, genero?, entradas: [texto]}: crea o rehace una tabla
  POST /api/mundos/tablas/borrar     {id, slug}: la nota pasa a la papelera de la carpeta de trabajo
  POST /api/mundos/tablas/proponer   {tipo, genero, n, tema?, ia?}: borrador de entradas (plantillas o IA)
  GET  /mundos               la pantalla de inicio (elegir o crear un mundo)
El mundo activo es uno solo para todos los dispositivos conectados (Mesa, Mapa, pantalla de jugadores).
"""
import json
import time
from pathlib import Path

from flask import Blueprint, Response, abort, current_app, jsonify, redirect, render_template, request, send_file

from database.services.system_state_service import get_active_system_id, set_active_system_id
from systems import bestiario, cargador
from systems.registry import get_system
from utils import carpeta_trabajo, generador_tablas, mundo_datos
from modulos.hexmapa import mundos, servidor as hexmapa

bp = Blueprint("mundos", __name__, url_prefix="/api/mundos")
pagina = Blueprint("mundos_pagina", __name__)
_mapas_cache: dict = {}                              # fichero → (mtime, nº de mapas raíz)


def _n_mapas(datos) -> int:
    if datos is None:                                # el mapa es opcional
        return 0
    try:
        mtime = datos.stat().st_mtime
        if _mapas_cache.get(datos, (None,))[0] != mtime:
            raiz = [m for m in json.loads(datos.read_text(encoding="utf-8")).get("mapas", []) if not m.get("padre")]
            _mapas_cache[datos] = (mtime, len(raiz))
        return _mapas_cache[datos][1]
    except (OSError, ValueError):
        return 0


def _vista(m: dict) -> dict:
    return {"id": m["id"], "nombre": m["nombre"], "sistema": m["sistema"], "sistema_nombre": mundos.nombre_sistema(m, hexmapa.PARTIDAS),
            "descripcion": m["descripcion"], "mapas": _n_mapas(m["datos"]), "campanas": len(mundos.campanas_de(hexmapa.PARTIDAS, m)),
            "modificado": m["datos"].stat().st_mtime if m["datos"] and m["datos"].exists() else m["ruta"].stat().st_mtime,
            "sin_mapa": m["datos"] is None}


def _activar(m: dict) -> None:
    hexmapa.usar_mundo(m)
    mundos.fijar_activo(m["id"])
    set_active_system_id(m["sistema"])               # la Mesa pasa al sistema del mundo


@bp.get("")
def listar():
    return jsonify({"activo": hexmapa.MUNDO["id"] if hexmapa.MUNDO else None, "raiz": str(hexmapa.PARTIDAS), "puede_abrir": _en_este_ordenador(),
                    "sistemas": mundos.sistemas(hexmapa.PARTIDAS), "biblioteca": cargador.entradas_biblioteca(hexmapa.PARTIDAS), "terrenos": hexmapa.TERRENOS, "avisos": mundos.avisos(hexmapa.PARTIDAS), "mundos": [_vista(m) for m in mundos.listar(hexmapa.PARTIDAS)]})


@bp.get("/bestiario-foundry.json")
def bestiario_foundry():
    m = hexmapa.MUNDO
    sistema = get_system(get_active_system_id())
    carpeta = sistema.get("world_dirs", {}).get("criatura")
    if not m or not carpeta:
        return jsonify({"error": "no hay ningún mundo activo"}), 404
    datos = json.dumps(bestiario.exportar(carpeta, sistema["sheets"]["criatura"]), ensure_ascii=False, indent=2)
    return Response(datos, mimetype="application/json",
                    headers={"Content-Disposition": "attachment; filename=bestiario_es.json"})


@bp.post("/activar")
def activar():
    m = mundos.buscar_mundo(hexmapa.PARTIDAS, str((request.get_json(silent=True) or {}).get("id", "")))
    if not m:
        return jsonify({"error": "ese mundo no existe"}), 404
    _activar(m)
    return jsonify({"ok": True, "activo": m["id"]})


def _solo_local():
    """Borrar y mirar dentro de las carpetas no se ofrece a quien entra desde internet por Funnel (los jugadores)."""
    if "Tailscale-Funnel-Request" in request.headers:
        abort(403)


def _mundo_o_404(id_):
    m = mundos.buscar_mundo(hexmapa.PARTIDAS, str(id_ or ""))
    if not m:
        abort(404)
    return m


def _en_este_ordenador() -> bool:
    """¿La petición viene del propio ordenador del servidor, sin proxy de por medio? (solo entonces tiene sentido abrir su explorador de archivos)"""
    if request.remote_addr not in ("127.0.0.1", "::1"):
        return False
    return not any(h.lower().startswith("tailscale-") or h.lower() in ("x-forwarded-for", "forwarded") for h in request.headers.keys())


@bp.get("/carpeta/explorar")
def carpeta_explorar():
    """Explorador de carpetas del servidor para elegir la carpeta de trabajo. Solo desde la red local o Tailscale."""
    _solo_local()
    try:
        return jsonify(carpeta_trabajo.subcarpetas(request.args.get("ruta") or hexmapa.PARTIDAS))
    except (ValueError, OSError) as e:
        return jsonify({"error": str(e)}), 400


@bp.post("/carpeta/crear")
def carpeta_crear():
    _solo_local()
    d = request.get_json(silent=True) or {}
    try:
        nueva = carpeta_trabajo.crear(d.get("ruta"), d.get("nombre"))
    except (ValueError, OSError) as e:
        return jsonify({"error": str(e)}), 400
    return jsonify({"ok": True, "ruta": str(nueva)}), 201


@bp.post("/carpeta/elegir")
def carpeta_elegir():
    """Cambia la carpeta de trabajo y la recuerda para los próximos arranques."""
    _solo_local()
    try:
        ruta = carpeta_trabajo.comprobar((request.get_json(silent=True) or {}).get("ruta"))
    except (ValueError, OSError) as e:
        return jsonify({"error": str(e)}), 400
    hexmapa.usar_carpeta(ruta)
    current_app.config["ORCO_CAMPANAS"] = str(ruta)
    carpeta_trabajo.guardar(ruta)
    siguiente = mundos.activo(ruta)
    if siguiente:
        _activar(siguiente)
    else:
        hexmapa.usar_mundo(None)
    return jsonify({"ok": True, "raiz": str(ruta), "mundos": len(mundos.listar(ruta))})


@bp.post("/carpeta/abrir")
def carpeta_abrir():
    """Abre la carpeta de trabajo (o la de un mundo) en el explorador de archivos del ordenador: solo si el servidor es el propio ordenador."""
    _solo_local()
    if not _en_este_ordenador():
        return jsonify({"error": "esto solo funciona abriendo O.R.C.O. en el propio ordenador donde está instalado"}), 403
    id_ = (request.get_json(silent=True) or {}).get("id")
    destino = Path(_mundo_o_404(id_)["ruta"]) if id_ else Path(hexmapa.PARTIDAS)
    try:
        carpeta_trabajo.abrir_en_sistema(destino)
    except OSError as e:
        return jsonify({"error": f"no se pudo abrir el explorador de archivos: {e}"}), 500
    return jsonify({"ok": True})


@bp.get("/explorar")
def explorar():
    _solo_local()
    m = _mundo_o_404(request.args.get("id"))
    try:
        return jsonify({"mundo": m["nombre"], "carpeta": str(m["ruta"]), "puede_abrir": _en_este_ordenador(), **mundos.explorar(m, request.args.get("ruta", ""))})
    except (ValueError, OSError) as e:
        return jsonify({"error": str(e)}), 400


@bp.get("/archivo")
def archivo():
    _solo_local()
    m = _mundo_o_404(request.args.get("id"))
    try:
        return jsonify(mundos.leer_texto(m, request.args.get("ruta", "")))
    except (ValueError, OSError) as e:
        return jsonify({"error": str(e)}), 400


@bp.get("/borrado")
def borrado():
    """Lo que se llevaría borrar el mundo: para enseñarlo en el aviso antes de confirmar."""
    _solo_local()
    m = _mundo_o_404(request.args.get("id"))
    return jsonify({"nombre": m["nombre"], "activo": bool(hexmapa.MUNDO and hexmapa.MUNDO["id"] == m["id"]),
                    **mundos.resumen(hexmapa.PARTIDAS, m)})


@bp.get("/exportar")
def exportar():
    """Descarga el mundo como .zip (con ?grimorio=1, también el grimorio de su sistema, en _Grimorio/<id>/)."""
    _solo_local()
    import tempfile
    from utils import grimorio as _g
    m = _mundo_o_404(request.args.get("id"))
    sid = (mundos._sistema_yaml(m).get("id") or m.get("sistema") or "")
    g = _g.carpeta(hexmapa.PARTIDAS, sid) if request.args.get("grimorio") == "1" and _g.rutas(hexmapa.PARTIDAS, sid) else None
    tmp = Path(tempfile.mkstemp(suffix=".zip", prefix="orco-mundo-")[1])
    try:
        mundos.exportar(m, tmp, g)
    except OSError as e:
        tmp.unlink(missing_ok=True)
        return jsonify({"error": f"no se pudo crear el .zip: {e}"}), 500
    nombre = f"{m['ruta'].name}{' (con grimorio)' if g else ''} - {time.strftime('%Y-%m-%d')}.zip"
    r = send_file(tmp, as_attachment=True, download_name=nombre, mimetype="application/zip")
    r.call_on_close(lambda: tmp.unlink(missing_ok=True))
    return r


@bp.post("/importar")
def importar():
    """Mete en la carpeta de trabajo un mundo desde un .zip (el de «Descargar el mundo»). No pisa nada: si el nombre existe, «(2)»."""
    _solo_local()
    import tempfile
    from utils import grimorio as _g
    f = request.files.get("fichero")
    if not f or not (f.filename or "").lower().endswith(".zip"):
        return jsonify({"error": "elige un fichero .zip"}), 400
    tmp = Path(tempfile.mkstemp(suffix=".zip", prefix="orco-importar-")[1])
    try:
        f.save(tmp)
        r = mundos.importar(hexmapa.PARTIDAS, tmp, _g.base(hexmapa.PARTIDAS))
    except Exception as e:                                       # zip roto, ruta peligrosa, no es un mundo…
        return jsonify({"error": f"no se pudo importar: {e}"}), 400
    finally:
        tmp.unlink(missing_ok=True)
    return jsonify({"ok": True, **r})


@bp.post("/borrar")
def borrar():
    """Quita un mundo: hay que escribir su nombre. La carpeta no se destruye: pasa a .trash dentro de la carpeta de trabajo."""
    _solo_local()
    d = request.get_json(silent=True) or {}
    m = _mundo_o_404(d.get("id"))
    if str(d.get("confirmar", "")).strip() != m["nombre"]:
        return jsonify({"error": "hay que escribir el nombre del mundo para confirmar"}), 400
    era_activo = bool(hexmapa.MUNDO and hexmapa.MUNDO["id"] == m["id"])
    try:
        destino = mundos.borrar(hexmapa.PARTIDAS, m)
    except (ValueError, OSError) as e:
        return jsonify({"error": f"no se pudo mover la carpeta: {e}"}), 500
    if era_activo:
        siguiente = mundos.activo(hexmapa.PARTIDAS)
        if siguiente:
            _activar(siguiente)
        else:
            hexmapa.usar_mundo(None)
    return jsonify({"ok": True, "guardado_en": str(destino), "activo": hexmapa.MUNDO["id"] if hexmapa.MUNDO else None})


@bp.post("/adoptar")
def adoptar():
    """Convierte en mundo una carpeta que lo parecía pero no tenía MUNDO.md (ver mundos.avisos)."""
    d = request.get_json(silent=True) or {}
    try:
        m = mundos.adoptar(hexmapa.PARTIDAS, str(d.get("id", "")), str(d.get("sistema") or mundos.SISTEMA_DEFECTO))
    except (ValueError, OSError) as e:
        return jsonify({"error": str(e)}), 400
    return jsonify({"ok": True, "mundo": _vista(m)}), 201


@bp.post("/nuevo")
def nuevo():
    d = request.get_json(silent=True) or {}
    sistema, origen = str(d.get("sistema") or mundos.SISTEMA_DEFECTO), None
    disenar = sistema.startswith("nuevo:")             # «Diseñar uno nuevo» a partir de esa base: copia con su nombre y al editor
    if disenar:
        sistema = sistema[len("nuevo:"):]
    if ":" in sistema:                                  # un sistema concreto de la biblioteca («serie:AD&D 2e», «tuya:Mi sistema»)
        origen = cargador.carpeta_de(sistema, hexmapa.PARTIDAS)
        if origen is None:
            return jsonify({"error": "ese sistema no está en la biblioteca"}), 400
        sistema = cargador.leer(origen)["id"]
    try:
        m = hexmapa.crear_mundo(str(d.get("nombre", "")), sistema, str(d.get("descripcion", "")),
                                {"ancho": d.get("ancho", 60), "alto": d.get("alto", 40), "millas": d.get("millas", 12),
                                 "terreno": d.get("terreno", "grassland"), "titulo": str(d.get("titulo", "")), "borde": bool(d.get("borde")),
                                 "niebla": bool(d.get("niebla"))}, origen)
    except (ValueError, KeyError, TypeError) as e:
        return jsonify({"error": str(e)}), 400
    if disenar:
        cargador.poner_nombre(m["ruta"] / cargador.CARPETA_MUNDO, f"Sistema de {m['nombre']}")
    _activar(m)
    return jsonify({"ok": True, "activo": m["id"], "mundo": _vista(m), "abrir": "/sistema" if disenar else "/mapa/"}), 201


@bp.get("/ajustes")
def ajustes():
    m = _mundo_o_404(request.args.get("id"))
    from utils import generador_tablas as gt
    return jsonify({**mundos.ajustes(hexmapa.PARTIDAS, m), "generos": list(gt.GENEROS.items()),
                    "activo": bool(hexmapa.MUNDO and hexmapa.MUNDO["id"] == m["id"])})


@bp.post("/ajustes")
def ajustes_guardar():
    _solo_local()
    d = request.get_json(silent=True) or {}
    m = _mundo_o_404(d.get("id"))
    herr = d.get("herramientas")
    if herr is not None and not isinstance(herr, dict):
        return jsonify({"error": "herramientas tiene que ser un objeto"}), 400
    try:
        mundos.guardar_ajustes(m, d.get("nombre"), d.get("descripcion"), d.get("genero"), herr)
    except (ValueError, OSError) as e:
        return jsonify({"error": str(e)}), 400
    nuevo = mundos.buscar_mundo(hexmapa.PARTIDAS, m["id"])
    if hexmapa.MUNDO and hexmapa.MUNDO["id"] == m["id"] and nuevo:      # el activo: que la barra y la Mesa vean el nombre nuevo
        hexmapa.MUNDO["nombre"], hexmapa.MUNDO["descripcion"] = nuevo["nombre"], nuevo["descripcion"]
    return jsonify({"ok": True, **mundos.ajustes(hexmapa.PARTIDAS, nuevo or m)})


def _ia_disponible() -> bool:
    return "api_assistant" in current_app.blueprints


@bp.get("/tablas")
def tablas():
    m = _mundo_o_404(request.args.get("id")) if request.args.get("id") else hexmapa.MUNDO   # sin id: el mundo activo (la Mesa)
    if not m:
        return jsonify({"error": "no hay ningún mundo activo"}), 404
    return jsonify({"mundo": m["nombre"], "genero": mundos._frontmatter(m["ruta"] / "MUNDO.md").get("genero") or "",
                    "tablas": mundo_datos.tablas_de(m["ruta"]), "tipos": list(generador_tablas.TIPOS.items()), "generos": list(generador_tablas.GENEROS.items()),
                    "dados": mundo_datos.DADOS, "ia": _ia_disponible()})


@bp.get("/tablas/<slug>")
def tabla(slug):
    m = _mundo_o_404(request.args.get("id"))
    hallada = mundo_datos.tabla_de(m["ruta"], slug)
    if not hallada:
        return jsonify({"error": "esa tabla no existe"}), 404
    ruta, post, _, filas = hallada
    info = next((t for t in mundo_datos.tablas_de(m["ruta"]) if t["slug"] == slug), {})
    return jsonify({**info, "entradas": [{"texto": e["texto"], "usado": e["usado"]} for e in filas]})


@bp.post("/tablas/guardar")
def tabla_guardar():
    _solo_local()
    d = request.get_json(silent=True) or {}
    m = _mundo_o_404(d.get("id"))
    nombre = str(d.get("nombre") or "").strip()
    if not nombre:
        return jsonify({"error": "la tabla necesita un nombre"}), 400
    try:
        dado = int(d.get("dado") or 30)
    except (TypeError, ValueError):
        return jsonify({"error": "el dado tiene que ser un número"}), 400
    entradas = d.get("entradas") or []
    if not isinstance(entradas, list):
        return jsonify({"error": "entradas tiene que ser una lista"}), 400
    with mundo_datos.CERROJO:
        slug = mundo_datos.guardar_tabla(m["ruta"], d.get("slug") or None, nombre, dado, [str(t) for t in entradas][:500],
                                         str(d.get("tipo") or ""), str(d.get("genero") or ""))
    return jsonify({"ok": True, "slug": slug})


@bp.post("/tablas/borrar")
def tabla_borrar():
    _solo_local()
    d = request.get_json(silent=True) or {}
    m = _mundo_o_404(d.get("id"))
    with mundo_datos.CERROJO:
        if not mundo_datos.borrar_tabla(m["ruta"], str(d.get("slug") or ""), hexmapa.PARTIDAS / mundos.PAPELERA):
            return jsonify({"error": "esa tabla no existe"}), 404
    return jsonify({"ok": True})


@bp.post("/tablas/proponer")
def tabla_proponer():
    _solo_local()
    d = request.get_json(silent=True) or {}
    tipo = str(d.get("tipo") or "rumores")
    if tipo not in generador_tablas.TIPOS:
        return jsonify({"error": "tipo de tabla desconocido"}), 400
    return jsonify(generador_tablas.proponer(tipo, str(d.get("genero") or "fantasia"), d.get("n") or 20, str(d.get("tema") or ""),
                                             usar_ia=bool(d.get("ia")) and _ia_disponible()))


def _campanas() -> list[dict]:
    """Las campañas del mundo activo, con los grupos que juegan en cada una (nombre y color) y la nota para abrirla en Campaña."""
    base = hexmapa.MUNDO["ruta"]
    grupos = {g["id"]: g for g in ((hexmapa.estado["datos"] or {}).get("grupos") or [])}
    salida = []
    for c in hexmapa.campanas():
        absoluta = hexmapa.PARTIDAS / c["ruta"]
        salida.append({"ruta": c["ruta"], "nombre": c["nombre"], "dia": c["dia"], "mes": c["mes"], "clima": c["clima"],
                       "nota": absoluta.relative_to(base).as_posix() if base in absoluta.parents else None,
                       "grupos": [{"id": g, "nombre": grupos.get(g, {}).get("nombre", g), "color": grupos.get(g, {}).get("color", "#888")}
                                  for g in c["grupos"]]})
    return salida


@bp.get("/campanas")
def campanas():
    if not hexmapa.MUNDO:
        return jsonify({"error": "no hay ningún mundo activo"}), 409
    return jsonify({"mundo": hexmapa.MUNDO["nombre"], "campanas": _campanas()})


@bp.post("/campanas/nueva")
def campana_nueva():
    d = request.get_json(silent=True) or {}
    try:
        hexmapa.crear_campana(str(d.get("nombre", "")), str(d.get("grupo", "")), str(d.get("descripcion", "")))
    except (ValueError, KeyError, TypeError) as e:
        return jsonify({"error": str(e)}), 400
    return jsonify({"ok": True, "campanas": _campanas()}), 201


@pagina.get("/ajustes")
def pagina_ajustes():
    """Los ajustes del mundo activo: general, sistema, herramientas, campañas, tablas, encuentros, archivos y borrar."""
    if not hexmapa.MUNDO:
        return redirect("/mundos")
    return render_template("ajustes.html", mundo=hexmapa.MUNDO)


@pagina.get("/mundos")
def pantalla():
    """La pantalla de inicio: elegir un mundo o crear uno. Es lo que sale después de la intro."""
    return render_template("mundos.html")
