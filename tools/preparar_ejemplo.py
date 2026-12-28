#!/usr/bin/env python3
"""Prepara ejemplo/: los datos con los que arranca O.R.C.O. si no hay .env (el paquete del club).

Copia de Aethelgard, sin destripes para los jugadores:
  - Mapa: solo los mapas raíz (continente, El Gris…), sin las regiones de detalle (donde viven las aventuras) ni sus
    enlaces; un grupo de ejemplo en Saloburgo; viaje y clima a cero.
  - Fichas: solo las de los mapas raíz, sin apartados de secretos o notas del máster.
  - Tablas de encuentros y bestiario (el JSON de Foundry).
  - Una campaña de muestra (CAMPANA.md, SESION_ACTUAL.md, PJS.md, PNJS.md) escrita para el ejemplo.

Uso: python3 tools/preparar_ejemplo.py [--vault RUTA]   (por defecto, el vault del servidor de casa)
"""
import argparse
import json
import sys
import re
import runpy
import shutil
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "ejemplo/Partidas"

# Criaturas del bestiario que son creación propia (el resto son fichas de manuales con derechos y no se publican).
CRIATURAS_PROPIAS = {"Vacío", "Cazador Sombrío", "Niebla Caminante", "Retoño Retorcido", "Eco de Pesadilla", "Guardián Corrompido", "Perro de erial"}
# Secretos de la campaña en juego que no deben verse en el paquete público: texto → sustituto, y palabras prohibidas.
# Viven en tools/secretos_locales.py (ignorado por git, no se publica); si no existe, no se sustituye ni se vigila nada.
SUSTITUCIONES: dict[str, str] = {}
PROHIBIDO = re.compile(r"(?!x)x")          # no casa con nada
_LOCAL = Path(__file__).parent / "secretos_locales.py"
if _LOCAL.is_file():
    _s = runpy.run_path(str(_LOCAL))
    SUSTITUCIONES = _s.get("SUSTITUCIONES", SUSTITUCIONES)
    PROHIBIDO = _s.get("PROHIBIDO", PROHIBIDO)
SECRETO = re.compile(r"^#{1,6}\s.*\b(secretos?|notas? del m[aá]ster|solo m[aá]ster|spoilers?|lo que no saben)\b", re.I)


def limpiar_ficha(texto: str) -> str:
    """Quita los apartados de secretos (desde su título hasta el siguiente título del mismo nivel o superior)."""
    salida, saltar_nivel = [], None
    for linea in texto.split("\n"):
        m = re.match(r"^(#{1,6})\s", linea)
        if m and saltar_nivel is not None and len(m.group(1)) <= saltar_nivel:
            saltar_nivel = None
        if m and SECRETO.match(linea):
            saltar_nivel = len(m.group(1))
            continue
        if saltar_nivel is None:
            salida.append(linea)
    texto = "\n".join(salida)                                    # y los párrafos marcados «SOLO MÁSTER.»
    texto = "\n\n".join(p for p in re.split(r"\n\s*\n", texto) if not re.match(r"\s*(\*\*)?solo m[aá]ster", p, re.I))
    return sustituir(texto)


