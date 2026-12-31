import base64
import re
from pathlib import Path

from flask import Blueprint, abort, current_app, jsonify, redirect, render_template, request, send_file, url_for

from database.services.character_service import get_active_characters
from database.services.game_state_service import get_game_state
from database.services.system_state_service import get_active_system_id, set_active_system_id
from systems import caracteristicas, fichas
from systems.registry import get_all_systems, get_system, DEFAULT_SYSTEM
from version import VERSION
from utils.markdown_content import load_markdown_content, get_markdown_detail, parse_dg
from utils.biblioteca import get_biblioteca_url
from database.services import generator_service

bp = Blueprint("views", __name__)


def _active_system() -> dict:
    return get_system(get_active_system_id())


def _content_dir(system: dict, ctype: str) -> str | None:
    res = system["resources"]
    if ctype == "monster":
        return res["monsters"]
    if ctype == "spell":
        return res["spells"]
    if ctype == "rule":
        return res["rules"]
    if ctype == "player":
        return res.get("players")
    return None


def _ruta_ficha(system: dict, ctype: str, slug: str) -> Path | None:
    """La ruta del .md de una ficha. Las criaturas (y los PNJ que entran en combate) se buscan primero en el mundo
    activo (Bestiario/, PNJ/) y después en el grimorio del sistema. None si el tipo no vale o el nombre intenta salir."""
    if ctype == "monster":
        for tipo in ("criatura", "pnj"):
            carpeta = system.get("world_dirs", {}).get(tipo)
            ruta = fichas.ruta_de(carpeta, slug) if carpeta else None
            if ruta is not None and ruta.is_file():
                return ruta
    dir_path = _content_dir(system, ctype)
    return fichas.ruta_de(dir_path, slug) if dir_path else None


def _hoja_de(system: dict, ruta: Path) -> dict | None:
    """El esquema de ficha del mundo al que pertenece la ruta (None si es del grimorio del sistema)."""
    for tipo, carpeta in system.get("world_dirs", {}).items():
        if Path(carpeta) == ruta.parent:
            return system["sheets"][tipo]
    return None


def _criaturas(system: dict) -> list[dict]:
    return fichas.criaturas(system)


def _jugadores(system: dict) -> list[dict]:
    return fichas.jugadores(system)


def _detalle(system: dict, ctype: str, dir_path: str, slug: str):
    """(meta, html) de una ficha o un texto del grimorio: los PJ y las criaturas del mundo se leen con su esquema."""
    if ctype == "player":
        return fichas.detalle(dir_path, slug, system["sheets"]["pj"])
    if ctype == "monster":
        return fichas.criatura(system, slug)
    if fichas.ruta_de(dir_path, slug) is None:
        return None, None
    return get_markdown_detail(dir_path, slug)


def _delete_from_grimoire_index(file_type: str, slug: str):
    try:
        from utils.rag_indexer import get_chroma_client, get_collection, COLLECTION_GRIMOIRE
        client = get_chroma_client()
        col = get_collection(client, COLLECTION_GRIMOIRE)
        col.delete(where={"source": f"grimoire/{file_type}/{slug}.md"})
    except Exception as e:
        print(f"[content] Error eliminando índice de {slug}: {e}")


def _reindex_grimoire_file(file_type: str, slug: str, dir_path: str, system_id: str):
    import threading

    def _run():
        try:
            import frontmatter as fm
            from utils.rag_indexer import (
                get_chroma_client, get_collection, COLLECTION_GRIMOIRE,
                chunk_text, embed, make_id,
            )
            filepath = Path(dir_path) / f"{slug}.md"
            post = fm.load(str(filepath))
            text = post.content.strip()
            nombre = post.metadata.get("nombre") or post.metadata.get("title") or slug

            client = get_chroma_client()
            col = get_collection(client, COLLECTION_GRIMOIRE)
            col.delete(where={"source": f"grimoire/{file_type}/{slug}.md"})
            if not text:
                return

            chunks = chunk_text(text)
            ids, embeddings, documents, metadatas = [], [], [], []
            for i, chunk in enumerate(chunks):
                ids.append(make_id(f"grimoire/{file_type}/{slug}", 0, i))
                embeddings.append(embed(chunk))
                documents.append(chunk)
                metadatas.append({
                    "source": f"grimoire/{file_type}/{slug}.md",
                    "type": file_type,
                    "slug": slug,
                    "name": nombre,
                    "system": system_id,
                    "page": 0,
                    "chunk_index": i,
                })
            if ids:
                col.add(ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas)
        except Exception as e:
            print(f"[content] Error reindexando {slug}: {e}")

    threading.Thread(target=_run, daemon=True).start()


@bp.route("/")
def index():
    return redirect(url_for("mundos_pagina.pantalla"))          # la pantalla de inicio: elegir o crear un mundo


@bp.route("/intro")
def intro():
    """Vídeo de presentación al arrancar (run.sh lo abre); después continúa a la pantalla de inicio. ?forzar=1 lo muestra aunque se haya desactivado."""
    siguiente = request.args.get("siguiente", "/")
    if not siguiente.startswith("/") or siguiente.startswith("//"):
        siguiente = "/"
    return render_template("intro.html", siguiente=siguiente)


@bp.route("/select-system")
def select_system():
    return render_template("select_system.html", systems=get_all_systems())


@bp.route("/select-system", methods=["POST"])
def set_system():
    system_id = request.form.get("system_id", DEFAULT_SYSTEM)
    set_active_system_id(system_id)
    return redirect(url_for("views.master"))


