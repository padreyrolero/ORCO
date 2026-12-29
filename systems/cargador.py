"""Sistemas de juego como datos: `sistema.yaml` en una carpeta, en la biblioteca o dentro de cada mundo.

Dónde están:
  - Biblioteca de serie: `sistemas/<Nombre>/` en O.R.C.O. (viene con el programa).
  - Biblioteca del usuario: `<carpeta madre de mundos>/Sistemas/<Nombre>/` (las suyas; mandan sobre las de serie).
  - Copia del mundo: `<mundo>/Sistema/`. Cada mundo juega con su copia: cambiarla no toca a ningún otro mundo.

El fichero está en castellano y pensado para leerse; este módulo lo traduce al diccionario que usa el resto de la app
(las mismas claves que tenía `systems/registry.py`), así que la Mesa, las fichas y el asistente no cambian.
No depende de Flask.
"""
import copy
import os
import re
import shutil
from pathlib import Path

import yaml

from systems import caracteristicas

BASE_DIR = Path(__file__).resolve().parent.parent
SERIE = BASE_DIR / "sistemas"                      # biblioteca de serie
FICHERO = "sistema.yaml"
CARPETA_MUNDO = "Sistema"
FORMATO = 1

# tipos de campo: en el fichero (castellano) ↔ en la app
TIPOS = {"texto": "text", "numero": "number", "lista": "select", "texto_largo": "textarea", "tabla": "table",
         "calculado": "calc"}
TIPOS_INV = {v: k for k, v in TIPOS.items()}
ATRIBUTOS = {"clave": "key", "nombre": "label", "tipo": "type", "opciones": "options", "grupo": "group",
             "obligatorio": "required", "filas_min": "min_rows", "columnas": "columns", "papel": "role",
             "opciones_de": "options_from", "formula": "formula"}                 # lista: las opciones son la primera columna de esa tabla de referencia
# Papeles: lo que la Mesa necesita saber de una ficha, sea del sistema que sea (cada uno, en un campo como mucho)
PAPELES = {"vida_max": "vida máxima (PG, PV…)", "defensa": "defensa (CA…)", "ataque": "ataque (GAC0, bono…)",
           "dado_vida": "dado para tirar la vida (3d8+3)", "nivel": "nivel o dados de golpe", "px": "experiencia que da o tiene",
           "iniciativa": "modificador de iniciativa"}
# Tipos de ficha de serie y la carpeta del mundo donde van sus .md (un sistema puede añadir más)
TIPOS_FICHA = {"pj": ("Personaje jugador", "PJ"), "pnj": ("Personaje no jugador", "PNJ"), "criatura": ("Criatura", "Bestiario")}
ATRIBUTOS_INV = {v: k for k, v in ATRIBUTOS.items()}


class SistemaInvalido(ValueError):
    pass


class _EnLinea(dict):
    """Un campo o una columna: se escribe en una sola línea en el YAML ({clave: fue, nombre: FUE, tipo: numero})."""


class _ListaEnLinea(list):
    """Una lista corta (dados, opciones): en una sola línea ([d4, d6, d8])."""


# ───────────────────────────────── traducción fichero ↔ app
def _campo_a_app(c: dict, donde: str) -> dict:
    if not isinstance(c, dict) or not c.get("clave"):
        raise SistemaInvalido(f"{donde}: cada campo necesita «clave»")
    tipo = c.get("tipo", "texto")
    if tipo not in TIPOS:
        raise SistemaInvalido(f"{donde}: el campo «{c['clave']}» tiene un tipo desconocido ({tipo}); valen: {', '.join(TIPOS)}")
    campo = {}
    for k, v in c.items():
        if k == "tipo":
            campo["type"] = TIPOS[v]
        elif k == "columnas":
            campo["columns"] = [{"key": str(col.get("clave")), "label": str(col.get("nombre") or col.get("clave"))} for col in v or []]
        elif k in ATRIBUTOS:
            campo[ATRIBUTOS[k]] = v
    campo.setdefault("type", TIPOS[tipo])
    campo.setdefault("label", str(c["clave"]))
    if campo["type"] == "calc":
        from systems import calculados
        from utils.formulas import FormulaInvalida
        if not str(campo.get("formula") or "").strip():
            raise SistemaInvalido(f"{donde}: el campo calculado «{c['clave']}» necesita «formula»")
        try:
            calculados.validar(str(campo["formula"]))
        except FormulaInvalida as e:
            raise SistemaInvalido(f"{donde}: campo «{c['clave']}»: {e}")
        campo["formula"] = str(campo["formula"]).strip()
    if "role" in campo and campo["role"] not in PAPELES:
        raise SistemaInvalido(f"{donde}: el campo «{c['clave']}» tiene un papel desconocido ({campo['role']}); valen: {', '.join(PAPELES)}")
    return campo