def sustituir(texto: str) -> str:
    for viejo, nuevo in SUSTITUCIONES.items():
        texto = texto.replace(viejo, nuevo)
    return texto


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault", default="/mnt/data/webdav/Obsidian/Obsidian")
    args = ap.parse_args()
    origen = Path(args.vault) / "0300-Rol y Ocio 🎲/Partidas/AD&D/Aethelgard"
    aeth = DESTINO / "AD&D/Aethelgard"
    if DESTINO.exists():
        shutil.rmtree(DESTINO)
    (aeth / "Mapas/Fichas").mkdir(parents=True)

    datos = json.loads((origen / "Mapas/aethelgard-hex.json").read_text(encoding="utf-8"))
    raices = [m for m in datos["mapas"] if not m.get("padre")]
    uids = {m["uid"] for m in raices}
    for m in raices:
        m["enlaces"] = {k: v for k, v in m["enlaces"].items() if v in uids}
    continente = raices[0]
    saloburgo = next((k for k, t in continente["textos"].items() if t.lower().startswith("saloburgo")), None)
    c, r = map(int, saloburgo.split(",")) if saloburgo else (0, 0)
    datos.update({"mapas": raices, "grupos": [{"id": "g1", "nombre": "Grupo de ejemplo", "color": "#C33B24", "mr": 12,
                                                "forzada": False, "mapa": continente["uid"], "c": c, "r": r}]})
    for k in ("viaje", "centrar", "grupo"):
        datos.pop(k, None)
    (aeth / "Mapas/aethelgard-hex.json").write_text(json.dumps(datos, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    prefijos = tuple(m["prefijo"] + " " for m in raices)
    n = 0
    for f in sorted((origen / "Mapas/Fichas").glob("*.md")):
        if f.stem.startswith(prefijos) and "·" not in f.stem:        # solo hexes de los mapas raíz, sin subregiones
            (aeth / "Mapas/Fichas" / f.name).write_text(limpiar_ficha(f.read_text(encoding="utf-8")), encoding="utf-8")
            n += 1
    (aeth / "Encuentros").mkdir()
    for f in sorted((origen / "Encuentros").glob("*.md")):
        (aeth / "Encuentros" / f.name).write_text(sustituir(f.read_text(encoding="utf-8")), encoding="utf-8")
    (aeth / "Bestiario").mkdir()
    sys.path.insert(0, str(RAIZ / "modulos/hexmapa"))
    import mundos
    (aeth / "Calendario.json").write_text(json.dumps(mundos.CALENDARIO_AETHELGARD, ensure_ascii=False, indent=1), encoding="utf-8")   # calendario del mundo de ejemplo
    shutil.copytree(RAIZ / "sistemas/AD&D 2e", aeth / "Sistema")      # su copia del sistema de juego (cada mundo lleva la suya)
    (aeth / "MUNDO.md").write_text("---\nnombre: Aethelgard\nsistema: adnd2e\ndescripcion: Un continente de niebla, sal y fortines al borde de lo desconocido. Mundo de ejemplo de O.R.C.O.\n---\n\n# Aethelgard\n\nMundo de ejemplo: mapa del continente y de El Gris, tablas de encuentros por terreno y criaturas propias.\nCámbialo, bórralo o úsalo de plantilla para crear el tuyo.\n", encoding="utf-8")
    # Solo las criaturas originales de Aethelgard: las de manuales comerciales no se publican (ver tools/ejemplo_extra/Bestiario/LEEME.md).
    # Un .md por criatura: las fichas del vault si ya las tiene; si no, se sacan de su JSON de Foundry.
    sys.path.insert(0, str(RAIZ))
    from systems import bestiario, cargador, fichas
    hoja = cargador.leer(RAIZ / "sistemas/AD&D 2e")["sheets"]["criatura"]
    en_md = [p for p in sorted((origen / "Bestiario").glob("*.md")) if fichas.es_ficha(p) and p.stem in CRIATURAS_PROPIAS]
    if en_md:
        for p in en_md:
            (aeth / "Bestiario" / p.name).write_text(sustituir(p.read_text(encoding="utf-8")), encoding="utf-8")
    else:
        propias = json.loads((origen / "Bestiario/bestiario_es.json").read_text(encoding="utf-8"))
        propias = [c for c in propias if c["nombre"] in CRIATURAS_PROPIAS]
        (aeth / "Bestiario" / bestiario.JSON).write_text(json.dumps(propias, ensure_ascii=False), encoding="utf-8")
        bestiario.migrar(aeth / "Bestiario", hoja)
        (aeth / "Bestiario" / bestiario.JSON).unlink()
    shutil.copytree(Path(__file__).parent / "ejemplo_extra/Bestiario", aeth / "Bestiario", dirs_exist_ok=True)   # plantilla y LEEME

    camp = aeth / "Campañas/El vado de las sales"
    camp.mkdir(parents=True)
    (camp / "CAMPANA.md").write_text("""---
tipo: campaña
mundo: Aethelgard
hexmapa_grupos:
- g1
hexmapa_dia: 1
hexmapa_mes: 1
hexmapa_anio: 1
hexmapa_clima: temperate
---

# El vado de las sales — campaña de ejemplo

> Campaña de muestra de O.R.C.O. sobre el mapa de Aethelgard. Cámbiala, bórrala o úsala de plantilla.

**Pitch:** una caravana de sal tiene que cruzar de Saloburgo a Fortín del Este antes de que la niebla cierre el camino.

## Cómo está montada
- El grupo de ejemplo está en Saloburgo (mapa **Continente**, en el módulo Mapa).
- En el panel **Viaje** del mapa, esta campaña lleva la fecha y el clima; «Tirar el día», el clima y lo que se genera en el Mapa se apuntan en [[Diario de campaña]].
- [[SESION_ACTUAL]] · [[PJS]] · [[PNJS]]
""", encoding="utf-8")
    (camp / "SESION_ACTUAL.md").write_text("# Sesión actual\n\n> [!INFO] Dónde estamos\n> El grupo sale de Saloburgo con dos carros de sal.\n\n## Escenas\n- [ ] Contratar a un guía en Saloburgo\n- [ ] El vado crecido\n- [ ] Algo sigue a la caravana\n", encoding="utf-8")
    (camp / "PJS.md").write_text("# Personajes\n\n| PJ | Clase | Nivel | MR |\n|---|---|---|---|\n| (por crear) | | 1 | 12 |\n", encoding="utf-8")
    (camp / "PNJS.md").write_text("# PNJ\n\n- **Mara la salinera**: dueña de la caravana; paga bien y pregunta poco.\n- **El guía tuerto**: conoce los vados; no habla de lo que vio en la Bruma.\n", encoding="utf-8")
    restos = [f"{f.relative_to(DESTINO)}: {m.group(0)}" for f in DESTINO.rglob("*") if f.is_file()
              for m in [PROHIBIDO.search(f.read_text(encoding="utf-8", errors="ignore"))] if m]
    if restos:
        raise SystemExit("Quedan nombres de la campaña en juego (añádelos a SUSTITUCIONES):\n  " + "\n  ".join(restos))
    print(f"ejemplo/: {len(raices)} mapas raíz, {n} fichas, {len(list((aeth / 'Encuentros').glob('*.md')))} tablas, campaña de muestra")


if __name__ == "__main__":
    main()