@bp.route("/change-system")
def change_system():
    return redirect(url_for("views.select_system"))


@bp.route("/master")
def master():
    system = _active_system()
    res = system["resources"]

    characters_data = get_active_characters()
    game_state = get_game_state()

    monsters = _criaturas(system)
    if system["id"] in ADND2E_FAMILY:
        for m in monsters:
            m["dg_num"] = parse_dg(m.get("dg"))
    spells = load_markdown_content(res["spells"])
    rules = load_markdown_content(res["rules"])
    players = _jugadores(system)

    return render_template(
        "master.html",
        system=system,
        characters=characters_data,
        current_turn=game_state.current_turn,
        grimorio_monsters=monsters,
        grimorio_spells=spells,
        grimorio_rules=rules,
        grimorio_players=players,
        caracteristicas=caracteristicas.para_navegador(system),
        version=VERSION,
        biblioteca_url=get_biblioteca_url(),
    )


@bp.route("/reproductor")
def reproductor():
    """El reproductor de música: una ventana propia para que la música de la Mesa siga sonando al cambiar de pantalla."""
    return render_template("reproductor.html")


@bp.route("/player")
def player():
    system = _active_system()
    return render_template("player.html", system=system)


@bp.route("/player/screen")
def player_screen():
    system = _active_system()
    return render_template("player.html", system=system, fullscreen=True)


# ── Tablet views ─────────────────────────────────────────────────────────────

@bp.route("/view")
def tablet_dashboard():
    system = _active_system()
    host = request.host  # ip:puerto
    return render_template("views/tablet_dashboard.html", system=system, host=host)


@bp.route("/view/initiative")
def tablet_initiative():
    system = _active_system()
    return render_template("views/initiative_tablet.html", system=system)


@bp.route("/view/ficha")
def tablet_ficha():
    """Ficha de personaje para el móvil (se abre por Tailscale): vida, dados, chat y orden de turnos."""
    system = _active_system()
    return render_template("views/ficha_tablet.html", system=system)


@bp.route("/view/turnos")
def tablet_turnos():
    """Nombre antiguo de la ficha: redirige conservando ?gm=1 o ?demo=1."""
    qs = request.query_string.decode()
    return redirect("/view/ficha" + ("?" + qs if qs else ""))


@bp.route("/view/rules")
def tablet_rules():
    system = _active_system()
    res = system["resources"]
    monsters = _criaturas(system)
    if system["id"] in ADND2E_FAMILY:
        for m in monsters:
            m["dg_num"] = parse_dg(m.get("dg"))
    spells   = load_markdown_content(res["spells"])
    rules    = load_markdown_content(res["rules"])
    return render_template(
        "views/rules_tablet.html",
        system=system,
        grimorio_monsters=monsters,
        grimorio_spells=spells,
        grimorio_rules=rules,
    )


@bp.route("/view/whiteboard")
def tablet_whiteboard():
    system = _active_system()
    return render_template("views/whiteboard_tablet.html", system=system)


@bp.route("/view/audio")
def tablet_audio():
    system = _active_system()
    return render_template("views/audio_tablet.html", system=system)


@bp.route("/view/pnjs")
def tablet_pnjs():
    system = _active_system()
    return render_template("views/pnjs_tablet.html", system=system)


def _tablas_mundo() -> list[dict]:
    from utils import mundo_datos
    try:
        return mundo_datos.tablas_de(mundo_datos.carpeta())
    except mundo_datos.SinMundo:
        return []


@bp.route("/content/<ctype>/<slug>")
def get_content_detail(ctype, slug):
    system = _active_system()
    if ctype == "tabla":                               # tabla aleatoria del mundo (Tablas/), sin regla en el grimorio
        info = next((t for t in _tablas_mundo() if t["slug"] == slug), None)
        if not info:
            return '<div class="error">No encontrada</div>', 404
        metadata = {"nombre": info["nombre"], "dado": info["dado"], "category": "Tabla del mundo"}
        return render_template("generator_detail.html", metadata=metadata, entries=generator_service.list_entries(slug), slug=slug)
    dir_path = _content_dir(system, ctype)
    if not dir_path:
        return '<div class="error">Tipo no válido</div>', 400

    metadata, html = _detalle(system, ctype, dir_path, slug)
    if not metadata:
        return '<div class="error">No encontrado</div>', 404

    # Caso especial: "Clima" es un único punto de entrada con selector de
    # entorno; por debajo tira sobre una de varias GeneratorTable distintas
    # (una por zona), elegidas en el cliente vía JS, no server-side.
    # AD&D2e base conserva sus slugs originales (contenido ya escrito para
    # Corona de Sal); el resto de ajustes de la misma familia de reglas
    # tienen sus propias tablas independientes y vacías, con slug por sistema.
    if ctype == "rule" and slug == "generador_clima":
        if system["id"] == "adnd2e":
            zonas = [
                ("generador_clima_desierto", "Desierto de Sal"),
                ("generador_clima_costa", "Costa"),
                ("generador_clima_bosque", "Bosque"),
                ("generador_clima_cordillera", "Cordillera de Hierro"),
                ("generador_clima_llanuras", "Llanuras Fronterizas"),
            ]
        else:
            zonas = [
                (f"generador_clima_{system['id']}_desierto", "Desierto"),
                (f"generador_clima_{system['id']}_costa", "Costa"),
                (f"generador_clima_{system['id']}_bosque", "Bosque"),
                (f"generador_clima_{system['id']}_cordillera", "Cordillera / Montañas"),
                (f"generador_clima_{system['id']}_llanuras", "Llanuras"),
            ]
        return render_template("generator_clima_detail.html", metadata=metadata, zonas=zonas)

    # Los "rule" con category: Generador se editan/tiran como listas: viven en Tablas/ del mundo activo (la primera
    # vez se copia ahí la tabla de la regla).
    if ctype == "rule" and metadata.get("category") == "Generador":
        entries = generator_service.list_entries(slug, rules_dir=dir_path)
        return render_template("generator_detail.html", metadata=metadata, entries=entries, slug=slug)

    resumen = None
    if ctype == "player" and system["sheets"].get("pj"):          # PJ: resumen de la ficha con los modificadores, como en el móvil
        from utils.sheet_summary import summarize
        resumen = summarize(system["id"], metadata, False, hoja=system["sheets"]["pj"],
                            cars=caracteristicas.para_resumen(system))["sections"]
    return render_template("content_detail.html", metadata=metadata, contenido=html, type=ctype, resumen=resumen, slug=slug)


