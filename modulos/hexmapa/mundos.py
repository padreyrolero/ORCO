"""Mundos de O.R.C.O.: carpetas con su propio mapa, fichas, encuentros, bestiario y campañas, dentro de una carpeta madre.

La carpeta madre es ORCO_CAMPANAS (en .env). Un mundo es cualquier carpeta de dentro que tenga `Mapas/<algo>-hex.json`;
opcionalmente lleva un `MUNDO.md` con su nombre y su sistema de juego:

    ---
    nombre: Aethelgard
    sistema: adnd2e
    descripcion: Un continente de niebla y sal.
    ---

El mundo activo se guarda en instance/mundo_activo.json y lo comparten el Mapa, la Mesa y la pantalla de jugadores.
Este módulo no depende de Flask: lo usan el servidor de Hexmapa y las rutas de O.R.C.O.
"""
import json
import re
from pathlib import Path

import yaml

SISTEMAS = {"adnd2e": "AD&D 2.ª edición"}          # sistemas de juego disponibles; el mundo guarda el suyo
SISTEMA_DEFECTO = "adnd2e"
PROFUNDIDAD = 3                                      # hasta cuántos niveles de carpetas por debajo de la madre se buscan mundos
IGNORADAS = {".obsidian", ".trash", ".git", "__pycache__", "node_modules"}
SUBCARPETAS = ("Mapas", "Mapas/Fichas", "Encuentros", "Bestiario", "Campañas")
ESTADO = Path(__file__).resolve().parents[2] / "instance" / "mundo_activo.json"


def _frontmatter(ruta: Path) -> dict:
    try:
        texto = ruta.read_text(encoding="utf-8")
    except OSError:
        return {}
    m = re.match(r"^---\s*\n(.*?)\n---\s*(\n|$)", texto, re.S)
    try:
        datos = yaml.safe_load(m.group(1)) if m else {}
    except yaml.YAMLError:
        return {}
    return datos if isinstance(datos, dict) else {}


def _datos_de(carpeta: Path):
    """El JSON del mapa del mundo: el que lleva el nombre de la carpeta si hay varios."""
    candidatos = sorted((carpeta / "Mapas").glob("*-hex.json")) if (carpeta / "Mapas").is_dir() else []
    if not candidatos:
        return None
    por_nombre = [c for c in candidatos if c.name.lower().startswith(carpeta.name.lower())]
    return (por_nombre or candidatos)[0]


def _como_mundo(raiz: Path, carpeta: Path) -> dict | None:
    datos = _datos_de(carpeta)
    if datos is None:
        return None
    fm = _frontmatter(carpeta / "MUNDO.md")
    sistema = fm.get("sistema") if fm.get("sistema") in SISTEMAS else SISTEMA_DEFECTO
    return {"id": carpeta.relative_to(raiz).as_posix(), "nombre": str(fm.get("nombre") or carpeta.name),
            "sistema": sistema, "descripcion": str(fm.get("descripcion") or ""), "ruta": carpeta, "datos": datos}


def listar(raiz: Path) -> list[dict]:
    """Los mundos que hay bajo la carpeta madre, ordenados por nombre."""
    raiz, mundos = Path(raiz), []

    def buscar(carpeta: Path, nivel: int):
        if nivel > PROFUNDIDAD:
            return
        try:
            hijos = sorted(p for p in carpeta.iterdir() if p.is_dir() and p.name not in IGNORADAS and not p.name.startswith("."))
        except OSError:
            return
        for hijo in hijos:
            m = _como_mundo(raiz, hijo)
            if m:
                mundos.append(m)                          # un mundo no contiene otros: no se mira dentro
            elif not hijo.name.lower().startswith("archivo"):
                buscar(hijo, nivel + 1)

    if raiz.is_dir():
        buscar(raiz, 1)
    return sorted(mundos, key=lambda m: m["nombre"].lower())


def buscar_mundo(raiz: Path, id_: str) -> dict | None:
    return next((m for m in listar(raiz) if m["id"] == id_), None)


def activo(raiz: Path) -> dict | None:
    """El mundo activo: el guardado si sigue existiendo; si no, el primero que haya (o ninguno)."""
    mundos = listar(raiz)
    try:
        guardado = json.loads(ESTADO.read_text(encoding="utf-8")).get("id")
    except (OSError, ValueError):
        guardado = None
    return next((m for m in mundos if m["id"] == guardado), mundos[0] if mundos else None)


def fijar_activo(id_: str) -> None:
    ESTADO.parent.mkdir(parents=True, exist_ok=True)
    ESTADO.write_text(json.dumps({"id": id_}, ensure_ascii=False), encoding="utf-8")


def campanas_de(raiz: Path, mundo: dict) -> list[Path]:
    """Los CAMPANA.md de un mundo: los que declaran `mundo:` con su nombre (o id) y, si no declaran ninguno, los que están dentro de su carpeta."""
    raiz, resultado = Path(raiz), []
    for ruta in sorted(raiz.rglob("CAMPANA.md")):
        partes = ruta.relative_to(raiz).parts
        if any(p.lower().startswith("archivo") or p in IGNORADAS for p in partes):
            continue                                           # «Archivo 5e» y similares: campañas viejas
        declara = _frontmatter(ruta).get("mundo")
        if (str(declara) in (mundo["nombre"], mundo["id"])) if declara is not None else (mundo["ruta"] in ruta.parents):
            resultado.append(ruta)
    return resultado


def nombre_de_carpeta(nombre: str) -> str:
    """Un nombre de mundo válido como carpeta (sin barras, dos puntos ni caracteres que rompan en Windows)."""
    limpio = re.sub(r'[\\/:*?"<>|\x00-\x1f]', " ", str(nombre or ""))
    limpio = re.sub(r"\s+", " ", limpio).strip(" .")[:60]
    if not limpio:
        raise ValueError("el mundo necesita un nombre")
    return limpio


def crear(raiz: Path, nombre: str, sistema: str = SISTEMA_DEFECTO, descripcion: str = "") -> dict:
    """Crea la carpeta del mundo con su estructura, su MUNDO.md y un proyecto de mapa vacío. El primer mapa lo añade quien llama."""
    raiz = Path(raiz)
    if sistema not in SISTEMAS:
        raise ValueError("sistema desconocido")
    carpeta = raiz / nombre_de_carpeta(nombre)
    if carpeta.exists():
        raise ValueError("ya existe un mundo (o una carpeta) con ese nombre")
    for sub in SUBCARPETAS:
        (carpeta / sub).mkdir(parents=True)
    cabecera = yaml.safe_dump({"nombre": str(nombre).strip(), "sistema": sistema, "descripcion": descripcion.strip()},
                              allow_unicode=True, sort_keys=False)
    (carpeta / "MUNDO.md").write_text(f"---\n{cabecera}---\n\n# {str(nombre).strip()}\n\nNotas del mundo.\n", encoding="utf-8")
    (carpeta / "Bestiario/bestiario_es.json").write_text("[]\n", encoding="utf-8")
    (carpeta / "Mapas" / f"{carpeta.name}-hex.json").write_text(
        json.dumps({"formato": "hexmapa/2", "siguiente_uid": 0, "mapas": [], "grupos": []}, separators=(",", ":")), encoding="utf-8")
    return _como_mundo(raiz, carpeta)
