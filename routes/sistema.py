"""Editor del sistema de juego del mundo activo (su copia en <mundo>/Sistema/sistema.yaml).

  GET  /sistema          la página del editor (del mundo activo; con ?ref=, de un sistema de la biblioteca)
  GET  /sistemas         la biblioteca, sin entrar en ningún mundo (desde la pantalla de mundos)
  Las rutas /api/sistema aceptan ?ref= para trabajar sobre un sistema de la biblioteca (los de serie, solo lectura).
  GET  /api/sistema      {datos (el YAML tal cual), version, mundo, uso: {tipo: {clave: nº de fichas}}, papeles, tipos, temas}
  POST /api/sistema      {datos, version, renombres: {tipo: {clave vieja: clave nueva}}, titulos: {tipo: {clave: [viejo, nuevo]}}}
                         valida con el cargador, guarda y lleva los cambios de nombre a las fichas del mundo.
                         409 si el fichero cambió desde que se abrió (alguien lo editó a mano).
Quitar un campo nunca borra datos: las fichas lo conservan, O.R.C.O. solo deja de mostrarlo.

Biblioteca (los de serie en sistemas/; los tuyos en <carpeta madre de mundos>/Sistemas/; «ref» = serie:<carpeta> o tuya:<carpeta>):
  GET  /api/sistema/biblioteca             la lista
  POST /api/sistema/biblioteca/guardar     {nombre, sobrescribir?}: el sistema del mundo pasa a tu biblioteca
  POST /api/sistema/biblioteca/traer       {ref}: el mundo juega con una copia de ese (el de antes queda en «Sistema (antes …)»)
  POST /api/sistema/biblioteca/duplicar    {ref, nombre}
  POST /api/sistema/biblioteca/quitar      {ref}: solo los tuyos
  GET  /api/sistema/exportar[?ref=]        .zip del sistema del mundo (o de uno de la biblioteca)
  POST /api/sistema/importar               multipart: zip (y nombre, si ya hay uno igual)
"""
import io
import json
import os
import re
import shutil
import time
import zipfile
from pathlib import Path

import yaml
from flask import Blueprint, Response, jsonify, render_template, request, send_file

from database.services.system_state_service import set_active_system_id
from modulos.hexmapa import servidor as hexmapa
from systems import cargador, fichas

bp = Blueprint("sistema", __name__)
TEMAS = sorted(p.stem for p in (Path(__file__).resolve().parent.parent / "static/css/themes").glob("*.css")
               if not p.stem.startswith("player_") and not p.stem.endswith("-base"))


def _ruta() -> Path | None:
    """El sistema.yaml del mundo activo (su copia en Sistema/)."""
    m = hexmapa.MUNDO
    if not m:
        return None
    carpeta = cargador.asegurar_copia(m["ruta"], m["sistema"], hexmapa.PARTIDAS)
    return carpeta / cargador.FICHERO if carpeta else None


def _destino() -> tuple[Path | None, str | None]:
    """Qué se edita: con ?ref= un sistema de la biblioteca (ref), sin él la copia del mundo activo (None)."""
    ref = request.args.get("ref")
    if ref:
        carpeta = cargador.carpeta_de(ref, hexmapa.PARTIDAS)
        return (carpeta / cargador.FICHERO if carpeta else None), ref
    return _ruta(), None


def _json(datos, codigo: int = 200) -> Response:
    """JSON sin ordenar las claves: el orden del sistema.yaml (campos, tipos de ficha) es parte del diseño."""
    return Response(json.dumps(datos, ensure_ascii=False), codigo, mimetype="application/json")


def _version(ruta: Path) -> float:
    return ruta.stat().st_mtime