ADND2E_FAMILY = {"adnd2e"}

# Claves que la ficha imprimible ya coloca en su diseño (el de AD&D): el resto de campos del sistema salen en «Otros datos»
_CLAVES_DISENO = set("""nombre title slug portrait_path raza clase nivel alineamiento jugador campaña deidad altura peso edad
    pais_origen sexo categoria_social rango_nacimiento pelo ojos aspecto honor honor_base ajuste_reaccion familia feudo_patron
    raza_clan status num_hermanos st_muerte st_varita st_petrificacion st_aliento st_conjuros mov_indice_base mov_ligero
    mov_moderado mov_fuerte mov_severo armas_combate ataques_especiales municion habilidades_especiales pericias pericias_armas
    idiomas notas equipo prov_agua_vino prov_raciones prov_comida tesoro_monedas tesoro_gemas tesoro_otros servidores
    conjuros armadura_ladron""".split())
# Papeles que van en el recuadro «Combate», en este orden (con lo que ponía antes la ficha de AD&D si el sistema no los marca)
_COMBATE = [("vida_max", "hp_max", "PG Máx"), ("defensa", "ca", "CA"), ("ataque", "thac0", "GAC0"), ("iniciativa", None, "Iniciativa"),
            ("px", "experiencia", "PX")]


def _para_imprimir(system: dict, metadata: dict) -> dict:
    """Lo que la ficha imprimible saca del sistema y no de claves fijas: características (con su modificador), el recuadro de
    combate por papeles y los campos que el diseño no coloca (agrupados), para que cualquier sistema salga entero."""
    from systems.caracteristicas import modificador, para_resumen
    hoja = system["sheets"]["pj"]
    campos = {f["key"]: f for f in hoja.get("fields", [])}
    cars = para_resumen(system)
    lista = [c for k, c in cars.items() if k != "_tablas"]
    if lista:
        atributos = []
        for c in lista:
            m = modificador(c, metadata.get(c["key"]), cars.get("_tablas"))
            atributos.append({"etiqueta": c.get("short") or c.get("label") or c["key"], "clave": c["key"], "valor": metadata.get(c["key"]),
                              "mod": None if m is None else ("+" if m > 0 else "−" if m < 0 else "±") + str(abs(m))})
    else:                                                        # sistema sin características declaradas: las seis de siempre
        atributos = [{"etiqueta": k.upper(), "clave": k, "valor": metadata.get(k), "mod": None} for k in ("fue", "des", "con", "int", "sab", "car")
                     if k in campos or k in metadata]
    roles = hoja.get("roles", {})
    combate, usadas = [], {c["clave"] for c in atributos}
    for papel, antigua, etiqueta in _COMBATE:
        clave = roles.get(papel) or (antigua if antigua and antigua in campos else None)
        if not clave:
            continue
        usadas.add(clave)
        combate.append({"etiqueta": campos.get(clave, {}).get("label") or etiqueta, "valor": metadata.get(clave)})
    otros, tablas, textos = {}, [], []
    for f in hoja.get("fields", []):
        k = f["key"]
        if k in _CLAVES_DISENO or k in usadas:
            continue
        if f.get("type") == "table":
            tablas.append(f)
        elif f.get("type") == "textarea":
            textos.append({"etiqueta": f.get("label") or k, "valor": metadata.get(k)})
        elif str(f.get("group") or "").strip().lower() == "combate":   # su grupo ya tiene recuadro: van con los papeles
            combate.append({"etiqueta": f.get("label") or k, "valor": metadata.get(k)})
        else:
            otros.setdefault(f.get("group") or "Otros datos", []).append({"etiqueta": f.get("label") or k, "valor": metadata.get(k)})
    return {"atributos": atributos, "combate": combate, "otros": otros, "tablas_extra": tablas, "textos_extra": textos}


