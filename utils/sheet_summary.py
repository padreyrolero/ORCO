"""Resumen de ficha según el sistema, listo para mostrar en el móvil.

Devuelve {"title", "subtitle", "sections": [{"title", "items": [{"label", "value", "roll"?, "target"?, "title"?}]}]}.
Los items con «roll» se pueden pulsar para tirar ese dado; «target» indica con qué se compara (>= o <=).
"""
import re

ADND2E_FAMILY = {"adnd2e", "darksun", "greyhawk", "forgotten_realms", "ravenloft_adnd"}
_DADO_SIMPLE = re.compile(r"^\d*d\d+([+-]\d+)?$", re.I)


def _v(meta, *keys, default=""):
    for k in keys:
        val = meta.get(k)
        if val not in (None, "", [], {}):
            return val
    return default


def _num(x):
    try:
        return int(str(x).strip())
    except (TypeError, ValueError):
        return None


def _item(label, value, roll=None, target=None, title=None):
    it = {"label": label, "value": "" if value is None else str(value)}
    if roll:
        it["roll"] = roll
    if target:
        it["target"] = target
    if title:
        it["title"] = title
    return it


def _section(title, items):
    items = [i for i in items if i["value"] != "" or i.get("roll")]
    return {"title": title, "items": items} if items else None


def _dado_dano(texto):
    """De «1d6/1d6» o «1d8+2 (a una mano)» saca la primera expresión de daño que se pueda tirar."""
    for trozo in re.split(r"[/;,(]", str(texto or "")):
        t = trozo.strip().replace(" ", "")
        if _DADO_SIMPLE.match(t):
            return t
    return None


def _mod5e(score):
    n = _num(score)
    return None if n is None else (n - 10) // 2


def _signed(n):
    return f"+{n}" if n >= 0 else str(n)


def _adnd2e(meta):
    sections = [
        _section("Personaje", [_item("Clase", _v(meta, "clase")), _item("Nivel", _v(meta, "nivel")), _item("Raza", _v(meta, "raza")),
                               _item("Alineamiento", _v(meta, "alineamiento"))]),
        _section("Características", [_item(n, _v(meta, k)) for n, k in
                                     (("FUE", "fue"), ("DES", "des"), ("CON", "con"), ("INT", "int"), ("SAB", "sab"), ("CAR", "car"))]),
        _section("Combate", [_item("CA", _v(meta, "ca")), _item("PG máx.", _v(meta, "hp_max")),
                             _item("THAC0", _v(meta, "thac0"), roll="1d20", title="Tirada de ataque (THAC0)")]),
    ]
    sv = []
    for etiqueta, k in (("Parálisis, veneno o muerte", "st_muerte"), ("Petrificación o polimorfia", "st_petrificacion"),
                        ("Varitas", "st_varita"), ("Aliento", "st_aliento"), ("Conjuros", "st_conjuros")):
        n = _num(_v(meta, k))
        sv.append(_item(etiqueta, n if n is not None else "", roll="1d20" if n is not None else None,
                        target={"op": ">=", "value": n} if n is not None else None, title=f"Salvación: {etiqueta}"))
    sections.append(_section("Salvaciones (d20 ≥ valor)", sv))
    armas = []
    for a in (meta.get("armas_combate") or []):
        if isinstance(a, dict) and a.get("arma"):
            dano = a.get("dano_pm_g") or ""
            armas.append(_item(a["arma"], dano or "—", roll=_dado_dano(dano), title=f"Daño: {a['arma']}"))
    sections.append(_section("Armas (pulsa para tirar el daño)", armas))
    sections.append(_section("Otros", [_item("Pericias", _v(meta, "pericias")), _item("Conjuros", _v(meta, "conjuros"))]))
    return sections


def _dnd5e(meta):
    nivel = _num(_v(meta, "nivel")) or 1
    prof = 2 + (nivel - 1) // 4
    mods = {k: _mod5e(_v(meta, k)) for k in ("fue", "des", "con", "int", "sab", "car")}
    chars = []
    for n, k in (("FUE", "fue"), ("DES", "des"), ("CON", "con"), ("INT", "int"), ("SAB", "sab"), ("CAR", "car")):
        m = mods[k]
        chars.append(_item(n, f"{_v(meta, k)} ({_signed(m)})" if m is not None else _v(meta, k),
                           roll=f"1d20{_signed(m)}" if m is not None else None, title=f"Prueba de {n}"))
    ini = _num(_v(meta, "bonus_iniciativa"))
    if ini is None:
        ini = mods["des"]
    return [
        _section("Personaje", [_item("Clase", _v(meta, "clase")), _item("Nivel", _v(meta, "nivel")), _item("Raza", _v(meta, "raza")),
                               _item("Alineamiento", _v(meta, "alineamiento"))]),
        _section("Combate", [_item("CA", _v(meta, "ca")), _item("PG máx.", _v(meta, "hp_max")), _item("Competencia", _signed(prof)),
                             _item("Iniciativa", _signed(ini) if ini is not None else "", roll=f"1d20{_signed(ini)}" if ini is not None else None,
                                   title="Iniciativa")]),
        _section("Características (pulsa para tirar)", chars),
    ]