def _uso(sistema: dict) -> dict:
    """Para cada tipo de ficha, en cuántas fichas del mundo tiene valor cada clave (también las que el esquema ya no tiene)."""
    m, uso = hexmapa.MUNDO, {}
    for tipo, hoja in sistema["sheets"].items():
        cuenta, carpeta = {}, m["ruta"] / hoja["folder"]
        if carpeta.is_dir():
            for f in carpeta.glob("*.md"):
                if not fichas.es_ficha(f):
                    continue
                try:
                    meta = fichas.leer(f, hoja)["meta"]
                except (OSError, fichas.FichaInvalida):
                    continue
                for k, v in meta.items():
                    if k != "slug" and v not in (None, "", []):
                        cuenta[k] = cuenta.get(k, 0) + 1
        uso[tipo] = cuenta
    return uso


@bp.get("/sistema")
def pagina():
    """El editor: del sistema del mundo activo o, con ?ref=, de uno de la biblioteca."""
    return render_template("sistema.html", mundo=hexmapa.MUNDO, ref=request.args.get("ref") or "", modo="ref" if request.args.get("ref") else "mundo")


@bp.get("/sistemas")
def pagina_biblioteca():
    """La biblioteca de sistemas, sin entrar en ningún mundo (se llega desde la pantalla de mundos)."""
    return render_template("sistema.html", mundo=hexmapa.MUNDO, ref="", modo="biblioteca")


@bp.get("/api/sistema")
def leer():
    ruta, ref = _destino()
    if ruta is None:
        return jsonify({"error": "Ese sistema no está en la biblioteca." if ref else "No hay ningún mundo activo: elige uno en Mundos."}), 404
    datos = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    try:
        sistema = cargador.a_app(datos, str(ruta))
    except cargador.SistemaInvalido as e:
        return jsonify({"error": f"El sistema tiene un error y no se puede editar aquí: {e}"}), 422
    return _json({"datos": datos, "version": _version(ruta), "mundo": None if ref else hexmapa.MUNDO["nombre"], "ref": ref,
                    "editable": not ref or ref.startswith("tuya:"), "uso": {} if ref else _uso(sistema),
                    "papeles": cargador.PAPELES, "tipos": list(cargador.TIPOS), "temas": TEMAS,
                    "tipos_ficha": {k: {"nombre": v[0], "carpeta": v[1]} for k, v in cargador.TIPOS_FICHA.items()}})


def _renombrar_en_fichas(carpeta: Path, hoja_nueva: dict, renombres: dict, titulos: dict) -> int:
    """Lleva a las fichas los cambios de clave (frontmatter) y de título de los campos tabla (## Título). Devuelve cuántas tocó."""
    if not carpeta.is_dir() or not (renombres or titulos):
        return 0
    tocadas = 0
    for f in carpeta.glob("*.md"):
        if not fichas.es_ficha(f):
            continue
        texto = original = f.read_text(encoding="utf-8")
        m = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", texto, re.S)
        if m and renombres:
            try:
                meta = yaml.safe_load(m.group(1)) or {}
            except yaml.YAMLError:
                continue
            if isinstance(meta, dict) and any(k in meta for k in renombres):
                meta = {renombres.get(k, k): v for k, v in meta.items()}
                cabecera = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False, width=1000)
                texto = f"---\n{cabecera}---\n\n" + texto[m.end():].lstrip("\n")     # misma forma que fichas.escribir
        for viejo, nuevo in titulos.values():
            texto = re.sub(rf"^(#{{2,6}})[ \t]+{re.escape(viejo)}[ \t]*$", lambda x: f"{x.group(1)} {nuevo}", texto, flags=re.M | re.I)
        if texto != original:
            tmp = f.with_name(f.name + ".tmp")
            tmp.write_text(texto, encoding="utf-8")
            os.chmod(tmp, 0o664)
            tmp.replace(f)
            tocadas += 1
    return tocadas