@bp.route("/sheet/player/<slug>")
def player_sheet(slug):
    """Ficha de personaje independiente, pensada para imprimir — sin el resto de la interfaz del máster."""
    system = _active_system()
    players_dir = system["resources"].get("players")
    if not players_dir:
        return '<div class="error">Este sistema no tiene jugadores</div>', 400

    metadata, html = fichas.detalle(players_dir, slug, system["sheets"]["pj"])
    if not metadata:
        return '<div class="error">Ficha no encontrada</div>', 404

    derivados = None
    derivados_labels = None
    pericias_ladron = None
    pericias_ladron_labels = None
    habilidades_raza = None
    habilidades_clase = None
    if system["id"] in ADND2E_FAMILY:
        from systems import reglas_adnd2e                      # de las tablas de referencia del sistema
        r = reglas_adnd2e.datos(system)
        FUE_DERIVADOS, DES_DERIVADOS, CON_DERIVADOS = r.FUE_DERIVADOS, r.DES_DERIVADOS, r.CON_DERIVADOS
        INT_DERIVADOS, SAB_DERIVADOS, CAR_DERIVADOS = r.INT_DERIVADOS, r.SAB_DERIVADOS, r.CAR_DERIVADOS
        derivados_caracteristica, DERIVADOS_LABELS = r.derivados_caracteristica, r.DERIVADOS_LABELS
        calcular_pericias_ladron, PERICIAS_LADRON_LABELS = r.calcular_pericias_ladron, r.PERICIAS_LADRON_LABELS
        RAZAS_ADND2E, HABILIDADES_CLASE = r.RAZAS_ADND2E, r.HABILIDADES_CLASE
        derivados = {
            "fue": derivados_caracteristica(FUE_DERIVADOS, metadata.get("fue")),
            "des": derivados_caracteristica(DES_DERIVADOS, metadata.get("des")),
            "con": derivados_caracteristica(CON_DERIVADOS, metadata.get("con")),
            "int": derivados_caracteristica(INT_DERIVADOS, metadata.get("int")),
            "sab": derivados_caracteristica(SAB_DERIVADOS, metadata.get("sab")),
            "car": derivados_caracteristica(CAR_DERIVADOS, metadata.get("car")),
        }
        derivados_labels = DERIVADOS_LABELS

        if metadata.get("clase") == "Ladrón":
            pericias_ladron = calcular_pericias_ladron(
                metadata.get("raza"), metadata.get("des"), metadata.get("armadura_ladron"))
            pericias_ladron_labels = PERICIAS_LADRON_LABELS

        habilidades_raza = RAZAS_ADND2E.get(metadata.get("raza") or "", {}).get("habilidades") or None
        habilidades_clase = HABILIDADES_CLASE.get(metadata.get("clase") or "") or None

    conjuros_detalle = []
    conjuros_no_encontrados = []
    conjuros_raw = metadata.get("conjuros") if isinstance(metadata, dict) else None
    if conjuros_raw:
        spells_dir = system["resources"].get("spells")
        if spells_dir:
            import unicodedata

            def _norm(s: str) -> str:
                # NFC: dos ficheros/orígenes distintos pueden codificar "á"
                # como un único carácter o como "a" + acento combinante —
                # visualmente idénticos pero distintos en bytes sin normalizar.
                return unicodedata.normalize("NFC", s.strip().lower())

            nombres = [n.strip() for n in re.split(r"[,\n]", conjuros_raw) if n.strip()]
            catalogo = load_markdown_content(spells_dir)
            slug_por_nombre = {_norm(s.get("nombre") or ""): s["slug"] for s in catalogo}
            for nombre in nombres:
                slug_conjuro = slug_por_nombre.get(_norm(nombre))
                if not slug_conjuro:
                    conjuros_no_encontrados.append(nombre)
                    continue
                meta_conjuro, html_conjuro = get_markdown_detail(spells_dir, slug_conjuro)
                if meta_conjuro:
                    conjuros_detalle.append({"nombre": meta_conjuro.get("nombre", nombre), "html": html_conjuro})
                else:
                    conjuros_no_encontrados.append(nombre)

    return render_template(
        "player_sheet.html", metadata=metadata, contenido=html, system=system, slug=slug, **_para_imprimir(system, metadata),
        derivados=derivados, derivados_labels=derivados_labels,
        pericias_ladron=pericias_ladron, pericias_ladron_labels=pericias_ladron_labels,
        habilidades_raza=habilidades_raza, habilidades_clase=habilidades_clase,
        conjuros_detalle=conjuros_detalle, conjuros_no_encontrados=conjuros_no_encontrados,
    )


@bp.route("/api/content/<ctype>/<slug>", methods=["GET"])
def get_content_raw(ctype, slug):
    """Devuelve el markdown crudo (frontmatter + cuerpo) para editar."""
    system = _active_system()
    dir_path = _content_dir(system, ctype)
    if not dir_path:
        return jsonify({"error": "Tipo no válido"}), 400

    filepath = _ruta_ficha(system, ctype, slug)
    if filepath is None or not filepath.exists():
        return jsonify({"error": "No encontrado"}), 404

    return jsonify({"content": filepath.read_text(encoding="utf-8"), "slug": slug})


@bp.route("/api/content/<ctype>/<slug>", methods=["PUT"])
def update_content(ctype, slug):
    """Sobrescribe una ficha existente con contenido markdown editado."""
    system = _active_system()
    dir_path = _content_dir(system, ctype)
    if not dir_path:
        return jsonify({"error": "Tipo no válido"}), 400

    filepath = _ruta_ficha(system, ctype, slug)
    if filepath is None or not filepath.exists():
        return jsonify({"error": "No encontrado"}), 404
    dir_path = str(filepath.parent)

    data = request.get_json(silent=True) or {}
    content = (data.get("content") or "").strip()
    if not content:
        return jsonify({"error": "content requerido"}), 400

    try:
        import frontmatter as _fm
        _fm.loads(content)
    except Exception as e:
        return jsonify({"error": f"YAML inválido en el frontmatter: {e}"}), 400

    filepath.write_text(content, encoding="utf-8")
    _reindex_grimoire_file(ctype, slug, dir_path, system["id"])

    import frontmatter as _fm2
    metadata = dict(_fm2.loads(content).metadata or {})
    return jsonify({"ok": True, "slug": slug, "metadata": metadata})


