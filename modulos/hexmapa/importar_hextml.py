#!/usr/bin/env python3
"""Convierte un proyecto de Hextml (.html o .html.gz) al formato de Hexmapa (JSON).

Uso: python3 importar_hextml.py PROYECTO.html[.gz] SALIDA.json
"""
import gzip
import html
import json
import re
import sys
from pathlib import Path


def leer(ruta: str) -> str:
    raw = Path(ruta).read_bytes()
    return (gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw).decode("utf8")


def convertir(texto: str) -> dict:
    mapas = []
    for sec in re.finditer(r'<section class="map"([^>]*)>(.*?)</section>', texto, re.S):
        attrs = dict(re.findall(r'data-([a-z-]+)="([^"]*)"', sec.group(1)))
        if attrs.get("width", "0") == "0":
            continue                                     # la plantilla vacía de Hextml
        ancho, alto = int(attrs["width"]), int(attrs["height"])
        m = {"uid": int(attrs.get("uid", len(mapas))), "titulo": html.unescape(attrs.get("title", "Mapa")),
             "ancho": ancho, "alto": alto, "terreno": [["grass"] * ancho for _ in range(alto)],
             "niebla": [], "iconos": {}, "textos": {}, "notas": {}, "enlaces": {}}
        for fila in re.finditer(r'<article class="hexline" data-y="(\d+)">(.*?)</article>', sec.group(2), re.S):
            r = int(fila.group(1))
            trozos = re.split(r'(?=<div class="hexBlock)', fila.group(2))
            for b in trozos:
                cab = re.match(r'<div class="(hexBlock[^"]*)" data-x="(\d+)">', b)
                if not cab:
                    continue
                c, k = int(cab.group(2)), f"{int(cab.group(2))},{r}"
                t = re.search(r'hexagon-in2 ([a-z0-9-]+)', b)
                if t and r < alto and c < ancho:
                    m["terreno"][r][c] = t.group(1)
                if "fow" in cab.group(1).split():
                    m["niebla"].append(k)
                for ic in re.finditer(r'<div class="icon ([a-z0-9-]+)[^"]*"([^>]*)>', b):
                    if ic.group(1) == "submaplink":
                        dest = re.search(r'selectSubMapEvent\(event, (\d+)\)', ic.group(2))
                        if dest:
                            m["enlaces"][k] = int(dest.group(1))
                    else:
                        m["iconos"].setdefault(k, []).append(ic.group(1))
                tx = re.search(r'<div class="texts"[^>]*>(.*?)</div>', b, re.S)
                if tx:
                    limpio = html.unescape(re.sub(r"<[^>]+>", " ", tx.group(1))).strip()
                    if limpio:
                        m["textos"][k] = re.sub(r"\s+", " ", limpio)
                no = re.search(r'<div class="notes"[^>]*>(.*?)</div>', b, re.S)
                if no:
                    limpio = html.unescape(re.sub(r"<[^>]+>", "\n", no.group(1))).strip()
                    if limpio:
                        m["notas"][k] = re.sub(r"\n{2,}", "\n", limpio)
        mapas.append(m)
    return {"formato": "hexmapa/1", "millas": {"0": 12, "1": 6}, "mapas": mapas}


if __name__ == "__main__":
    datos = convertir(leer(sys.argv[1]))
    Path(sys.argv[2]).parent.mkdir(parents=True, exist_ok=True)
    Path(sys.argv[2]).write_text(json.dumps(datos, ensure_ascii=False, separators=(",", ":")), encoding="utf8")
    for m in datos["mapas"]:
        print(f'{m["uid"]}: {m["titulo"]} {m["ancho"]}x{m["alto"]} · niebla {len(m["niebla"])} · iconos {len(m["iconos"])}'
              f' · textos {len(m["textos"])} · notas {len(m["notas"])} · enlaces {m["enlaces"]}')
