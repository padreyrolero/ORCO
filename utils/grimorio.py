"""El grimorio de cada sistema (monstruos, conjuros, reglas): lo comparten todos los mundos de ese sistema y vive en la carpeta de
trabajo, en Grimorios/<id del sistema>/ (Monstruos/, Conjuros/, Reglas/ y Retratos/), no dentro del programa. Con ORCO_GRIMORIOS en
el .env, los grimorios viven en esa otra carpeta (por ejemplo, fuera del vault de Obsidian).

La primera vez que se usa un sistema, se copia ahí el grimorio que traiga el programa (resources/<id>/) con sus retratos
(static/img/monsters/<id>/), y las fichas pasan a apuntar a /grimorio/<id>/retratos/…. El programa conserva su copia.
"""
import os
import re
import shutil
from pathlib import Path

CARPETA = "Grimorios"
TIPOS = {"monsters": "Monstruos", "spells": "Conjuros", "rules": "Reglas"}
RETRATOS = "Retratos"
EXTENSIONES = {".jpeg", ".jpg", ".png", ".webp", ".gif", ".mp4", ".webm", ".mov"}
LEEME = """# Grimorio de {nombre}

El grimorio del sistema **{nombre}** (`{sid}`): lo comparten todos los mundos que juegan con este sistema.

- `Monstruos/`: una ficha `.md` por monstruo (salen en el bestiario de la Mesa junto a las criaturas propias de cada mundo).
- `Conjuros/` y `Reglas/`: una nota `.md` por conjuro o regla (pestañas de la Mesa).
- `Retratos/`: las imágenes de los monstruos del grimorio.

Las criaturas propias de un mundo van en la carpeta `Bestiario/` de ese mundo, no aquí.
"""


def base(raiz: Path | None) -> Path | None:
    """La carpeta de los grimorios: ORCO_GRIMORIOS si está en el .env; si no, Grimorios/ de la carpeta de trabajo."""
    propia = os.environ.get("ORCO_GRIMORIOS", "").strip()
    if propia:
        return Path(propia).expanduser()
    return Path(raiz) / CARPETA if raiz else None


def carpeta(raiz: Path | None, sid: str) -> Path:
    return base(raiz) / sid


def rutas(raiz: Path | None, sid: str) -> dict | None:
    """Las carpetas del grimorio para system["resources"], o None si ese sistema aún no tiene grimorio en la carpeta de trabajo."""
    if not sid or base(raiz) is None:
        return None
    c = carpeta(raiz, sid)
    if not c.is_dir():
        return None
    return {k: str(c / v) for k, v in TIPOS.items()}


def url_retratos(sid: str) -> str:
    return f"/grimorio/{sid}/retratos/"


def retrato(raiz: Path, sid: str, ruta: str) -> Path | None:
    base = (carpeta(raiz, sid) / RETRATOS).resolve()
    p = (base / ruta).resolve()
    if base not in p.parents or p.suffix.lower() not in EXTENSIONES or not p.is_file():
        return None
    return p


def asegurar(raiz: Path, sid: str, nombre: str, programa: Path) -> bool:
    """Si el sistema aún no tiene grimorio en la carpeta de trabajo, copia el del programa (con sus retratos). True si lo creó."""
    if base(raiz) is None:
        return False
    destino = carpeta(raiz, sid)
    origen = Path(programa) / "resources" / sid
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.exists():
        return False                                            # (si el programa no trae grimorio de ese sistema, se crea vacío)
    tmp = destino.with_name(destino.name + ".copiando")
    if tmp.exists():
        shutil.rmtree(tmp)
    for k, v in TIPOS.items():
        if origen.is_dir() and (origen / k).is_dir():
            shutil.copytree(origen / k, tmp / v)
        else:
            (tmp / v).mkdir(parents=True, exist_ok=True)
    (tmp / RETRATOS).mkdir(parents=True, exist_ok=True)
    img = Path(programa) / "static" / "img" / "monsters" / sid
    viejo = re.compile(r"^(portrait_path:\s*)['\"]?/static/img/monsters/" + re.escape(sid) + r"/([^'\"\n]+)['\"]?\s*$", re.M)
    for md in (tmp / TIPOS["monsters"]).rglob("*.md"):
        try:
            texto = md.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        m = viejo.search(texto)
        if not m or not (img / m.group(2)).is_file():
            continue
        if not (tmp / RETRATOS / m.group(2)).exists():
            shutil.copy2(img / m.group(2), tmp / RETRATOS / m.group(2))
        md.write_text(viejo.sub(lambda x: x.group(1) + url_retratos(sid) + x.group(2), texto, count=1), encoding="utf-8")
    (tmp / "LEEME.md").write_text(LEEME.format(nombre=nombre or sid, sid=sid), encoding="utf-8")
    tmp.rename(destino)
    return True