# Campos básicos de combate editables desde el formulario rápido de PNJ —
# el resto del frontmatter (movimiento, px, alineamiento, tamaño,
# portrait_path, pnj_campana...) se conserva tal cual, sin tocarlo.
_PNJ_CAMPOS_BASICOS = ["nombre", "ca", "dg", "pg_medio", "thac0", "ataques", "daño"]


def _campos_rapidos(system: dict, filepath: Path) -> list[tuple[str, str]]:
    """(clave, etiqueta) del editor rápido. Con una ficha del mundo, sus campos de combate según su esquema (en un PNJ,
    nivel y PG; en una criatura, DG y PG medios); en el grimorio, los de siempre."""
    hoja = _hoja_de(system, filepath)
    if hoja is None:
        return [(k, k) for k in _PNJ_CAMPOS_BASICOS]
    etiquetas = {f["key"]: f.get("label") or f["key"] for f in hoja.get("fields", []) if f.get("type") != "table"}
    roles = hoja.get("roles") or {}
    claves = ["nombre", roles.get("defensa"), roles.get("nivel"), roles.get("vida_max"), roles.get("ataque"), "ataques", "daño"]
    vistas, salida = set(), []
    for k in claves:
        if k and k in etiquetas and k not in vistas:
            vistas.add(k)
            salida.append((k, etiquetas[k]))
    return salida


HOJA_GRIMORIO = {"spell": "conjuro", "rule": "regla"}


def _campos_grimorio(system: dict, ctype: str) -> list[dict] | None:
    """Los campos de la ficha de conjuro o de regla del sistema (para el formulario), o None si el sistema no la define."""
    hoja = system.get("sheets", {}).get(HOJA_GRIMORIO.get(ctype, ""))
    if not hoja:
        return None
    return [{"key": f["key"], "label": f.get("label") or f["key"], "type": f.get("type", "text"), "options": f.get("options") or []}
            for f in hoja.get("fields", []) if f.get("type") != "table"]


@bp.route("/api/content/<ctype>/<slug>/fields", methods=["GET"])
def get_content_fields(ctype, slug):
    """Devuelve los campos básicos de combate + el cuerpo (markdown, sin
    frontmatter) por separado, para el editor de formulario rápido de PNJ."""
    system = _active_system()
    dir_path = _content_dir(system, ctype)
    if not dir_path:
        return jsonify({"error": "Tipo no válido"}), 400

    filepath = _ruta_ficha(system, ctype, slug)
    if filepath is None or not filepath.exists():
        return jsonify({"error": "No encontrado"}), 404

    import frontmatter as _fm
    post = _fm.load(str(filepath))
    if ctype in HOJA_GRIMORIO:                                   # conjuro o regla: los campos de su ficha en el sistema
        orden = _campos_grimorio(system, ctype)
        if orden is None:
            return jsonify({"error": "este sistema no define la ficha"}), 404
        campos = {f["key"]: post.metadata.get(f["key"], "") for f in orden}
        return jsonify({"campos": campos, "orden": orden, "body": post.content, "slug": slug})
    orden = _campos_rapidos(system, filepath)
    campos = {k: post.metadata.get(k, "") for k, _ in orden}
    return jsonify({"campos": campos, "orden": [{"key": k, "label": l} for k, l in orden], "body": post.content, "slug": slug})


@bp.route("/api/content/<ctype>/<slug>/fields", methods=["PUT"])
def update_content_fields(ctype, slug):
    """Actualiza solo los campos básicos de combate + el cuerpo, conservando
    intacto el resto del frontmatter existente (portrait_path, pnj_campana,
    movimiento, px, alineamiento, tamaño...)."""
    system = _active_system()
    dir_path = _content_dir(system, ctype)
    if not dir_path:
        return jsonify({"error": "Tipo no válido"}), 400

    filepath = _ruta_ficha(system, ctype, slug)
    if filepath is None or not filepath.exists():
        return jsonify({"error": "No encontrado"}), 404
    dir_path = str(filepath.parent)

    data = request.get_json(silent=True) or {}
    campos = data.get("campos") or {}
    body = data.get("body")
    if body is None:
        return jsonify({"error": "body requerido"}), 400

    import frontmatter as _fm
    hoja = _hoja_de(system, filepath)
    grim = _campos_grimorio(system, ctype) if ctype in HOJA_GRIMORIO else None
    if grim is not None:                                         # conjuro o regla: sus campos (los vacíos se quitan), el resto se conserva
        post = _fm.load(str(filepath))
        for f in grim:
            if f["key"] not in campos:
                continue
            v = str(campos[f["key"]]).strip()
            if not v:
                post.metadata.pop(f["key"], None)
            else:
                post.metadata[f["key"]] = int(v) if f["type"] == "number" and v.lstrip("-").isdigit() else v
        if ctype == "rule" and post.metadata.get("nombre") and "title" in post.metadata:
            post.metadata["title"] = post.metadata["nombre"]
        post.content = body
        filepath.write_text(_fm.dumps(post, sort_keys=False, allow_unicode=True) + "\n", encoding="utf-8")
    elif hoja is not None:                                       # ficha del mundo: con su esquema (orden, sin vacíos, tablas)
        fichas.escribir(filepath, hoja, {k: campos[k] for k, _ in _campos_rapidos(system, filepath) if k in campos}, cuerpo=body)
        post = _fm.load(str(filepath))
    else:
        post = _fm.load(str(filepath))
        for k in _PNJ_CAMPOS_BASICOS:
            if k in campos:
                post.metadata[k] = campos[k]
        post.content = body
        filepath.write_text(_fm.dumps(post), encoding="utf-8")
    _reindex_grimoire_file(ctype, slug, dir_path, system["id"])

    return jsonify({"ok": True, "slug": slug, "metadata": dict(post.metadata)})


