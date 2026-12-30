"""Ayuda: el manual de O.R.C.O. (y la guía de instalación y las novedades) dentro del propio programa, sin internet.

  GET /ayuda                 MANUAL.md
  GET /ayuda/<documento>     instalar (INSTALAR.md), novedades (CHANGELOG.md), leeme (README.md), datos (datos_locales/LEEME.md)
Los enlaces entre documentos se reescriben a estas páginas; los títulos llevan ancla como en GitHub (#jugadores-en-el-móvil).
"""
import re
from pathlib import Path

from flask import Blueprint, abort, render_template

bp = Blueprint("ayuda", __name__)
RAIZ = Path(__file__).resolve().parent.parent
DOCUMENTOS = {"": ("MANUAL.md", "Manual"), "instalar": ("INSTALAR.md", "Instalar"), "novedades": ("CHANGELOG.md", "Novedades"),
              "leeme": ("README.md", "Qué es O.R.C.O."), "datos": ("datos_locales/LEEME.md", "Tus tablas de reglas")}
ENLACES = {fichero: "/ayuda" + (f"/{clave}" if clave else "") for clave, (fichero, _) in DOCUMENTOS.items()}


def _ancla(texto: str, sep: str = "-") -> str:
    """Como GitHub: minúsculas, sin signos (las letras con tilde y la ñ se quedan), espacios a guiones."""
    t = re.sub(r"<[^>]+>", "", texto).strip().lower()
    return re.sub(r"[^\w\- ]", "", t).replace(" ", sep)


@bp.get("/ayuda")
@bp.get("/ayuda/<doc>")
def pagina(doc: str = ""):
    import markdown
    if doc not in DOCUMENTOS:
        abort(404)
    fichero, titulo = DOCUMENTOS[doc]
    try:
        texto = (RAIZ / fichero).read_text(encoding="utf-8")
    except OSError:
        abort(404)
    for nombre, url in ENLACES.items():                          # [INSTALAR.md](INSTALAR.md) → /ayuda/instalar
        texto = re.sub(r"\]\(" + re.escape(nombre) + r"(#[^)]*)?\)", lambda m: f"]({url}{m.group(1) or ''})", texto)
    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "toc"],
                           extension_configs={"toc": {"slugify": _ancla, "toc_depth": "2"}})
    html = md.convert(texto)
    def aplanar(tokens):
        for t in tokens:
            yield t
            yield from aplanar(t.get("children", []))
    indice = [{"id": t["id"], "nombre": re.sub(r"<[^>]+>", "", t["name"])} for t in aplanar(md.toc_tokens)
              if t.get("level") == 2] if doc in ("", "instalar") else []
    return render_template("ayuda.html", html=html, indice=indice, titulo=titulo, actual=doc,
                           documentos=[(clave, t) for clave, (_, t) in DOCUMENTOS.items() if clave != "datos"])