def _ficha_a_app(tipo: str, f: dict, origen: str) -> dict:
    if not re.fullmatch(r"[a-z0-9_]{1,30}", tipo):
        raise SistemaInvalido(f"{origen}: el tipo de ficha «{tipo}» tiene que ir en minúsculas y sin espacios")
    f = f or {}
    nombre_def, carpeta_def = TIPOS_FICHA.get(tipo, (tipo.capitalize(), tipo.capitalize()))
    campos = [_campo_a_app(c, f"{origen} (fichas.{tipo})") for c in f.get("campos") or []]
    claves = [c["key"] for c in campos]
    if len(claves) != len(set(claves)):
        repetidas = sorted({k for k in claves if claves.count(k) > 1})
        raise SistemaInvalido(f"{origen}: hay campos repetidos en la ficha «{tipo}»: {', '.join(repetidas)}")
    papeles = [c["role"] for c in campos if "role" in c]
    if len(papeles) != len(set(papeles)):
        raise SistemaInvalido(f"{origen}: en la ficha «{tipo}» hay un papel en dos campos: "
                              f"{', '.join(sorted({p for p in papeles if papeles.count(p) > 1}))}")
    carpeta = str(f.get("carpeta") or carpeta_def)
    if re.search(r'[\\/:*?"<>|]', carpeta) or carpeta.startswith("."):
        raise SistemaInvalido(f"{origen}: la carpeta de la ficha «{tipo}» no es un nombre de carpeta válido")
    return {"name": str(f.get("nombre") or nombre_def), "folder": carpeta, "fields": campos,
            "roles": {c["role"]: c["key"] for c in campos if "role" in c}}


def _campo_a_fichero(c: dict) -> dict:
    campo = _EnLinea()
    for k, v in c.items():
        if k == "type":
            campo["tipo"] = TIPOS_INV[v]
        elif k == "columns":
            campo["columnas"] = [_EnLinea(clave=col["key"], nombre=col["label"]) for col in v]
        elif k == "options":
            campo["opciones"] = _ListaEnLinea(v)
        elif k in ATRIBUTOS_INV:
            campo[ATRIBUTOS_INV[k]] = v
    return campo