@bp.post("/api/sistema")
def guardar():
    ruta, ref = _destino()
    if ruta is None:
        return jsonify({"error": "Ese sistema no está en la biblioteca." if ref else "No hay ningún mundo activo."}), 404
    if ref and not ref.startswith("tuya:"):
        return jsonify({"error": "Los sistemas de serie no se editan: duplícalo y edita tu copia."}), 403
    d = request.get_json(silent=True) or {}
    datos = d.get("datos")
    if d.get("version") is not None and abs(float(d["version"]) - _version(ruta)) > 1e-6:
        return jsonify({"error": "El sistema ha cambiado fuera del editor (¿editado a mano?). Recarga para ver la versión nueva.",
                        "conflicto": True}), 409
    try:
        if not isinstance(datos, dict):
            raise cargador.SistemaInvalido("no llegan los datos del sistema")
        viejo = cargador.a_app(yaml.safe_load(ruta.read_text(encoding="utf-8")), str(ruta))
        if str(datos.get("id")) != viejo["id"]:
            raise cargador.SistemaInvalido("el «id» del sistema no se puede cambiar desde el editor")
        datos["formato"] = cargador.FORMATO
        nuevo = cargador.a_app(datos, "el sistema")
    except cargador.SistemaInvalido as e:
        return jsonify({"error": str(e)}), 400

    renombres, titulos = d.get("renombres") or {}, d.get("titulos") or {}
    for tipo, cambios in renombres.items():                    # la clave nueva no puede pisar otra que ya tengan las fichas
        claves = {c["key"] for c in nuevo["sheets"].get(tipo, {}).get("fields", [])}
        for de, a in cambios.items():
            if a not in claves:
                return jsonify({"error": f"«{a}» no está en la ficha «{tipo}»"}), 400

    tmp = ruta.with_name(ruta.name + ".tmp")
    tmp.write_text(cargador.volcar(datos), encoding="utf-8")
    os.chmod(tmp, 0o664)
    tmp.replace(ruta)

    tocadas = 0
    for tipo, hoja in ({} if ref else nuevo["sheets"]).items():    # en la biblioteca no hay fichas que renombrar
        cambios = {k: v for k, v in (renombres.get(tipo) or {}).items() if k != v}
        tits = {k: v for k, v in (titulos.get(tipo) or {}).items() if isinstance(v, list) and len(v) == 2 and v[0] != v[1]}
        carpeta = hexmapa.MUNDO["ruta"] / hoja["folder"]
        viejo_tipo = viejo["sheets"].get(tipo)
        if viejo_tipo and viejo_tipo["folder"] != hoja["folder"]:       # cambió la carpeta: se mueve la del mundo si se puede
            antes = hexmapa.MUNDO["ruta"] / viejo_tipo["folder"]
            if antes.is_dir() and not carpeta.exists():
                antes.rename(carpeta)
        tocadas += _renombrar_en_fichas(carpeta, hoja, cambios, tits)
    return jsonify({"ok": True, "version": _version(ruta), "fichas_cambiadas": tocadas, "uso": {} if ref else _uso(nuevo)})


# ───────────────────────────────── biblioteca: guardar, traer, duplicar, quitar, exportar e importar
# Los tuyos viven en <carpeta madre de mundos>/Sistemas/<nombre>/; los de serie (sistemas/ de O.R.C.O.) no se tocan.
MAX_ZIP = 5 * 1024 * 1024                                  # un sistema son unos pocos KB: 5 MB sobra
MAX_FICHEROS = 200


def _mis_sistemas() -> Path:
    return Path(hexmapa.PARTIDAS) / "Sistemas"


def _nombre_carpeta(nombre: str) -> str:
    return fichas.nombre_fichero(nombre)                   # mismas reglas que las fichas: legible, sin caracteres raros


_poner_nombre = cargador.poner_nombre


@bp.get("/api/sistema/biblioteca")
def biblioteca():
    return _json({"sistemas": cargador.entradas_biblioteca(hexmapa.PARTIDAS), "carpeta": str(_mis_sistemas())})


