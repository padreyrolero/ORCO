#!/usr/bin/env python3
"""Genera static/css/themes/orco.css y player_orco.css: el tema «hoja de exploración» de O.R.C.O. (de Hexmapa) para AD&D 2.ª.

La base (master.css, assistant.css) está pensada para fondo oscuro y tiene colores escritos a mano (velos negros,
brillos blancos, el verde azulado de la base). Este script recorre esas hojas, se queda con las declaraciones de
color de cada regla y las reescribe con la paleta clara, con el prefijo .theme-orco para ganar a las hojas que se
cargan después. Encima va la parte escrita a mano (orco-base.css): fuente, reglas de 1 px, esquinas rectas, componentes.

Uso: python3 tools/generar_tema_orco.py   (desde la raíz del proyecto; vuelve a ejecutarlo si cambia master.css)
"""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CSS = RAIZ / "static/css"
FUENTES = ["master.css", "assistant.css", "tablet.css"]   # tablet.css: vistas de tablet (body.theme-orco)
PROPS = ("background", "background-color", "border", "border-color", "border-top", "border-bottom", "border-left",
         "border-right", "color", "box-shadow", "outline", "text-shadow", "fill", "stroke", "caret-color")


def rgba(m):
    r, g, b = int(m[1]), int(m[2]), int(m[3])
    a = float(m[4]) if m[4] else 1.0
    if (r, g, b) == (0, 0, 0) or max(r, g, b) < 40:           # velos oscuros → un poco de grafito sobre papel
        return f"rgb(var(--tinta-rgb) / {min(a * .3, .12):.3f})"
    if min(r, g, b) > 215:                                    # brillos blancos → tinta muy suave
        return f"rgb(var(--tinta-rgb) / {min(a * .9, .14):.3f})"
    if abs(r - 0) < 30 and g > 150 and b > 140:               # verde azulado de la base (acento) → bermellón
        return f"rgb(var(--rojo-rgb) / {a})"
    if r > 180 and g < 80:                                    # rojos de peligro
        return f"rgb(var(--rojo2-rgb) / {a})"
    if r > 150 and 100 < g < 170 and b < 100:                 # dorados → verde azulado de formulario
        return f"rgb(var(--form-rgb) / {a})"
    return f"rgb(var(--tinta-rgb) / {min(a, .2):.3f})"


def hexcol(m, prop=""):
    h = m[1]
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    texto = prop in ("color", "fill", "caret-color")
    if r < 60 and g > 140 and b > 120:                         # verde azulado de la base (acento) → bermellón del tema
        return "var(--accent)"
    if max(r, g, b) < 60:                                     # oscuro: como fondo, papel; como borde, regla; como texto, se queda
        return m[0] if texto else ("var(--regla)" if prop.startswith(("border", "outline")) else "var(--hoja)")
    if min(r, g, b) > 200:                                    # claro: como texto, tinta; como fondo, se queda
        return "var(--tinta)" if texto else m[0]
    return m[0]


def convertir(valor: str, prop: str = "") -> str:
    valor = re.sub(r"radial-gradient\([^;]*?\)\s*(?:0%|,)[^;]*", "var(--bg)", valor) if "radial-gradient" in valor else valor
    valor = re.sub(r"linear-gradient\((?:[^()]|\([^()]*\))*\)", "var(--panel)", valor)
    valor = re.sub(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*([\d.]+))?\s*\)", rgba, valor)
    valor = re.sub(r"(?<![\w-])#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", lambda m: hexcol(m, prop), valor)
    return valor


def reglas(texto: str):
    """(contexto @media o '', selector, cuerpo) de una hoja sin anidamientos raros."""
    texto = re.sub(r"/\*.*?\*/", "", texto, flags=re.S)
    i, n, media = 0, len(texto), ""
    pila = []
    while i < n:
        a = texto.find("{", i)
        if a < 0:
            break
        cab = texto[i:a].strip()
        if cab.startswith("@media") or cab.startswith("@supports"):
            pila.append(cab)
            i = a + 1
            continue
        b = texto.find("}", a)
        yield (pila[-1] if pila else ""), cab, texto[a + 1:b]
        i = b + 1
        while pila and texto[i:].lstrip().startswith("}"):        # cierre del @media
            i = texto.find("}", i) + 1
            pila.pop()


def prefijo(sel: str) -> str:
    return "body.theme-orco" + sel[4:] if sel.startswith("body") else ".theme-orco " + sel


def generar(fuentes=FUENTES, base_css="themes/orco-base.css", destino="themes/orco.css", pre=None):
    pre = pre or prefijo
    salida = []
    for nombre in fuentes:
        for media, sel, cuerpo in reglas((CSS / nombre).read_text(encoding="utf-8")):
            if not sel or sel.startswith((":root", "@", "from", "to")) or "%" in sel.split(",")[0][:4]:
                continue
            decl = []
            for d in cuerpo.split(";"):
                if ":" not in d:
                    continue
                k, v = (x.strip() for x in d.split(":", 1))
                if k in PROPS and re.search(r"rgba?\(|#[0-9a-fA-F]{3,6}\b|gradient", v):
                    decl.append(f"{k}:{convertir(v, k)}")
            if not decl:
                continue
            sels = ",".join(pre(x.strip()) for x in sel.split(",") if x.strip() and not x.strip().startswith("html"))
            if not sels:
                continue
            regla = f"{sels}{{{';'.join(decl)}}}"
            salida.append(f"{media}{{{regla}}}" if media else regla)
    base = (CSS / base_css).read_text(encoding="utf-8")
    tokens, componentes = base.split("/* ==COMPONENTES== */", 1)   # los componentes van al final: ganan a lo generado
    (CSS / destino).write_text(
        "/* GENERADO por tools/generar_tema_orco.py — no editar a mano: cambia themes/orco-base.css y regenera. */\n"
        + tokens + "\n/* ── colores de la base (master.css, assistant.css) traducidos a la hoja de exploración ── */\n"
        + "\n".join(salida) + "\n" + componentes, encoding="utf-8")
    print(f"{destino}: {len(salida)} reglas de color traducidas")


if __name__ == "__main__":
    generar()                                                  # la Mesa (master.css, assistant.css)
    generar(["player.css"], "themes/player_orco-base.css", "themes/player_orco.css",
            pre=lambda s: s)                                    # pantalla de jugadores: se carga después de player.css