def a_app(datos: dict, origen: str = "") -> dict:
    """Del sistema.yaml al diccionario de la app. Lanza SistemaInvalido con un mensaje legible si algo no cuadra."""
    if not isinstance(datos, dict):
        raise SistemaInvalido(f"{origen}: el fichero no es un sistema")
    sid = str(datos.get("id") or "").strip()
    if not re.fullmatch(r"[a-z0-9_]{1,40}", sid):
        raise SistemaInvalido(f"{origen}: «id» tiene que ser corto, en minúsculas y sin espacios (por ejemplo adnd2e)")
    fichas = datos.get("fichas") or {}
    if not isinstance(fichas, dict):
        raise SistemaInvalido(f"{origen}: «fichas» tiene que ser una lista de tipos (pj, pnj, criatura…)")
    hojas = {tipo: _ficha_a_app(str(tipo), f, origen) for tipo, f in fichas.items()}
    for tipo in TIPOS_FICHA:                                     # los tres de serie existen siempre (aunque sea sin campos)
        hojas.setdefault(tipo, _ficha_a_app(tipo, {}, origen))
    carpetas = [h["folder"].lower() for h in hojas.values()]
    if len(carpetas) != len(set(carpetas)):
        raise SistemaInvalido(f"{origen}: dos tipos de ficha usan la misma carpeta")
    campos = hojas["pj"]["fields"]
    ini, et, asis, pest = (datos.get(k) or {} for k in ("iniciativa", "etiquetas", "asistente", "pestanas"))
    nombre = str(datos.get("nombre") or sid)
    recursos = BASE_DIR / "resources" / sid                     # el grimorio (reglas, conjuros…) sigue yendo por sistema
    sistema = {
        "id": sid,
        "name": nombre,
        "short_name": str(datos.get("nombre_corto") or nombre),
        "description": str(datos.get("descripcion") or ""),
        "theme": str(datos.get("tema") or "orco"),
        "icon": str(datos.get("icono") or "🎲"),
        "header_title": str(datos.get("cabecera") or nombre),
        "initiative_ascending": ini.get("gana", "mayor") == "menor",
        "initiative_label": str(ini.get("etiqueta") or "Ini"),
        "hp_label": str(et.get("vida") or "PG"),
        "has_stress": bool(datos.get("estres", False)),
        "stress_label": str(et.get("estres") or "Estrés"),
        "tab_labels": {"monsters": str(pest.get("criaturas") or "Bestiario"), "spells": str(pest.get("conjuros") or "Conjuros"),
                       "rules": str(pest.get("reglas") or "Reglas")},
        "character_types": list(datos.get("tipos_personaje") or ["jugador", "monstruo"]),
        "rag_pdf_filter": str(asis.get("biblioteca") or sid),
        "tool_hints": {str(k): bool(v) for k, v in (datos.get("herramientas") or {}).items()} if isinstance(datos.get("herramientas"), dict) else {},
        "assistant_name": str(asis.get("nombre") or "Asistente"),
        "assistant_icon": str(asis.get("icono") or "🤖"),
        "player_fields": campos,
        "sheets": hojas,
        "resources": {k: str(recursos / k) for k in ("monsters", "spells", "rules", "players")},
        "dice": list(datos.get("dados") or []),
        "sistema_nombre": nombre,
    }
    try:                                                        # FUE, DES…: su tirada, su rango y su modificador
        sistema["caracteristicas"] = caracteristicas.normalizar(datos.get("caracteristicas"))
        sistema["caracteristicas_propias"] = "caracteristicas" in datos   # si no las trae (copias antiguas), se toman las de serie
    except caracteristicas.CaracteristicaInvalida as e:
        raise SistemaInvalido(f"{origen}: {e}")
    return sistema


def a_fichero(sistema: dict) -> dict:
    """Del diccionario de la app al sistema.yaml (para convertir los sistemas de antes y, más adelante, para el editor)."""
    datos = {
        "formato": FORMATO,
        "id": sistema["id"],
        "nombre": sistema["name"],
        "nombre_corto": sistema.get("short_name", sistema["name"]),
        "descripcion": sistema.get("description", ""),
        "tema": sistema.get("theme", "orco"),
        "icono": sistema.get("icon", "🎲"),
        "cabecera": sistema.get("header_title", sistema["name"]),
        "dados": _ListaEnLinea(sistema.get("dice") or ["d4", "d6", "d8", "d10", "d12", "d20", "d100"]),
        "iniciativa": {"gana": "menor" if sistema.get("initiative_ascending") else "mayor",
                       "etiqueta": sistema.get("initiative_label", "Ini")},
        "etiquetas": {"vida": sistema.get("hp_label", "PG"), "estres": sistema.get("stress_label", "Estrés")},
        "estres": bool(sistema.get("has_stress", False)),
        "pestanas": {"criaturas": sistema["tab_labels"]["monsters"], "conjuros": sistema["tab_labels"]["spells"],
                     "reglas": sistema["tab_labels"]["rules"]},
        "tipos_personaje": _ListaEnLinea(sistema.get("character_types", ["jugador", "monstruo"])),
        "asistente": {"nombre": sistema.get("assistant_name", "Asistente"), "icono": sistema.get("assistant_icon", "🤖"),
                      "biblioteca": sistema.get("rag_pdf_filter", sistema["id"])},
        "fichas": {tipo: {"nombre": h["name"], "carpeta": h["folder"], "campos": [_campo_a_fichero(c) for c in h["fields"]]}
                   for tipo, h in (sistema.get("sheets") or {"pj": {"name": "Personaje jugador", "folder": "PJ",
                                                                     "fields": sistema.get("player_fields", [])}}).items()},
    }
    if sistema.get("tool_hints"):                          # herramientas que el sistema sugiere a sus mundos (antorcha…)
        datos["herramientas"] = dict(sistema["tool_hints"])
    return datos


