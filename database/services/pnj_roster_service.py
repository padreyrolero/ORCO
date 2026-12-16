import json
import re as _re
from pathlib import Path as _Path
from urllib.parse import quote as _quote

from extensions import db
from database.models.pnj_roster import PnjRosterEntry
from database.services.system_state_service import get_active_system_id
from systems import fichas as _fichas
from systems.registry import get_system
from utils.markdown_content import load_markdown_content, get_markdown_detail, parse_dg


def list_grimoire_pnjs(sistema: str = "adnd2e") -> list[dict]:
    """PNJs de campaña ya escritos a mano en el grimorio (frontmatter
    `pnj_campana: true`) — personajes con historia propia como Silas o
    Madre Salmuera, a diferencia de los generados al azar y guardados en
    PnjRosterEntry. Se devuelven con la misma forma que _entry_to_dict()
    para que el frontend los pinte igual, con id string "grimoire:<slug>"
    para distinguirlos de los ids enteros del roster."""
    system = get_system(sistema)
    monsters_dir = (system.get("resources") or {}).get("monsters")
    if not monsters_dir:
        return []

    result = []
    for meta in load_markdown_content(monsters_dir):
        if not meta.get("pnj_campana"):
            continue
        slug = meta["slug"]
        _, html = get_markdown_detail(monsters_dir, slug)
        stats = {}
        if meta.get("ca") is not None:
            stats["ca"] = meta["ca"]
        if meta.get("thac0") is not None:
            stats["thac0"] = meta["thac0"]
        result.append({
            "id": f"grimoire:{slug}",
            "slug": slug,
            "sistema": sistema,
            "nombre": meta.get("nombre", slug),
            "categoria": "PNJ de campaña",
            "dg": parse_dg(meta.get("dg")) or 1,
            "genero": "—",
            "stats": stats,
            "equipo": [],
            "rasgos": [],
            "descripcion": html or "",
            "notas": "",
            "portrait_path": meta.get("portrait_path"),
            "source": "grimoire",
        })
    return result


def get_grimoire_pnj(sistema: str, slug: str) -> dict | None:
    system = get_system(sistema)
    monsters_dir = (system.get("resources") or {}).get("monsters")
    if not monsters_dir:
        return None
    meta, html = get_markdown_detail(monsters_dir, slug)
    if not meta or not meta.get("pnj_campana"):
        return None
    stats = {}
    if meta.get("ca") is not None:
        stats["ca"] = meta["ca"]
    if meta.get("thac0") is not None:
        stats["thac0"] = meta["thac0"]
    return {
        "id": f"grimoire:{slug}",
        "slug": slug,
        "sistema": sistema,
        "nombre": meta.get("nombre", slug),
        "categoria": "PNJ de campaña",
        "dg": parse_dg(meta.get("dg")) or 1,
        "genero": "—",
        "stats": stats,
        "equipo": [],
        "rasgos": [],
        "descripcion": html or "",
        "notas": "",
        "portrait_path": meta.get("portrait_path"),
        "source": "grimoire",
    }


def list_roster(sistema: str = "adnd2e") -> list[PnjRosterEntry]:
    return (
        PnjRosterEntry.query
        .filter_by(sistema=sistema)
        .order_by(PnjRosterEntry.time_created.desc())
        .all()
    )


def get_roster_entry(entry_id: int) -> PnjRosterEntry | None:
    return PnjRosterEntry.query.get(entry_id)


def add_roster_entry(nombre: str, categoria_nombre: str, dg: int, genero: str,
                      stats: dict, equipo: list[str], rasgos: list[str] | None = None,
                      descripcion: str = "", notas: str = "",
                      sistema: str = "adnd2e") -> PnjRosterEntry:
    entry = PnjRosterEntry(
        sistema=sistema,
        nombre=nombre,
        categoria_nombre=categoria_nombre,
        dg=dg,
        genero=genero,
        stats_snapshot=json.dumps(stats or {}, ensure_ascii=False),
        equipo_snapshot=json.dumps(equipo or [], ensure_ascii=False),
        rasgos_snapshot=json.dumps(rasgos or [], ensure_ascii=False),
        descripcion=descripcion or "",
        notas=notas or "",
    )
    db.session.add(entry)
    db.session.commit()
    return entry


def update_roster_entry(entry_id: int, notas: str | None = None,
                         descripcion: str | None = None) -> PnjRosterEntry | None:
    entry = PnjRosterEntry.query.get(entry_id)
    if not entry:
        return None
    if notas is not None:
        entry.notas = notas
    if descripcion is not None:
        entry.descripcion = descripcion
    db.session.commit()
    return entry


def delete_roster_entry(entry_id: int) -> bool:
    entry = PnjRosterEntry.query.get(entry_id)
    if not entry:
        return False
    db.session.delete(entry)
    db.session.commit()
    return True


# ───────────────────────────────── PNJ del mundo: un .md por PNJ en su carpeta PNJ/
# Con un mundo activo, el roster son las fichas de PNJ/ (el esquema «pnj» de su sistema). Los PNJ guardados antes en la base de
# datos se pasan a fichas la primera vez (y se apunta cuáles, para no repetirlos); sin mundo activo se sigue usando la base.
_MIGRADOS = _Path(__file__).resolve().parents[2] / "instance" / "pnj_roster_migrados.json"
_CARACT = ("fue", "des", "con", "int", "sab", "car")


