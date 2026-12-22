"""La carpeta de trabajo de O.R.C.O.: la carpeta madre de la que cuelgan todos los mundos.

Se puede elegir desde la pantalla de mundos y se recuerda entre arranques (instance/carpeta_trabajo.json). El valor de
ORCO_CAMPANAS en .env solo es el inicial: lo que se elige en la pantalla manda. Solo biblioteca estándar, sin Flask.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

AJUSTE = Path(__file__).resolve().parents[1] / "instance" / "carpeta_trabajo.json"
MAX_CARPETAS = 500
PROHIBIDOS = re.compile(r'[\\/:*?"<>|\x00-\x1f]')


def guardada() -> Path | None:
    """La carpeta elegida en la pantalla de mundos, si sigue existiendo."""
    try:
        ruta = Path(json.loads(AJUSTE.read_text(encoding="utf-8")).get("ruta", ""))
    except (OSError, ValueError, AttributeError):
        return None
    return ruta if str(ruta) not in ("", ".") and ruta.is_dir() else None


def guardar(ruta: Path) -> None:
    AJUSTE.parent.mkdir(parents=True, exist_ok=True)
    AJUSTE.write_text(json.dumps({"ruta": str(ruta)}, ensure_ascii=False), encoding="utf-8")


def comprobar(ruta) -> Path:
    """La ruta como carpeta absoluta y usable (existe y se puede leer y escribir), o ValueError con el motivo."""
    if not str(ruta or "").strip():
        raise ValueError("falta la carpeta")
    p = Path(str(ruta)).expanduser()
    if not p.is_absolute():
        raise ValueError("la ruta tiene que ser absoluta")
    p = p.resolve()
    if not p.is_dir():
        raise ValueError("esa carpeta no existe")
    if not os.access(p, os.R_OK | os.W_OK | os.X_OK):
        raise ValueError("no tengo permiso para leer y escribir en esa carpeta")
    return p


def raices() -> list[dict]:
    """Sitios desde los que empezar a explorar: la carpeta personal y, en Windows, las unidades; en Linux, /mnt y /media si hay."""
    salida = [{"nombre": "Carpeta personal", "ruta": str(Path.home())}]
    if os.name == "nt":
        salida += [{"nombre": f"{c}:", "ruta": f"{c}:\\"} for c in "CDEFGHIJKLMNOPQRSTUVWXYZ" if Path(f"{c}:\\").exists()]
    else:
        salida += [{"nombre": p, "ruta": p} for p in ("/Volumes", "/mnt", "/media") if Path(p).is_dir()]
    return salida


def _es_mundo(p: Path) -> bool:
    """Lo mismo que reconoce modulos/hexmapa/mundos.py: un MUNDO.md o un mapa Mapas/*-hex.json."""
    return (p / "MUNDO.md").is_file() or (p / "Mapas").is_dir() and any((p / "Mapas").glob("*-hex.json"))


def subcarpetas(ruta) -> dict:
    """Las subcarpetas de `ruta` (sin las ocultas) para el explorador, marcando cuáles son un mundo o contienen mundos."""
    p = Path(str(ruta)).expanduser().resolve()
    if not p.is_dir():
        raise ValueError("esa carpeta no existe")
    hijos, recortado = [], False
    try:
        candidatos = sorted((x for x in p.iterdir() if x.is_dir() and not x.name.startswith(".")), key=lambda x: x.name.lower())
    except OSError as e:
        raise ValueError(f"no se puede abrir: {e.strerror or e}")
    for x in candidatos:
        if len(hijos) >= MAX_CARPETAS:
            recortado = True
            break
        try:
            mundos = sum(1 for y in x.iterdir() if y.is_dir() and not y.name.startswith(".") and _es_mundo(y))
            hijos.append({"nombre": x.name, "ruta": str(x), "es_mundo": _es_mundo(x), "mundos": mundos})
        except OSError:
            hijos.append({"nombre": x.name, "ruta": str(x), "es_mundo": False, "mundos": 0, "sin_acceso": True})
    padre = p.parent if p.parent != p else None
    return {"ruta": str(p), "padre": str(padre) if padre else None, "carpetas": hijos, "recortado": recortado,
            "es_mundo": _es_mundo(p), "escribible": os.access(p, os.W_OK | os.X_OK), "raices": raices()}


def crear(ruta, nombre: str) -> Path:
    """Crea una carpeta nueva dentro de `ruta` (para estrenar una carpeta de trabajo)."""
    limpio = re.sub(r"\s+", " ", PROHIBIDOS.sub(" ", str(nombre or ""))).strip(" .")[:80]
    if not limpio:
        raise ValueError("la carpeta necesita un nombre")
    base = comprobar(ruta)
    nueva = base / limpio
    if nueva.exists():
        raise ValueError("ya existe algo con ese nombre")
    nueva.mkdir()
    return nueva


def abrir_en_sistema(ruta: Path) -> None:
    """Abre la carpeta en el explorador de archivos de este ordenador (solo tiene sentido si el servidor es tu ordenador)."""
    if sys.platform.startswith("win"):
        os.startfile(str(ruta))                                   # noqa: solo existe en Windows
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(ruta)])
    else:
        subprocess.Popen(["xdg-open", str(ruta)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