@bp.route("/api/content/<ctype>/<slug>", methods=["DELETE"])
def delete_content(ctype, slug):
    """Elimina una ficha por completo (fichero + índice RAG)."""
    system = _active_system()
    dir_path = _content_dir(system, ctype)
    if not dir_path:
        return jsonify({"error": "Tipo no válido"}), 400

    filepath = _ruta_ficha(system, ctype, slug)
    if filepath is None or not filepath.exists():
        return jsonify({"error": "No encontrado"}), 404

    filepath.unlink()
    _delete_from_grimoire_index(ctype, slug)

    return jsonify({"ok": True, "slug": slug})


@bp.route("/api/criaturas", methods=["POST"])
def create_criatura():
    """Crea una criatura nueva con solo su nombre: en el Bestiario/ del mundo activo o, sin mundo, en el grimorio."""
    system = _active_system()
    nombre = ((request.get_json(silent=True) or {}).get("nombre") or "").strip()
    if not nombre:
        return jsonify({"error": "Ponle un nombre a la criatura"}), 400
    carpeta = system.get("world_dirs", {}).get("criatura") or system["resources"]["monsters"]
    try:
        slug = fichas.nombre_fichero(nombre)
    except fichas.FichaInvalida as e:
        return jsonify({"error": str(e)}), 400
    ruta = fichas.ruta_de(carpeta, slug)
    if ruta is None:
        return jsonify({"error": "Nombre no válido"}), 400
    if ruta.exists():
        return jsonify({"error": f"Ya hay una criatura que se llama «{nombre}»"}), 409
    Path(carpeta).mkdir(parents=True, exist_ok=True)
    fichas.escribir(ruta, system["sheets"]["criatura"], {"nombre": nombre}, cuerpo="")
    return jsonify({"ok": True, "slug": slug, "nombre": nombre})


PLANTILLAS_GRIMORIO = {
    "spell": ("spells", lambda n: (f'---\nnombre: "{n}"\ntipo: "spell"\nclase: ""\nnivel: \nescuela: ""\n---\n\n**{n}**\n\n'
                                   "- **Alcance:** \n- **Componentes:** \n- **Duración:** \n- **Tiempo de lanzamiento:** \n"
                                   "- **Área de efecto:** \n- **Tirada de salvación:** \n\nDescripción del conjuro.\n")),
    "rule": ("rules", lambda n: f'---\nnombre: "{n}"\ntitle: "{n}"\ncategory: Reglas\n---\n\n# {n}\n\n'),
}


@bp.route("/api/grimorio/<ctype>", methods=["POST"])
def create_en_grimorio(ctype):
    """Crea un conjuro o una regla nuevos en el grimorio del sistema (Grimorios/<id>/Conjuros o Reglas) y devuelve su slug."""
    if ctype not in PLANTILLAS_GRIMORIO:
        return jsonify({"error": "tipo no válido"}), 400
    system = _active_system()
    nombre = ((request.get_json(silent=True) or {}).get("nombre") or "").strip()
    if not nombre:
        return jsonify({"error": "Ponle un nombre"}), 400
    clave, plantilla = PLANTILLAS_GRIMORIO[ctype]
    carpeta = system["resources"][clave]
    try:
        slug = fichas.nombre_fichero(nombre)
    except fichas.FichaInvalida as e:
        return jsonify({"error": str(e)}), 400
    ruta = fichas.ruta_de(carpeta, slug)
    if ruta is None:
        return jsonify({"error": "Nombre no válido"}), 400
    if ruta.exists():
        return jsonify({"error": f"Ya existe «{nombre}»"}), 409
    Path(carpeta).mkdir(parents=True, exist_ok=True)
    ruta.write_text(plantilla(nombre.replace('"', "'")), encoding="utf-8")
    return jsonify({"ok": True, "slug": slug, "nombre": nombre})


@bp.route("/api/pnjs", methods=["POST"])
def create_pnj():
    """Crea un PNJ en la carpeta PNJ/ del mundo activo: solo con su nombre («+ Nuevo») o con lo que traiga el generador
    d30 (datos = campos de la ficha; cuerpo = el texto libre)."""
    system = _active_system()
    carpeta = system.get("world_dirs", {}).get("pnj")
    if not carpeta:
        return jsonify({"error": "Activa un mundo para crear PNJ"}), 400
    data = request.get_json(silent=True) or {}
    nombre = (data.get("nombre") or "").strip()
    if not nombre:
        return jsonify({"error": "Ponle un nombre al PNJ"}), 400
    try:
        slug = fichas.nombre_fichero(nombre)
    except fichas.FichaInvalida as e:
        return jsonify({"error": str(e)}), 400
    ruta = fichas.ruta_de(carpeta, slug)
    if ruta is None:
        return jsonify({"error": "Nombre no válido"}), 400
    if ruta.exists():
        return jsonify({"error": f"Ya hay un PNJ que se llama «{nombre}»"}), 409
    hoja = system["sheets"]["pnj"]
    validas = {f["key"] for f in hoja.get("fields", []) if f.get("type") != "table"}
    datos = {k: str(v).strip()[:2000] for k, v in (data.get("datos") or {}).items() if k in validas and str(v).strip()}
    datos["nombre"] = nombre
    Path(carpeta).mkdir(parents=True, exist_ok=True)
    fichas.escribir(ruta, hoja, datos, cuerpo=str(data.get("cuerpo") or "")[:20000])
    return jsonify({"ok": True, "slug": slug, "nombre": nombre})