def mundo_pnj() -> tuple[dict, str] | None:
    """(sistema, carpeta PNJ del mundo) si hay un mundo activo; None si no."""
    sistema = get_system(get_active_system_id())
    carpeta = sistema.get("world_dirs", {}).get("pnj")
    return (sistema, carpeta) if carpeta else None


def _ficha_a_dict(sistema: dict, meta: dict, html: str) -> dict:
    nivel = meta.get(_fichas.papel(sistema, "pnj", "nivel", "nivel"))
    try:
        dg = int(str(nivel).split("+")[0]) if nivel not in (None, "") else 1
    except ValueError:
        dg = parse_dg(nivel) or 1
    equipo = [str(f.get("objeto") or next(iter(f.values()), "")) for f in meta.get("equipo") or [] if isinstance(f, dict)]
    return {"id": "pnj:" + _quote(meta["slug"], safe=""), "slug": meta["slug"], "sistema": sistema["id"],
            "nombre": meta.get("nombre", meta["slug"]), "categoria": meta.get("ocupacion") or "PNJ", "dg": dg,
            "genero": meta.get("genero") or "—", "stats": {k: meta[k] for k in _CARACT if meta.get(k) not in (None, "")},
            "equipo": [e for e in equipo if e], "rasgos": [r.strip() for r in str(meta.get("rasgos") or "").split(",") if r.strip()],
            "descripcion": html or "", "notas": meta.get("notas") or "", "portrait_path": meta.get("portrait_path"), "source": "mundo"}


def _datos_ficha(nombre, categoria, dg, genero, stats, equipo, rasgos, notas) -> dict:
    datos = {"nombre": nombre, "ocupacion": categoria, "nivel": str(dg), "genero": "" if genero == "aleatorio" else genero,
             "rasgos": ", ".join(str(r) for r in rasgos or []), "notas": notas or "",
             "equipo": [{"objeto": str(e), "notas": ""} for e in equipo or [] if str(e).strip()]}
    datos.update({k: v for k, v in (stats or {}).items() if k in _CARACT})
    return datos


def _ruta_libre(carpeta: str, nombre: str) -> _Path:
    """PNJ/<nombre>.md; si ya hay uno con ese nombre, «nombre (2)», «nombre (3)»…"""
    base = _fichas.nombre_fichero(nombre)
    ruta, n = _Path(carpeta) / f"{base}.md", 2
    while ruta.exists():
        ruta, n = _Path(carpeta) / f"{base} ({n}).md", n + 1
    return ruta


def migrar_de_la_base(sistema: dict, carpeta: str) -> int:
    """Los PNJ de la base de datos (de antes de las fichas) pasan a .md en este mundo, una sola vez cada uno."""
    try:
        hechos = set(json.loads(_MIGRADOS.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        hechos = set()
    hoja, n = sistema["sheets"]["pnj"], 0
    for e in list_roster(sistema["id"]):
        if e.id in hechos:
            continue
        datos = _datos_ficha(e.nombre, e.categoria_nombre, e.dg, e.genero, e.stats_dict(), e.equipo_lista(), e.rasgos_lista(), e.notas)
        _fichas.escribir(_ruta_libre(carpeta, e.nombre), hoja, datos, cuerpo=_re.sub(r"<[^>]+>", "", e.descripcion or ""))
        hechos.add(e.id)
        n += 1
    if n:
        _MIGRADOS.parent.mkdir(parents=True, exist_ok=True)
        _MIGRADOS.write_text(json.dumps(sorted(hechos)), encoding="utf-8")
        print(f"O.R.C.O.: {n} PNJ guardados pasados de la base de datos a fichas en {carpeta}", flush=True)
    return n


def listar_mundo(sistema: dict, carpeta: str) -> list[dict]:
    migrar_de_la_base(sistema, carpeta)
    hoja = sistema["sheets"]["pnj"]
    salida = []
    for meta in _fichas.listar(carpeta, hoja):
        salida.append(_ficha_a_dict(sistema, meta, _fichas.detalle(carpeta, meta["slug"], hoja)[1]))
    return salida


def obtener_mundo(sistema: dict, carpeta: str, slug: str) -> dict | None:
    meta, html = _fichas.detalle(carpeta, slug, sistema["sheets"]["pnj"])
    return _ficha_a_dict(sistema, meta, html) if meta else None


def guardar_mundo(sistema: dict, carpeta: str, nombre, categoria, dg, genero, stats, equipo, rasgos, descripcion, notas) -> dict:
    ruta = _ruta_libre(carpeta, nombre)
    _fichas.escribir(ruta, sistema["sheets"]["pnj"], _datos_ficha(nombre, categoria, dg, genero, stats, equipo, rasgos, notas),
                     cuerpo=descripcion or "")
    return obtener_mundo(sistema, carpeta, ruta.stem)


def actualizar_mundo(sistema: dict, carpeta: str, slug: str, notas=None, descripcion=None) -> dict | None:
    ruta = _fichas.ruta_de(carpeta, slug)
    if ruta is None or not ruta.is_file():
        return None
    _fichas.escribir(ruta, sistema["sheets"]["pnj"], {} if notas is None else {"notas": notas}, cuerpo=descripcion)
    return obtener_mundo(sistema, carpeta, slug)


def borrar_mundo(carpeta: str, slug: str) -> bool:
    ruta = _fichas.ruta_de(carpeta, slug)
    if ruta is None or not ruta.is_file():
        return False
    ruta.unlink()
    return True