def _mothership(meta):
    def stat(label, key, titulo):
        n = _num(_v(meta, key))
        return _item(label, n if n is not None else "", roll="1d100" if n is not None else None,
                     target={"op": "<=", "value": n} if n is not None else None, title=titulo)
    return [
        _section("Tripulante", [_item("Clase", _v(meta, "clase")), _item("Nave", _v(meta, "nave"))]),
        _section("Estado", [_item("Vida", f"{_v(meta, 'hp', default=_v(meta, 'hp_max'))}/{_v(meta, 'hp_max')}" if _v(meta, "hp_max") != "" else ""),
                            _item("Estrés máx.", _v(meta, "max_stress", "estres_max"))]),
        _section("Características (d100 ≤ valor)", [stat("Velocidad", "velocidad", "Prueba de Velocidad"), stat("Fuerza", "fuerza", "Prueba de Fuerza"),
                                                    stat("Intelecto", "intelecto", "Prueba de Intelecto"), stat("Combate", "combate", "Prueba de Combate")]),
        _section("Salvaciones (d100 ≤ valor)", [stat("Cordura", "salvada_cordura", "Salvación de Cordura"), stat("Miedo", "salvada_miedo", "Salvación de Miedo"),
                                                stat("Cuerpo", "salvada_cuerpo", "Salvación de Cuerpo")]),
    ]


def _monstruo(meta):
    dano = _v(meta, "daño", "dano", "dmg")
    return [
        _section("Combate", [_item("CA", _v(meta, "ca", "ac")), _item("PG", _v(meta, "hp", "dg")), _item("THAC0", _v(meta, "thac0"), roll="1d20" if _v(meta, "thac0") != "" else None, title="Tirada de ataque"),
                             _item("Ataques", _v(meta, "ataques")), _item("Daño", dano, roll=_dado_dano(dano), title="Daño"),
                             _item("Movimiento", _v(meta, "movimiento", "velocidad"))]),
        _section("Otros", [_item("Alineamiento", _v(meta, "alineamiento")), _item("Tamaño", _v(meta, "tamaño")), _item("PX", _v(meta, "px"))]),
    ]


def _texto(v):
    if v is None:
        return ""
    if isinstance(v, (list, tuple)):
        return ", ".join(_texto(x) for x in v if _texto(x))
    return str(v).strip()


def desde_esquema(hoja, meta, cars=None):
    """La ficha completa a partir del esquema del sistema (sheets.pj del sistema del mundo): TODOS los campos, en su orden y
    con sus grupos; los vacíos salen como «—». Las tiradas se deducen del esquema: el campo con papel «ataque» (d20), las
    salvaciones (grupo «Salvaciones» o clave st_*: d20 ≥ valor) y, en las tablas, las columnas de daño (pulsar = tirar)."""
    meta = meta or {}
    roles = (hoja or {}).get("roles") or {}
    ataque = roles.get("ataque")
    secciones, orden = {}, []

    def sec(titulo):
        if titulo not in secciones:
            secciones[titulo] = []
            orden.append(titulo)
        return secciones[titulo]

    for f in (hoja or {}).get("fields", []):
        k, label, tipo = f.get("key"), f.get("label") or f.get("key"), f.get("type")
        if not k or k == "nombre":
            continue
        if tipo == "table":
            cols = f.get("columns") or []
            filas = [r for r in (meta.get(k) or []) if isinstance(r, dict) and any(_texto(r.get(c.get("key"))) for c in cols)]
            items = []
            for r in filas:
                primera = _texto(r.get(cols[0]["key"])) if cols else ""
                resto = [(c, _texto(r.get(c.get("key")))) for c in cols[1:]]
                valor = " · ".join(f"{c.get('label') or c.get('key')}: {v}" for c, v in resto if v)
                dano = next((v for c, v in resto if v and _dado_dano(v) and ("dano" in str(c.get("key")) or "daño" in str(c.get("key")))), "")
                it = _item(primera or "—", valor or "—", roll=_dado_dano(dano), title=f"Daño: {primera}" if dano else None)
                it["wide"] = True
                items.append(it)
            if not items:
                items = [{"label": "", "value": "", "wide": True}]
            secciones.setdefault(label, items)
            orden.append(label)
            continue
        valor = _texto(meta.get(k))
        grupo = f.get("group") or ("Notas" if tipo == "textarea" else "Personaje")
        roll = target = titulo = None
        if k == ataque and _num(valor) is not None:
            roll, titulo = "1d20", f"Tirada de ataque ({label})"
        elif (grupo == "Salvaciones" or str(k).startswith("st_")) and _num(valor) is not None:
            roll, target, titulo = "1d20", {"op": ">=", "value": _num(valor)}, f"Salvación: {label}"
        it = _item(label, valor, roll=roll, target=target, title=titulo)
        it["key"], it["type"] = k, tipo                          # el jugador puede pedir que se cambie (lo acepta el máster)
        if cars and k in cars:                                   # característica: su modificador al lado del valor
            from systems.caracteristicas import modificador
            m = modificador(cars[k], meta.get(k), cars.get("_tablas"))
            if m is not None:
                it["mod"] = ("+" if m > 0 else "−" if m < 0 else "±") + str(abs(m))
        if f.get("options"):
            it["options"] = [str(o) for o in f["options"]]
        if tipo == "textarea":
            it["wide"] = True
        sec(grupo).append(it)
    return [{"title": t, "items": secciones[t]} for t in orden if secciones.get(t)]


def summarize(system_id, meta, is_monster=False, hoja=None, cars=None):
    meta = meta or {}
    if hoja and not is_monster:                                  # PJ: la ficha completa sale del esquema del sistema del mundo
        return {"title": _v(meta, "nombre", "title"), "sections": desde_esquema(hoja, meta, cars)}
    if is_monster:
        secs = _monstruo(meta)
    elif system_id in ADND2E_FAMILY:
        secs = _adnd2e(meta)
    elif system_id == "dnd5e":
        secs = _dnd5e(meta)
    elif system_id == "mothership":
        secs = _mothership(meta)
    else:
        secs = [_section("Personaje", [_item("Clase", _v(meta, "clase")), _item("Nivel", _v(meta, "nivel")), _item("Raza", _v(meta, "raza"))])]
    return {"title": _v(meta, "nombre", "title"), "sections": [s for s in secs if s]}