def _en_linea(v, clave=None):
    """Prepara los datos para volcar: cada campo y cada columna en una línea, y las listas cortas también."""
    if isinstance(v, dict):
        hijo = {k: _en_linea(x, k) for k, x in v.items()}
        return hijo
    if isinstance(v, list):
        if clave == "lista" and all(isinstance(x, dict) for x in v):       # las características, una por línea
            return [_EnLinea({k: x for k, x in c.items()}) for c in v]
        if clave in ("campos", "columnas"):
            return [_EnLinea({k: (_ListaEnLinea(x) if isinstance(x, list) and k == "opciones" else
                                  [_EnLinea(col) for col in x] if k == "columnas" else x) for k, x in c.items()}) for c in v]
        if all(not isinstance(x, (dict, list)) for x in v):
            return _ListaEnLinea(v)
        return [_en_linea(x) for x in v]
    return v


def volcar(datos: dict) -> str:
    """YAML legible: en el orden de arriba, con acentos y sin anclas."""
    datos = _en_linea(datos)
    class _Sin(yaml.SafeDumper):
        def ignore_aliases(self, data):
            return True
    _Sin.add_representer(_EnLinea, lambda d, v: d.represent_mapping("tag:yaml.org,2002:map", v.items(), flow_style=True))
    _Sin.add_representer(_ListaEnLinea, lambda d, v: d.represent_sequence("tag:yaml.org,2002:seq", v, flow_style=True))
    cabecera = ("# Sistema de juego de O.R.C.O. Se puede editar a mano o desde O.R.C.O.\n"
                "# «id» identifica el grimorio y las reglas de serie que usa (no lo cambies si no sabes para qué es).\n")
    return cabecera + yaml.dump(datos, Dumper=_Sin, allow_unicode=True, sort_keys=False, width=1000)


# ───────────────────────────────── lectura con caché por fecha
_cache: dict[str, tuple[float, dict]] = {}
_avisados: set = set()


def _avisar(clave, texto: str) -> None:
    """Un aviso por consola, una sola vez por fichero y versión (no en cada petición)."""
    if clave not in _avisados:
        _avisados.add(clave)
        print(f"O.R.C.O.: {texto}", flush=True)


def _version(carpeta: Path):
    try:
        return str(carpeta), (Path(carpeta) / FICHERO).stat().st_mtime
    except OSError:
        return str(carpeta), None


def leer(carpeta: Path) -> dict:
    """El sistema de una carpeta, ya traducido para la app (copia propia: se puede modificar sin tocar la caché)."""
    ruta = Path(carpeta) / FICHERO
    mtime = ruta.stat().st_mtime
    guardado = _cache.get(str(ruta))
    if not guardado or guardado[0] != mtime:
        try:
            datos = yaml.safe_load(ruta.read_text(encoding="utf-8"))
        except yaml.YAMLError as e:
            raise SistemaInvalido(f"{ruta}: el YAML no se puede leer ({e})")
        sistema = a_app(datos, str(ruta))
        guardado = (mtime, sistema)
        _cache[str(ruta)] = guardado
    return copy.deepcopy(guardado[1])


# ───────────────────────────────── biblioteca y copia del mundo
def carpetas_biblioteca(raiz_mundos: Path | None = None) -> list[Path]:
    """Carpetas de sistemas: primero las del usuario (mandan), luego las de serie."""
    bases = ([Path(raiz_mundos) / "Sistemas"] if raiz_mundos else []) + [SERIE]
    carpetas = []
    for base in bases:
        if base.is_dir():
            carpetas += sorted(p for p in base.iterdir() if not p.name.startswith(".") and (p / FICHERO).is_file())
    return carpetas


def biblioteca(raiz_mundos: Path | None = None) -> dict[str, dict]:
    """{id: sistema} de la biblioteca. Un sistema que no se puede leer se salta (y se avisa por consola)."""
    sistemas = {}
    for carpeta in carpetas_biblioteca(raiz_mundos):
        try:
            s = leer(carpeta)
        except (OSError, SistemaInvalido) as e:
            _avisar(_version(carpeta), f"sistema no válido, se ignora: {e}")
            continue
        sistemas.setdefault(s["id"], s)
    return sistemas


