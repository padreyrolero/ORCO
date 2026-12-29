"""Reglas de AD&D 2e a partir de las tablas de referencia del sistema (notas Markdown), en vez de código.

`a_tablas(ns)` convierte los datos de siempre (los de `adnd2e_data.py`, o los completos del usuario) en tablas, y
`datos(sistema)` hace lo contrario: lee las tablas del sistema (serie < privadas < mundo, ver utils/tablas_referencia.py)
y devuelve los mismos nombres y funciones que `adnd2e_data` (RAZAS_ADND2E, FUE_DERIVADOS, gac0_para…), así que la ficha
imprimible y el formulario de creación de PJ no cambian. Si falta una tabla, se usa la de `adnd2e_data`.
"""
import re
from pathlib import Path
from types import SimpleNamespace

from utils import tablas_referencia as tr

SEP = " · "                                            # separador de listas dentro de una celda
CARS = [("FUE", "fue", "Fuerza"), ("DES", "des", "Destreza"), ("CON", "con", "Constitución"),
        ("INT", "int", "Inteligencia"), ("SAB", "sab", "Sabiduría"), ("CAR", "car", "Carisma")]
GRUPOS = ["Combatiente", "Sacerdote", "Pícaro", "Hechicero"]


def _lista(v) -> str:
    return SEP.join(str(x) for x in v) if v else "—"


def _de_lista(v) -> list:
    if v in (None, ""):
        return []
    return [x.strip() for x in str(v).split(SEP.strip()) if x.strip()]


def _mods(d: dict) -> str:
    return SEP.join(f"{k} {'+' if v > 0 else ''}{v}" for k, v in d.items()) if d else "—"


def _de_pares(v) -> dict:
    out = {}
    for parte in _de_lista(v):
        m = re.fullmatch(r"(.+?)\s+([+-]?\d+|sin límite)", parte)
        if m:
            out[m.group(1)] = None if m.group(2) == "sin límite" else int(m.group(2))
    return out


def _limites(d) -> str:
    if d is None:
        return "todas"
    return SEP.join(f"{k} {'sin límite' if v is None else v}" for k, v in d.items()) if d else "ninguna"


def _de_limites(v):
    if str(v).strip().lower() == "todas":
        return None
    if str(v).strip().lower() in ("ninguna", "", "—"):
        return {}
    return _de_pares(v)