@bp.route("/api/lugares", methods=["POST"])
def create_lugar():
    """Guarda en Lugares/ del mundo activo una nota de lo que generan las tablas d30 (asentamiento, taberna, ruina…):
    {nombre, tipo, cuerpo}. No pisa ninguna nota: si el nombre ya existe, 409."""
    from systems.registry import _mundo_activo
    mundo = _mundo_activo()
    if not mundo:
        return jsonify({"error": "Activa un mundo para guardar lugares"}), 400
    data = request.get_json(silent=True) or {}
    try:
        slug = fichas.nombre_fichero((data.get("nombre") or "").strip())
    except fichas.FichaInvalida:
        return jsonify({"error": "Ponle un nombre"}), 400
    carpeta = Path(mundo["ruta"]) / "Lugares"
    ruta = fichas.ruta_de(carpeta, slug)
    if ruta is None:
        return jsonify({"error": "Nombre no válido"}), 400
    if ruta.exists():
        return jsonify({"error": f"Ya hay un lugar que se llama «{slug}»"}), 409
    tipo = re.sub(r"[^\w áéíóúñü-]", "", str(data.get("tipo") or "")).strip()[:40] or "lugar"
    cuerpo = str(data.get("cuerpo") or "").strip()[:20000]
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta.write_text(f"---\nnombre: {slug}\ntipo: {tipo}\norigen: d30\n---\n\n{cuerpo}\n", encoding="utf-8")
    return jsonify({"ok": True, "ruta": f"Lugares/{slug}.md", "nombre": slug})


VIDEO_PORTRAIT_EXTENSIONS = {".mp4", ".webm", ".mov"}


def _destino_retrato(system: dict, md_path: Path | None, slug: str, tipo_static: str, system_id: str):
    """(carpeta, base de la url) donde guardar el retrato: dentro del mundo si la ficha es del mundo; si no, en static/img."""
    from modulos.hexmapa import servidor as hexmapa
    from utils import retratos
    if md_path is not None and md_path.exists() and hexmapa.MUNDO:
        for tipo, carpeta in system.get("world_dirs", {}).items():
            if Path(carpeta) == md_path.parent:
                nombre = Path(carpeta).name
                return retratos.carpeta_de(hexmapa.MUNDO, nombre), f"{retratos.URL}{nombre}/"
    from utils import grimorio
    if tipo_static == "monsters" and grimorio.rutas(hexmapa.PARTIDAS, system_id):          # monstruo del grimorio compartido
        d = grimorio.carpeta(hexmapa.PARTIDAS, system_id) / grimorio.RETRATOS
        d.mkdir(parents=True, exist_ok=True)
        return d, grimorio.url_retratos(system_id)
    d = Path(current_app.root_path) / "static" / "img" / tipo_static / system_id
    d.mkdir(parents=True, exist_ok=True)
    return d, f"/static/img/{tipo_static}/{system_id}/"


@bp.route("/grimorio/<sid>/retratos/<path:ruta>")
def retrato_del_grimorio(sid, ruta):
    """Los retratos de los monstruos del grimorio compartido del sistema (Grimorios/<id>/Retratos/)."""
    from modulos.hexmapa import servidor as hexmapa
    from utils import grimorio
    p = grimorio.retrato(hexmapa.PARTIDAS, sid, ruta) if re.fullmatch(r"[a-z0-9_]{1,40}", sid or "") else None
    if p is None:
        abort(404)
    return send_file(p, max_age=60)


@bp.route("/mundo/retratos/<path:ruta>")
def retrato_del_mundo(ruta):
    """Los retratos que viven dentro del mundo activo (Adjuntos/Retratos/…)."""
    from modulos.hexmapa import servidor as hexmapa
    from utils import retratos
    p = retratos.ruta_de_url(hexmapa.MUNDO, ruta) if hexmapa.MUNDO else None
    if p is None:
        abort(404)
    return send_file(p, max_age=60)