@bp.post("/api/sistema/biblioteca/guardar")
def guardar_en_biblioteca():
    """El sistema del mundo pasa a la biblioteca con un nombre (si ya hay uno con ese nombre, hace falta «sobrescribir»)."""
    ruta = _ruta()
    if ruta is None:
        return jsonify({"error": "No hay ningún mundo activo."}), 404
    d = request.get_json(silent=True) or {}
    try:
        nombre = _nombre_carpeta(d.get("nombre") or "")
    except fichas.FichaInvalida:
        return jsonify({"error": "Ponle un nombre."}), 400
    destino = _mis_sistemas() / nombre
    if destino.exists() and not d.get("sobrescribir"):
        return jsonify({"error": f"Ya hay un sistema «{nombre}» en tu biblioteca.", "existe": True}), 409
    if destino.exists():
        shutil.rmtree(destino)
    cargador._copiar(ruta.parent, destino)
    _poner_nombre(destino, nombre)
    return jsonify({"ok": True, "ref": f"tuya:{nombre}"})


@bp.post("/api/sistema/biblioteca/traer")
def traer_de_biblioteca():
    """El mundo pasa a jugar con una copia de un sistema de la biblioteca. El de antes se guarda al lado («Sistema (antes …)»)."""
    m = hexmapa.MUNDO
    if not m:
        return jsonify({"error": "No hay ningún mundo activo."}), 404
    origen = cargador.carpeta_de((request.get_json(silent=True) or {}).get("ref"), hexmapa.PARTIDAS)
    if origen is None:
        return jsonify({"error": "Ese sistema no está en la biblioteca."}), 404
    try:
        nuevo = cargador.leer(origen)
    except cargador.SistemaInvalido as e:
        return jsonify({"error": str(e)}), 400
    actual = m["ruta"] / cargador.CARPETA_MUNDO
    if actual.exists():
        actual.rename(m["ruta"] / f"{cargador.CARPETA_MUNDO} (antes {time.strftime('%Y-%m-%d %H%M%S')})")
    cargador._copiar(origen, actual)
    if nuevo["id"] != m["sistema"]:                       # otras reglas de serie: el mundo y la Mesa pasan a ellas
        mundo_md = m["ruta"] / "MUNDO.md"
        texto = mundo_md.read_text(encoding="utf-8") if mundo_md.exists() else "---\n---\n"
        texto = re.sub(r"^sistema:.*$", f"sistema: {nuevo['id']}", texto, count=1, flags=re.M) if re.search(r"^sistema:", texto, re.M) \
            else texto.replace("---\n", f"---\nsistema: {nuevo['id']}\n", 1)
        mundo_md.write_text(texto, encoding="utf-8")
        m["sistema"] = nuevo["id"]
        set_active_system_id(nuevo["id"])
    return jsonify({"ok": True, "nombre": nuevo["name"]})


@bp.post("/api/sistema/biblioteca/duplicar")
def duplicar():
    d = request.get_json(silent=True) or {}
    origen = cargador.carpeta_de(d.get("ref"), hexmapa.PARTIDAS)
    if origen is None:
        return jsonify({"error": "Ese sistema no está en la biblioteca."}), 404
    try:
        nombre = _nombre_carpeta(d.get("nombre") or "")
    except fichas.FichaInvalida:
        return jsonify({"error": "Ponle un nombre."}), 400
    destino = _mis_sistemas() / nombre
    if destino.exists():
        return jsonify({"error": f"Ya hay un sistema «{nombre}» en tu biblioteca."}), 409
    cargador._copiar(origen, destino)
    _poner_nombre(destino, nombre)
    return jsonify({"ok": True, "ref": f"tuya:{nombre}"})


@bp.post("/api/sistema/biblioteca/quitar")
def quitar():
    ref = (request.get_json(silent=True) or {}).get("ref", "")
    if not str(ref).startswith("tuya:"):
        return jsonify({"error": "Los sistemas de serie no se pueden quitar."}), 400
    carpeta = cargador.carpeta_de(ref, hexmapa.PARTIDAS)
    if carpeta is None or carpeta.parent != _mis_sistemas():
        return jsonify({"error": "Ese sistema no está en tu biblioteca."}), 404
    shutil.rmtree(carpeta)
    return jsonify({"ok": True})