# ───────────────────────────────── de los datos a tablas
def a_tablas(ns) -> dict:
    """{nombre: (descripción, columnas, filas)} a partir de un módulo o diccionario con los nombres de adnd2e_data."""
    g = ns if isinstance(ns, dict) else vars(ns)
    t = {}
    for corto, clave, nombre in CARS:
        datos, etq = g[f"{corto}_DERIVADOS"], g[f"{corto}_DERIVADOS_LABELS"]
        cols = list(etq)
        t[f"Ajustes de {nombre}"] = (f"Ajustes por {nombre} (en la ficha imprimible)", [nombre] + [etq[c] for c in cols],
                                     [[v] + [fila.get(c) for c in cols] for v, fila in sorted(datos.items())])
    gac0 = g["GAC0_POR_NIVEL"]
    niveles = sorted({n for d in gac0.values() for n in d})
    t["GAC0 por nivel"] = ("GAC0 según el nivel y el grupo de clase", ["Nivel"] + list(gac0),
                           [[n] + [gac0[gr].get(n) for gr in gac0] for n in niveles])
    pg = g["PG_INFO_POR_GRUPO"]
    t["Puntos de golpe por grupo"] = ("Dado de golpe y PG fijos tras el último nivel con dado",
                                      ["Grupo", "Dado", "Último nivel con dado", "PG por nivel después", "CON completo"],
                                      [[gr, i["dado"], i["corte"], i["bonus_tras_corte"], i["con_completo"]] for gr, i in pg.items()])
    t["Ajuste de PG por Constitución"] = ("Lo que suma la Constitución a cada dado de golpe", ["Constitución", "Ajuste"],
                                          [[v, m] for v, m in sorted(g["CON_MOD_PG"].items())])
    sa = g["SLOTS_ARMA_POR_GRUPO"]
    t["Casillas de arma por grupo"] = ("Pericias en armas al empezar y cada cuántos niveles se gana una",
                                       ["Grupo", "Iniciales", "Una más cada (niveles)"], [[gr, i["iniciales"], i["cada_niveles"]] for gr, i in sa.items()])
    t["Idiomas por Inteligencia"] = ("Idiomas adicionales según la Inteligencia", ["Inteligencia", "Idiomas"],
                                     [[f"{lo}-{hi}", n] for lo, hi, n in g["IDIOMAS_POR_INT"]])
    for clave, nombre in (("CONJUROS_SLOTS_MAGO", "mago"), ("CONJUROS_SLOTS_CLERIGO", "clérigo")):
        d = g[clave]
        largo = max(len(v) for v in d.values())
        t[f"Conjuros de {nombre} por nivel"] = (f"Conjuros que puede memorizar un {nombre} de cada nivel, por nivel de conjuro",
                                                ["Nivel"] + [str(i) for i in range(1, largo + 1)], [[n] + list(v) for n, v in sorted(d.items())])
    cl, px, hab, grp = g["CLASES_ADND2E"], g["REQUISITOS_PRIMARIOS_PX"], g["HABILIDADES_CLASE"], g["GRUPOS_PERICIA_POR_CLASE"]
    t["Clases"] = ("Clases: grupo, dado de golpe, requisitos y habilidades",
                   ["Clase", "Grupo", "Dado de golpe", "Requisito", "Requisito para +10 % PX", "Grupos de pericia", "Habilidades"],
                   [[c, i.get("grupo"), i.get("dado_golpe"), _mods(i.get("requisito") or {}).replace("+", ""), _mods(px.get(c) or {}).replace("+", ""),
                     _lista(grp.get(c)), _lista(hab.get(c))] for c, i in cl.items()])
    t["Clases que lanzan conjuros"] = ("De qué lista de conjuros tira cada clase, desde qué nivel y hasta qué nivel de conjuro",
                                       ["Clase", "Lista", "Desde nivel", "Nivel máx. de conjuro"],
                                       [[c, i.get("lista"), i.get("desde_nivel"), i.get("nivel_max_conjuro")] for c, i in g["CLASES_CONJURADORAS"].items()])
    t["Razas"] = ("Razas: ajustes de característica, infravisión, límites de nivel por clase y habilidades",
                  ["Raza", "Ajustes", "Infravisión", "Límites de nivel", "Habilidades"],
                  [[r, _mods(i.get("mods") or {}), i.get("infravision"), _limites(i.get("limites_nivel")), _lista(i.get("habilidades"))]
                   for r, i in g["RAZAS_ADND2E"].items()])
    t["Pericias"] = ("Pericias que no son de armas", ["Pericia", "Característica", "Modificador", "Casillas", "Grupo", "Descripción"],
                     [[p["nombre"], p["caract"], p["mod"], p["slots"], p["grupo"], p.get("descripcion")] for p in g["PERICIAS_NO_ARMA"]])
    etq, base, raza = g["PERICIAS_LADRON_LABELS"], g["PERICIAS_LADRON_BASE"], g["PERICIAS_LADRON_RAZA"]
    razas = list(raza)
    t["Habilidades de ladrón"] = ("Puntuación base (nivel 1) y ajustes por raza", ["Habilidad", "Base"] + razas,
                                  [[etq[k], base.get(k)] + [raza[r].get(k) for r in razas] for k in etq])
    des = g["_PERICIAS_LADRON_DESTREZA_TABLA"]
    t["Habilidades de ladrón por Destreza"] = ("Ajustes por Destreza (la primera y la última fila valen también por debajo y por encima)",
                                               ["Destreza"] + [etq[k] for k in etq], [[v] + [f.get(k) for k in etq] for v, f in sorted(des.items())])
    arm = g["PERICIAS_LADRON_ARMADURA"]
    t["Habilidades de ladrón por armadura"] = ("Ajustes por armadura", ["Armadura"] + [etq[k] for k in etq],
                                               [[a] + [f.get(k) for k in etq] for a, f in arm.items()])
    t["Armas"] = ("Armas para autocompletar las pericias en armas", ["Arma"], [[a] for a in g["ARMAS_ADND2E"]])
    t["Lista de conjuros"] = ("Conjuros que se pueden elegir al crear un personaje, por clase y nivel", ["Lista", "Nivel", "Conjuros"],
                              [[lista, n, _lista(c)] for lista, por_nivel in g["CONJUROS_ADND2E"].items() for n, c in sorted(por_nivel.items())])
    t["Alineamientos"] = ("Alineamientos", ["Alineamiento"], [[a] for a in g["ALINEAMIENTOS_ADND2E"]])
    return t


