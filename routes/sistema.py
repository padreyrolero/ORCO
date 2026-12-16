"""Editor del sistema de juego del mundo activo (su copia en <mundo>/Sistema/sistema.yaml).

  GET  /sistema          la página del editor
  GET  /api/sistema      {datos (el YAML tal cual), version, mundo, uso: {tipo: {clave: nº de fichas}}, papeles, tipos, temas}
  POST /api/sistema      {datos, version, renombres: {tipo: {clave vieja: clave nueva}}, titulos: {tipo: {clave: [viejo, nuevo]}}}
                         valida con el cargador, guarda y lleva los cambios de nombre a las fichas del mundo.
                         409 si el fichero cambió desde que se abrió (alguien lo editó a mano).
Quitar un campo nunca borra datos: las fichas lo conservan, O.R.C.O. solo deja de mostrarlo.
"""
import json
import os
import re
from pathlib import Path

import yaml
from flask import Blueprint, Response, jsonify, render_template, request

from modulos.hexmapa import servidor as hexmapa
from systems import cargador, fichas

bp = Blueprint("sistema", __name__)
TEMAS = sorted(p.stem for p in (Path(__file__).resolve().parent.parent / "static/css/themes").glob("*.css")
               if not p.stem.startswith("player_") and not p.stem.endswith("-base"))


def _ruta() -> Path | None:
    m = hexmapa.MUNDO
    if not m:
        return None
    carpeta = cargador.asegurar_copia(m["ruta"], m["sistema"], hexmapa.PARTIDAS)
    return carpeta / cargador.FICHERO if carpeta else None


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
    return render_template("sistema.html", mundo=hexmapa.MUNDO)


@bp.get("/api/sistema")
def leer():
    ruta = _ruta()
    if ruta is None:
        return jsonify({"error": "No hay ningún mundo activo: elige uno en Mundos."}), 404
    datos = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    try:
        sistema = cargador.a_app(datos, str(ruta))
    except cargador.SistemaInvalido as e:
        return jsonify({"error": f"El sistema del mundo tiene un error y no se puede editar aquí: {e}"}), 422
    return _json({"datos": datos, "version": _version(ruta), "mundo": hexmapa.MUNDO["nombre"], "uso": _uso(sistema),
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
    ruta = _ruta()
    if ruta is None:
        return jsonify({"error": "No hay ningún mundo activo."}), 404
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
    for tipo, hoja in nuevo["sheets"].items():
        cambios = {k: v for k, v in (renombres.get(tipo) or {}).items() if k != v}
        tits = {k: v for k, v in (titulos.get(tipo) or {}).items() if isinstance(v, list) and len(v) == 2 and v[0] != v[1]}
        carpeta = hexmapa.MUNDO["ruta"] / hoja["folder"]
        viejo_tipo = viejo["sheets"].get(tipo)
        if viejo_tipo and viejo_tipo["folder"] != hoja["folder"]:       # cambió la carpeta: se mueve la del mundo si se puede
            antes = hexmapa.MUNDO["ruta"] / viejo_tipo["folder"]
            if antes.is_dir() and not carpeta.exists():
                antes.rename(carpeta)
        tocadas += _renombrar_en_fichas(carpeta, hoja, cambios, tits)
    return jsonify({"ok": True, "version": _version(ruta), "fichas_cambiadas": tocadas, "uso": _uso(nuevo)})