@bp.route("/api/monsters/<slug>/portrait", methods=["POST"])
def save_monster_portrait(slug):
    system = _active_system()
    system_id = get_active_system_id()
    img_dir, url_base = _destino_retrato(system, _ruta_ficha(system, "monster", slug), slug, "monsters", system_id)

    video_file = request.files.get("video")
    if video_file:
        ext = Path(video_file.filename or "").suffix.lower()
        if ext not in VIDEO_PORTRAIT_EXTENSIONS:
            return jsonify({"error": "Formato de vídeo no soportado"}), 400
        # Borrar retratos previos (imagen o vídeo con otra extensión) antes de guardar el nuevo
        for old in img_dir.glob(f"{slug}.*"):
            old.unlink()
        portrait_path = img_dir / f"{slug}{ext}"
        video_file.save(portrait_path)
        portrait_url = f"{url_base}{slug}{ext}"
    else:
        data = request.get_json(silent=True) or {}
        img_data = data.get("image", "")
        if not img_data:
            return jsonify({"error": "No image data"}), 400

        # Strip data URL prefix (data:image/jpeg;base64,...)
        if "," in img_data:
            img_data = img_data.split(",", 1)[1]

        # Borrar retratos previos (p.ej. un vídeo anterior) antes de guardar la nueva imagen
        for old in img_dir.glob(f"{slug}.*"):
            old.unlink()
        img_path = img_dir / f"{slug}.jpeg"
        img_path.write_bytes(base64.b64decode(img_data))
        portrait_url = f"{url_base}{slug}.jpeg"

    # Update portrait_path in the markdown frontmatter (la ficha del mundo si la hay; si no, la del grimorio)
    md_path = _ruta_ficha(system, "monster", slug)
    hoja = _hoja_de(system, md_path) if md_path is not None and md_path.exists() else None
    if hoja is not None:
        fichas.escribir(md_path, hoja, {"portrait_path": portrait_url})
    elif md_path is not None and md_path.exists():
        content = md_path.read_text(encoding="utf-8")
        if re.search(r"^portrait_path:", content, re.MULTILINE):
            content = re.sub(r"^portrait_path:.*$", f"portrait_path: {portrait_url}", content, flags=re.MULTILINE)
        else:
            # Insert after the opening --- line
            content = re.sub(r"^---\n", f"---\nportrait_path: {portrait_url}\n", content, count=1)
        md_path.write_text(content, encoding="utf-8")

    return jsonify({"ok": True, "portrait_path": portrait_url})


@bp.route("/api/content/<ctype>/<slug>/portrait", methods=["POST"])
def save_content_portrait(ctype, slug):
    """Imagen de un conjuro o una regla del grimorio: se guarda en Grimorios/<id>/Retratos/<conjuros|reglas>/ y la nota apunta a ella."""
    from modulos.hexmapa import servidor as hexmapa
    from utils import grimorio, retratos
    sub = {"spell": "conjuros", "rule": "reglas"}.get(ctype)
    if not sub:
        return jsonify({"error": "tipo no válido"}), 400
    system = _active_system()
    system_id = get_active_system_id()
    md_path = fichas.ruta_de(_content_dir(system, ctype), slug)
    if md_path is None or not md_path.exists():
        return jsonify({"error": "No encontrado"}), 404
    if grimorio.rutas(hexmapa.PARTIDAS, system_id):
        img_dir = grimorio.carpeta(hexmapa.PARTIDAS, system_id) / grimorio.RETRATOS / sub
        url_base = f"{grimorio.url_retratos(system_id)}{sub}/"
    else:
        img_dir = Path(current_app.root_path) / "static" / "img" / sub / system_id
        url_base = f"/static/img/{sub}/{system_id}/"
    img_dir.mkdir(parents=True, exist_ok=True)
    video_file = request.files.get("video")
    for old in img_dir.glob(f"{slug}.*"):
        old.unlink()
    if video_file:
        ext = Path(video_file.filename or "").suffix.lower()
        if ext not in VIDEO_PORTRAIT_EXTENSIONS:
            return jsonify({"error": "Formato de vídeo no soportado"}), 400
        video_file.save(img_dir / f"{slug}{ext}")
        url = f"{url_base}{slug}{ext}"
    else:
        img_data = (request.get_json(silent=True) or {}).get("image", "")
        if not img_data:
            return jsonify({"error": "No image data"}), 400
        (img_dir / f"{slug}.jpeg").write_bytes(base64.b64decode(img_data.split(",", 1)[-1]))
        url = f"{url_base}{slug}.jpeg"
    retratos.poner_en_ficha(md_path, url)
    return jsonify({"ok": True, "portrait_path": url})


@bp.route("/api/players/<slug>/portrait", methods=["POST"])
def save_player_portrait(slug):
    system = _active_system()
    system_id = get_active_system_id()
    players_dir = system["resources"].get("players")
    if not players_dir:
        return jsonify({"error": "Este sistema no tiene jugadores"}), 400

    img_dir, url_base = _destino_retrato(system, fichas.ruta_de(players_dir, slug), slug, "players", system_id)

    video_file = request.files.get("video")
    if video_file:
        ext = Path(video_file.filename or "").suffix.lower()
        if ext not in VIDEO_PORTRAIT_EXTENSIONS:
            return jsonify({"error": "Formato de vídeo no soportado"}), 400
        for old in img_dir.glob(f"{slug}.*"):
            old.unlink()
        portrait_path = img_dir / f"{slug}{ext}"
        video_file.save(portrait_path)
        portrait_url = f"{url_base}{slug}{ext}"
    else:
        data = request.get_json(silent=True) or {}
        img_data = data.get("image", "")
        if not img_data:
            return jsonify({"error": "No image data"}), 400

        if "," in img_data:
            img_data = img_data.split(",", 1)[1]

        for old in img_dir.glob(f"{slug}.*"):
            old.unlink()
        img_path = img_dir / f"{slug}.jpeg"
        img_path.write_bytes(base64.b64decode(img_data))
        portrait_url = f"{url_base}{slug}.jpeg"

    md_path = Path(players_dir) / f"{slug}.md"
    if md_path.exists():
        content = md_path.read_text(encoding="utf-8")
        if re.search(r"^portrait_path:", content, re.MULTILINE):
            content = re.sub(r"^portrait_path:.*$", f"portrait_path: {portrait_url}", content, flags=re.MULTILINE)
        else:
            content = re.sub(r"^---\n", f"---\nportrait_path: {portrait_url}\n", content, count=1)
        md_path.write_text(content, encoding="utf-8")

    return jsonify({"ok": True, "portrait_path": portrait_url})