def escribir(tablas: dict, carpeta) -> list:
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    hechos = []
    for nombre, (desc, cols, filas) in tablas.items():
        (carpeta / f"{nombre}.md").write_text(tr.a_markdown(cols, filas, desc), encoding="utf-8")
        hechos.append(nombre)
    return hechos


# ───────────────────────────────── de las tablas a los datos
def _filas(t):
    return [{c: tr.valor(v) for c, v in zip(t["columnas"], f)} for f in t["filas"]]


def _sin_none(d: dict) -> dict:
    return {k: v for k, v in d.items() if v is not None}


def desde_tablas(tablas: dict, base) -> dict:
    """Los nombres de adnd2e_data reconstruidos desde las tablas; lo que no esté en las tablas, de `base`."""
    b = base if isinstance(base, dict) else vars(base)
    g = {k: v for k, v in b.items() if k.isupper() or k == "_PERICIAS_LADRON_DESTREZA_TABLA"}
    T = lambda n: tablas.get(n)
    for corto, clave, nombre in CARS:
        t = T(f"Ajustes de {nombre}")
        if t:
            etq = g[f"{corto}_DERIVADOS_LABELS"]
            inv = {v: k for k, v in etq.items()}
            g[f"{corto}_DERIVADOS"] = {int(f[nombre]): _sin_none({inv.get(c, c): v for c, v in f.items() if c != nombre}) for f in _filas(t)}
    if (t := T("GAC0 por nivel")):
        grupos = t["columnas"][1:]
        filas = _filas(t)
        g["GAC0_POR_NIVEL"] = {gr: {int(f["Nivel"]): f[gr] for f in filas if f.get(gr) is not None} for gr in grupos}
    if (t := T("Puntos de golpe por grupo")):
        g["PG_INFO_POR_GRUPO"] = {f["Grupo"]: {"dado": f["Dado"], "corte": f["Último nivel con dado"], "bonus_tras_corte": f["PG por nivel después"],
                                               "con_completo": str(f["CON completo"]).lower() in ("sí", "si", "true", "1")} for f in _filas(t)}
    if (t := T("Ajuste de PG por Constitución")):
        g["CON_MOD_PG"] = {int(f["Constitución"]): f["Ajuste"] for f in _filas(t)}
    if (t := T("Casillas de arma por grupo")):
        g["SLOTS_ARMA_POR_GRUPO"] = {f["Grupo"]: {"iniciales": f["Iniciales"], "cada_niveles": f["Una más cada (niveles)"]} for f in _filas(t)}
    if (t := T("Idiomas por Inteligencia")):
        out = []
        for f in t["filas"]:
            m = re.fullmatch(r"\s*(-?\d+)\s*-\s*(-?\d+)\s*", f[0])
            if m:
                out.append((int(m.group(1)), int(m.group(2)), tr.valor(f[1])))
        g["IDIOMAS_POR_INT"] = out
    for clave, nombre in (("CONJUROS_SLOTS_MAGO", "mago"), ("CONJUROS_SLOTS_CLERIGO", "clérigo")):
        if (t := T(f"Conjuros de {nombre} por nivel")):
            g[clave] = {int(f["Nivel"]): [f[c] or 0 for c in t["columnas"][1:]] for f in _filas(t)}
    if (t := T("Clases")):
        filas = _filas(t)
        g["CLASES_ADND2E"] = {f["Clase"]: {"grupo": f["Grupo"], "dado_golpe": f["Dado de golpe"], "requisito": _de_pares(f["Requisito"])} for f in filas}
        g["REQUISITOS_PRIMARIOS_PX"] = {f["Clase"]: _de_pares(f["Requisito para +10 % PX"]) for f in filas}
        g["GRUPOS_PERICIA_POR_CLASE"] = {f["Clase"]: _de_lista(f["Grupos de pericia"]) for f in filas}
        g["HABILIDADES_CLASE"] = {f["Clase"]: _de_lista(f["Habilidades"]) for f in filas}
    if (t := T("Clases que lanzan conjuros")):
        g["CLASES_CONJURADORAS"] = {f["Clase"]: _sin_none({"lista": f["Lista"], "desde_nivel": f["Desde nivel"],
                                                           "nivel_max_conjuro": f.get("Nivel máx. de conjuro")}) for f in _filas(t)}
    if (t := T("Razas")):
        g["RAZAS_ADND2E"] = {f["Raza"]: {"mods": _de_pares(f["Ajustes"]), "infravision": f["Infravisión"] or 0,
                                         "limites_nivel": _de_limites(f["Límites de nivel"]), "habilidades": _de_lista(f["Habilidades"])}
                             for f in _filas(t)}
    if (t := T("Pericias")):
        g["PERICIAS_NO_ARMA"] = [{"nombre": f["Pericia"], "caract": f["Característica"], "mod": f["Modificador"], "slots": f["Casillas"],
                                  "grupo": f["Grupo"], "descripcion": f["Descripción"] or ""} for f in _filas(t)]
    etq = g["PERICIAS_LADRON_LABELS"]
    inv = {v: k for k, v in etq.items()}
    if (t := T("Habilidades de ladrón")):
        filas, razas = _filas(t), t["columnas"][2:]
        g["PERICIAS_LADRON_BASE"] = {inv.get(f["Habilidad"], f["Habilidad"]): f["Base"] for f in filas}
        g["PERICIAS_LADRON_RAZA"] = {r: _sin_none({inv.get(f["Habilidad"], f["Habilidad"]): f[r] for f in filas}) for r in razas}
    if (t := T("Habilidades de ladrón por Destreza")):
        g["_PERICIAS_LADRON_DESTREZA_TABLA"] = {int(f["Destreza"]): _sin_none({inv.get(c, c): v for c, v in f.items() if c != "Destreza"}) for f in _filas(t)}
    if (t := T("Habilidades de ladrón por armadura")):
        g["PERICIAS_LADRON_ARMADURA"] = {f["Armadura"]: _sin_none({inv.get(c, c): v for c, v in f.items() if c != "Armadura"}) for f in _filas(t)}
    if (t := T("Armas")):
        g["ARMAS_ADND2E"] = [f[0] for f in t["filas"] if f[0].strip()]
    if (t := T("Lista de conjuros")):
        out = {}
        for f in _filas(t):
            out.setdefault(f["Lista"], {})[int(f["Nivel"])] = _de_lista(f["Conjuros"])
        g["CONJUROS_ADND2E"] = out
    if (t := T("Alineamientos")):
        g["ALINEAMIENTOS_ADND2E"] = [f[0] for f in t["filas"] if f[0].strip()]
    return g


