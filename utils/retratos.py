"""Retratos de las fichas del mundo (PJ, PNJ, criaturas del Bestiario): viven DENTRO del mundo, en Adjuntos/Retratos/<carpeta>/.

En la ficha se guarda `portrait_path: /mundo/retratos/<carpeta>/<fichero>`: una dirección que O.R.C.O. resuelve siempre al
mundo activo, así que el mundo se copia o se exporta con sus imágenes y todo lo que ya enseña retratos sigue funcionando.
Los retratos del grimorio del sistema (monstruos de serie) siguen en static/img; eso es del grimorio, no del mundo.
"""
import re
import shutil
from pathlib import Path

CARPETA = Path("Adjuntos") / "Retratos"
URL = "/mundo/retratos/"
EXTENSIONES = {".jpeg", ".jpg", ".png", ".webp", ".gif", ".mp4", ".webm", ".mov"}
VIEJO = re.compile(r"^/static/img/(players|monsters)/[^/]+/(?P<fichero>[^/]+)$")


def carpeta_de(mundo: dict, carpeta_ficha: str) -> Path:
    """Adjuntos/Retratos/<PJ|PNJ|Bestiario>/ del mundo (la crea)."""
    d = Path(mundo["ruta"]) / CARPETA / carpeta_ficha
    d.mkdir(parents=True, exist_ok=True)
    return d


def url_de(carpeta_ficha: str, fichero: str) -> str:
    return f"{URL}{carpeta_ficha}/{fichero}"


def ruta_de_url(mundo: dict, ruta: str) -> Path | None:
    """De «PJ/comerratas.jpeg» a la ruta del fichero dentro del mundo; None si intenta salir o no es una imagen/vídeo."""
    base = (Path(mundo["ruta"]) / CARPETA).resolve()
    p = (base / ruta).resolve()
    if base not in p.parents or p.suffix.lower() not in EXTENSIONES or not p.is_file():
        return None
    return p


def poner_en_ficha(md: Path, url: str) -> None:
    """Cambia (o añade) portrait_path en la cabecera de la ficha sin tocar nada más."""
    texto = md.read_text(encoding="utf-8")
    if re.search(r"^portrait_path:", texto, re.M):
        texto = re.sub(r"^portrait_path:.*$", f"portrait_path: {url}", texto, count=1, flags=re.M)
    elif texto.startswith("---\n"):
        texto = "---\nportrait_path: " + url + "\n" + texto[4:]
    else:
        texto = f"---\nportrait_path: {url}\n---\n\n" + texto
    md.write_text(texto, encoding="utf-8")


def migrar(mundo: dict, raiz_programa: Path, carpetas: dict[str, str]) -> int:
    """Las fichas del mundo cuyo retrato está aún en static/img del programa: se copia al mundo y se cambia la ficha.
    `carpetas` = {tipo: carpeta de fichas} (PJ, PNJ, Bestiario…). Devuelve cuántas fichas cambió."""
    cambiadas = 0
    for carpeta_ficha in carpetas.values():
        d = Path(mundo["ruta"]) / carpeta_ficha
        if not d.is_dir():
            continue
        for md in d.glob("*.md"):
            try:
                cab = re.match(r"^---\n(.*?)\n---", md.read_text(encoding="utf-8"), re.S)
            except (OSError, UnicodeDecodeError):
                continue
            m = re.search(r"^portrait_path:\s*['\"]?([^'\"\n]+)['\"]?\s*$", cab.group(1), re.M) if cab else None
            v = VIEJO.match(m.group(1).strip()) if m else None
            if not v:
                continue
            origen = raiz_programa / m.group(1).strip().lstrip("/")
            if not origen.is_file():
                continue
            destino = carpeta_de(mundo, carpeta_ficha) / v.group("fichero")
            if not destino.exists():
                shutil.copy2(origen, destino)
            poner_en_ficha(md, url_de(carpeta_ficha, v.group("fichero")))
            cambiadas += 1
    return cambiadas