@bp.get("/api/sistema/exportar")
def exportar():
    """Un .zip con la carpeta del sistema (el del mundo, o uno de la biblioteca con ?ref=), para pasárselo a otra persona."""
    ref, ruta = request.args.get("ref"), None
    if not ref:
        ruta = _ruta()
    carpeta = cargador.carpeta_de(ref, hexmapa.PARTIDAS) if ref else (ruta.parent if ruta else None)
    if carpeta is None:
        return jsonify({"error": "No hay ningún sistema que exportar."}), 404
    nombre = cargador.leer(carpeta)["name"]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(carpeta.rglob("*")):
            if f.is_file() and not f.name.endswith(".tmp"):
                z.write(f, f"{_nombre_carpeta(nombre)}/{f.relative_to(carpeta).as_posix()}")
    buf.seek(0)
    return send_file(buf, mimetype="application/zip", as_attachment=True, download_name=f"{_nombre_carpeta(nombre)} (sistema O.R.C.O.).zip")


def _extraer(z: zipfile.ZipFile, nombres: list, base: str, tmp: Path) -> None:
    """Saca del .zip lo que cuelga de `base` a `tmp`, comprobando antes todas las rutas (ninguna puede salir de su carpeta)."""
    elegidos = []
    for n in nombres:
        if not n.startswith(base):
            continue
        rel = Path(n[len(base):])
        if rel.is_absolute() or ".." in rel.parts or not rel.parts:
            raise ValueError("el .zip trae rutas que salen de su carpeta")
        if rel.suffix.lower() in (".yaml", ".md", ".png", ".jpg", ".jpeg", ".webp", ".svg"):   # solo lo que puede llevar un sistema
            elegidos.append((n, rel))
    for n, rel in elegidos:
        (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp / rel).write_bytes(z.read(n))


@bp.post("/api/sistema/importar")
def importar():
    """Un .zip exportado de O.R.C.O. entra en tu biblioteca. Se comprueba que es un sistema válido antes de guardar nada."""
    f = request.files.get("zip")
    if not f:
        return jsonify({"error": "Falta el fichero .zip."}), 400
    datos = f.read(MAX_ZIP + 1)
    if len(datos) > MAX_ZIP:
        return jsonify({"error": "El fichero es demasiado grande para ser un sistema."}), 400
    try:
        z = zipfile.ZipFile(io.BytesIO(datos))
        nombres = [n for n in z.namelist() if not n.endswith("/")]
        if not nombres or len(nombres) > MAX_FICHEROS:
            raise ValueError("el .zip no tiene la forma de un sistema")
        yamls = [n for n in nombres if n.split("/")[-1] == cargador.FICHERO]
        if len(yamls) != 1:
            raise ValueError(f"el .zip tiene que llevar un {cargador.FICHERO} (y solo uno)")
        base = yamls[0][: -len(cargador.FICHERO)]                  # «Nombre/» o «»
        sistema = cargador.a_app(yaml.safe_load(z.read(yamls[0]).decode("utf-8")), "el sistema del .zip")
        nombre = _nombre_carpeta(request.form.get("nombre") or sistema["name"])
        destino = _mis_sistemas() / nombre
        if destino.exists():
            return jsonify({"error": f"Ya hay un sistema «{nombre}» en tu biblioteca: ponle otro nombre.", "existe": True}), 409
        tmp = _mis_sistemas() / f".importando-{nombre}"
        if tmp.exists():
            shutil.rmtree(tmp)
        try:
            _extraer(z, nombres, base, tmp)
            cargador._copiar(tmp, destino)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)               # si algo falla a medias, no queda nada a medio importar
        _poner_nombre(destino, nombre)
    except (zipfile.BadZipFile, UnicodeDecodeError, yaml.YAMLError):
        return jsonify({"error": "No es un .zip de sistema de O.R.C.O."}), 400
    except (ValueError, cargador.SistemaInvalido) as e:
        return jsonify({"error": f"No se puede importar: {e}"}), 400
    return jsonify({"ok": True, "ref": f"tuya:{nombre}", "nombre": nombre})