def entradas_biblioteca(raiz_mundos: Path | None = None) -> list[dict]:
    """Los sistemas de la biblioteca, cada uno por su carpeta (dos pueden compartir id: un «AD&D 2e casero» sigue las reglas
    de AD&D). «ref» los identifica: «serie:<carpeta>» o «tuya:<carpeta>»."""
    lista = []
    for carpeta in carpetas_biblioteca(raiz_mundos):
        origen = "serie" if carpeta.parent == SERIE else "tuya"
        try:
            s = leer(carpeta)
        except (OSError, SistemaInvalido) as e:
            _avisar(_version(carpeta), f"sistema no válido, se ignora: {e}")
            continue
        lista.append({"ref": f"{origen}:{carpeta.name}", "origen": origen, "carpeta": carpeta.name, "id": s["id"],
                      "nombre": s["name"], "nombre_corto": s["short_name"], "descripcion": s["description"],
                      "tipos": {t: h["name"] for t, h in s["sheets"].items()}})
    return lista


def carpeta_serie(sid: str) -> Path | None:
    """La carpeta del sistema de serie con ese id (sistemas/AD&D 2e para adnd2e), o None."""
    for c in carpetas_biblioteca(None):
        try:
            if (yaml.safe_load((c / FICHERO).read_text(encoding="utf-8")) or {}).get("id") == sid:
                return c
        except (OSError, yaml.YAMLError, AttributeError):
            continue
    return None


def carpeta_de(ref: str, raiz_mundos: Path | None = None) -> Path | None:
    """La carpeta de la biblioteca de una «ref» (serie:AD&D 2e, tuya:Mi sistema), o None si no existe."""
    origen, _, nombre = str(ref or "").partition(":")
    if not nombre or "/" in nombre or "\\" in nombre or nombre.startswith("."):
        return None
    base = SERIE if origen == "serie" else (Path(raiz_mundos) / "Sistemas" if raiz_mundos and origen == "tuya" else None)
    carpeta = base / nombre if base else None
    return carpeta if carpeta and (carpeta / FICHERO).is_file() else None


def _copiar(origen: Path, destino: Path) -> None:
    # Las tablas de referencia de serie no se copian: se leen de su sitio (y así las privadas mandan sobre ellas en el mundo).
    de_serie = SERIE.resolve() in Path(origen).resolve().parents or Path(origen).resolve() == SERIE.resolve()
    shutil.copytree(origen, destino, dirs_exist_ok=True, ignore=shutil.ignore_patterns("Tablas de referencia") if de_serie else None)
    for f in [destino, *destino.rglob("*")]:                       # mismos permisos que el resto del vault (WebDAV)
        os.chmod(f, 0o775 if f.is_dir() else 0o664)


def poner_nombre(carpeta: Path, nombre: str) -> None:
    """Cambia el «nombre» (y el corto) dentro del sistema.yaml de una copia: la biblioteca no debe tener dos con el mismo nombre."""
    ruta = Path(carpeta) / FICHERO
    datos = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    datos["nombre"] = nombre
    datos["nombre_corto"] = nombre[:30]
    ruta.write_text(volcar(datos), encoding="utf-8")


def asegurar_copia(carpeta_mundo: Path, sistema_id: str, raiz_mundos: Path | None = None, origen: Path | None = None) -> Path | None:
    """La carpeta Sistema/ del mundo; si no tiene, copia `origen` (una carpeta de la biblioteca) o, sin él, la primera de la
    biblioteca con ese id. None si no se puede."""
    destino = Path(carpeta_mundo) / CARPETA_MUNDO
    if (destino / FICHERO).is_file():
        return destino
    if origen is not None:
        _copiar(Path(origen), destino)
        return destino
    for carpeta in carpetas_biblioteca(raiz_mundos):
        try:
            if leer(carpeta)["id"] == sistema_id:
                _copiar(carpeta, destino)
                return destino
        except (OSError, SistemaInvalido):
            continue
    return None


def del_mundo(carpeta_mundo: Path) -> dict | None:
    """El sistema de la copia del mundo, o None si no tiene o no se puede leer."""
    carpeta = Path(carpeta_mundo) / CARPETA_MUNDO
    if not (carpeta / FICHERO).is_file():
        return None
    try:
        return leer(carpeta)
    except (OSError, SistemaInvalido) as e:
        _avisar(_version(carpeta), f"el sistema del mundo no se puede leer, se usa el de la biblioteca: {e}")
        return None