def _con_funciones(g: dict) -> SimpleNamespace:
    """Los datos y las funciones de adnd2e_data, pero sobre estos datos."""
    ns = SimpleNamespace(**g)

    def gac0_para(grupo, nivel):
        tabla = ns.GAC0_POR_NIVEL.get(grupo)
        if not tabla:
            return None
        return tabla.get(max(min(tabla), min(max(tabla), int(nivel or 1))))

    def con_mod_pg(con):
        con = max(min(ns.CON_MOD_PG), min(max(ns.CON_MOD_PG), int(con or 10)))
        return ns.CON_MOD_PG[con]

    def derivados_caracteristica(tabla, valor):
        if not tabla:
            return {}
        valor = max(min(tabla), min(max(tabla), int(valor or 10)))
        return tabla.get(valor, {})

    def _destreza(des):
        t = ns._PERICIAS_LADRON_DESTREZA_TABLA
        if not t:
            return {}
        des = int(des or 13)
        return t[min(t)] if des <= min(t) else t[max(t)] if des >= max(t) else t.get(des, {})

    def calcular_pericias_ladron(raza, des, armadura):
        raza_adj = ns.PERICIAS_LADRON_RAZA.get(raza or "", {})
        des_adj = _destreza(des)
        arm = ns.PERICIAS_LADRON_ARMADURA.get(armadura or "Sin armadura", {})
        return {k: max(0, b + raza_adj.get(k, 0) + des_adj.get(k, 0) + arm.get(k, 0)) for k, b in ns.PERICIAS_LADRON_BASE.items()}

    def es_elegible_bono_px(clase, stats):
        req = ns.REQUISITOS_PRIMARIOS_PX.get(clase)
        if not req:
            return False
        for abbr, minimo in req.items():
            try:
                if int(stats.get(abbr) or 0) < minimo:
                    return False
            except (TypeError, ValueError):
                return False
        return True

    ns.DERIVADOS_LABELS = {"fue": ns.FUE_DERIVADOS_LABELS, "des": ns.DES_DERIVADOS_LABELS, "con": ns.CON_DERIVADOS_LABELS,
                           "int": ns.INT_DERIVADOS_LABELS, "sab": ns.SAB_DERIVADOS_LABELS, "car": ns.CAR_DERIVADOS_LABELS}
    for f in (gac0_para, con_mod_pg, derivados_caracteristica, calcular_pericias_ladron, es_elegible_bono_px):
        setattr(ns, f.__name__, f)
    def conjuros_disponibles(clase, nivel):
        grupo = (ns.CLASES_ADND2E.get(clase) or {}).get("grupo")
        tabla = ns.CONJUROS_SLOTS_MAGO if grupo == "Hechicero" else ns.CONJUROS_SLOTS_CLERIGO if grupo == "Sacerdote" else None
        if not tabla:
            return None
        return tabla.get(min(max(1, int(nivel or 1)), max(tabla)))

    def slots_arma_disponibles(grupo, nivel):
        info = ns.SLOTS_ARMA_POR_GRUPO.get(grupo)
        if not info:
            return None
        return info["iniciales"] + (max(1, int(nivel or 1)) - 1) // info["cada_niveles"]

    def idiomas_adicionales(int_score):
        int_score = int(int_score or 0)
        for lo, hi, n in ns.IDIOMAS_POR_INT:
            if lo <= int_score <= hi:
                return n
        return 5 if int_score > 16 else 0

    def slots_pericia_para_clase(pericia, clase):
        grupos = ns.GRUPOS_PERICIA_POR_CLASE.get(clase, ["General"])
        return pericia["slots"] if pericia["grupo"] in grupos else pericia["slots"] * 2

    for f in (conjuros_disponibles, slots_arma_disponibles, idiomas_adicionales, slots_pericia_para_clase):
        setattr(ns, f.__name__, f)
    return ns


def tablas_del(sistema: dict) -> dict:
    from systems.caracteristicas import tablas_de
    return tablas_de(sistema)


def datos(sistema: dict) -> SimpleNamespace:
    """Las reglas de AD&D del sistema (de sus tablas), con los mismos nombres y funciones que adnd2e_data."""
    from systems import adnd2e_data as base
    return _con_funciones(desde_tablas(tablas_del(sistema), base))


_antiguas = None


def tablas_antiguas() -> dict:
    """Si el usuario tiene sus tablas completas en el formato de antes (datos_locales/adnd2e_completo.py, que adnd2e_data
    carga al arrancar), esas mismas tablas convertidas en memoria, con origen «privada». {} si no las tiene."""
    global _antiguas
    if _antiguas is None:
        from systems import adnd2e_data as base
        _antiguas = {}
        if getattr(base, "_LOCAL", None) and base._LOCAL.is_file():
            for nombre, (desc, cols, filas) in a_tablas(base).items():
                _antiguas[nombre] = {"nombre": nombre, "descripcion": desc, "columnas": cols, "origen": "privada", "ruta": str(base._LOCAL),
                                     "filas": [[tr._texto(x) for x in f] for f in filas]}
    return _antiguas
