"""Características de un sistema (FUE, DES… o lo que el sistema quiera): su tirada, su rango y su modificador.

En el sistema.yaml:

    caracteristicas:
      tirada: 3d6                  # para todas, salvo que una diga otra («4d6kh3» = 4d6 quedándose con los 3 más altos)
      min: 3
      max: 18
      modificador: "(valor - 10) // 2"          # fórmula con «valor»…
      # modificador: {"3": -3, "4-5": -2, "6-8": -1, "9-12": 0, "13-15": 1, "16-17": 2, "18": 3}   # …o por tramos
      # modificador: {tabla: Ajustes de Fuerza, columna: Prob. golpe}  # …o una columna de una tabla de referencia
      lista:
      - {clave: fue, nombre: Fuerza, corto: FUE}
      - {clave: des, nombre: Destreza, corto: DES, tirada: 4d6kh3}

La clave de cada característica es la del campo numérico de las fichas (pj, pnj, criatura) que guarda su valor.
"""
import re

from utils import dice, formulas

LIMITE = 100                                   # ningún valor de característica pasa de aquí


class CaracteristicaInvalida(ValueError):
    pass


def _tramos(d: dict) -> list:
    out = []
    for k, v in d.items():
        m = re.fullmatch(r"\s*(-?\d+)\s*(?:-\s*(-?\d+))?\s*", str(k))
        if not m:
            raise CaracteristicaInvalida(f"el tramo «{k}» del modificador no es «número» ni «desde-hasta»")
        try:
            valor = int(v)
        except (TypeError, ValueError):
            raise CaracteristicaInvalida(f"el modificador del tramo «{k}» no es un número")
        a = int(m.group(1)); b = int(m.group(2)) if m.group(2) else a
        out.append((min(a, b), max(a, b), valor))
    return sorted(out)


def _modificador(v, donde: str):
    if v in (None, ""):
        return None
    if isinstance(v, (int, float)) or isinstance(v, str):
        texto = str(v)
        try:
            formulas.compilar(texto)
        except formulas.FormulaInvalida as e:
            raise CaracteristicaInvalida(f"{donde}: {e}")
        return {"formula": texto}
    if isinstance(v, dict) and "tabla" in v:
        if not str(v.get("tabla") or "").strip() or not str(v.get("columna") or "").strip():
            raise CaracteristicaInvalida(f"{donde}: el modificador de tabla necesita «tabla» y «columna»")
        return {"tabla": str(v["tabla"]).strip(), "columna": str(v["columna"]).strip()}
    if isinstance(v, dict):
        try:
            return {"tramos": _tramos(v)}
        except CaracteristicaInvalida as e:
            raise CaracteristicaInvalida(f"{donde}: {e}")
    raise CaracteristicaInvalida(f"{donde}: el modificador tiene que ser una fórmula o una lista de tramos")


def _tirada(v, donde: str) -> str:
    texto = str(v or "").strip()
    if not texto:
        return ""
    try:
        r = dice.parse_and_roll(texto)
    except dice.DiceError as e:
        raise CaracteristicaInvalida(f"{donde}: la tirada «{texto}» no vale ({e})")
    if not any(t["kind"] == "dice" for t in r["terms"]):
        raise CaracteristicaInvalida(f"{donde}: la tirada «{texto}» no lleva dados")
    return texto


def _entero(v, defecto, donde: str) -> int:
    if v in (None, ""):
        return defecto
    try:
        n = int(v)
    except (TypeError, ValueError):
        raise CaracteristicaInvalida(f"{donde}: «{v}» no es un número")
    if not -LIMITE <= n <= LIMITE:
        raise CaracteristicaInvalida(f"{donde}: {n} está fuera de rango")
    return n


def normalizar(datos) -> dict:
    """Del apartado «caracteristicas» del YAML al diccionario de la app (lista vacía si el sistema no tiene)."""
    if not datos:
        return {"tirada": "", "min": None, "max": None, "lista": []}
    if not isinstance(datos, dict):
        raise CaracteristicaInvalida("«caracteristicas» tiene que llevar tirada, modificador y lista")
    tirada = _tirada(datos.get("tirada"), "características")
    lo, hi = _entero(datos.get("min"), 3, "características, mínimo"), _entero(datos.get("max"), 18, "características, máximo")
    mod = _modificador(datos.get("modificador"), "características, modificador")
    lista, vistas = [], set()
    for c in datos.get("lista") or []:
        if not isinstance(c, dict):
            raise CaracteristicaInvalida("cada característica tiene que llevar clave y nombre")
        clave = str(c.get("clave") or "").strip()
        if not re.fullmatch(r"[a-zñ_][a-z0-9ñ_]{0,39}", clave):
            raise CaracteristicaInvalida(f"la clave «{clave}» de una característica no vale (minúsculas, sin espacios)")
        if clave in vistas:
            raise CaracteristicaInvalida(f"la característica «{clave}» está repetida")
        vistas.add(clave)
        donde = f"característica «{clave}»"
        cmin, cmax = _entero(c.get("min"), lo, donde + ", mínimo"), _entero(c.get("max"), hi, donde + ", máximo")
        if cmin > cmax:
            raise CaracteristicaInvalida(f"{donde}: el mínimo es mayor que el máximo")
        lista.append({"key": clave, "label": str(c.get("nombre") or clave), "short": str(c.get("corto") or c.get("nombre") or clave)[:8],
                      "roll": _tirada(c.get("tirada"), donde) or tirada, "min": cmin, "max": cmax,
                      "mod": _modificador(c.get("modificador"), donde + ", modificador") if c.get("modificador") not in (None, "") else mod})
    if lo > hi:
        raise CaracteristicaInvalida("características: el mínimo es mayor que el máximo")
    return {"tirada": tirada, "min": lo, "max": hi, "lista": lista}


def modificador(car: dict, valor, tablas: dict | None = None):
    """El modificador de un valor (int) o None si la característica no tiene o el valor no es un número.
    `tablas` son las de referencia del sistema (hacen falta si el modificador sale de una tabla)."""
    try:
        v = int(valor)
    except (TypeError, ValueError):
        return None
    mod = car.get("mod")
    if not mod:
        return None
    if "formula" in mod:
        r = formulas.evaluar(mod["formula"], {"valor": v})
        return None if r is None else int(r) if isinstance(r, (int, float)) else None
    if "tabla" in mod:
        from utils import tablas_referencia
        r = tablas_referencia.celda((tablas or {}).get(mod["tabla"]), v, mod["columna"])
        return r if isinstance(r, int) and not isinstance(r, bool) else None
    for a, b, m in mod["tramos"]:
        if a <= v <= b:
            return m
    return None


def mods_por_valor(car: dict, tablas: dict | None = None) -> dict:
    """{valor: modificador} de todo el rango, para que el navegador lo muestre sin calcular nada."""
    if not car.get("mod"):
        return {}
    return {str(v): m for v in range(car["min"], car["max"] + 1) if (m := modificador(car, v, tablas)) is not None}


def tirar(car: dict) -> dict:
    """Tira la característica: {valor, detalle} (o {} si no tiene tirada). El valor se ajusta a su rango."""
    if not car.get("roll"):
        return {}
    r = dice.parse_and_roll(car["roll"])
    return {"valor": max(car["min"], min(car["max"], r["total"])), "detalle": r["text"]}


def para_resumen(sistema: dict) -> dict:
    """Las características por clave, para que el resumen de la ficha ponga el modificador junto al valor."""
    cars = {c["key"]: c for c in (sistema.get("caracteristicas") or {}).get("lista", [])}
    if any((c.get("mod") or {}).get("tabla") for c in cars.values()):
        cars["_tablas"] = tablas_de(sistema)                    # modificadores que salen de una tabla de referencia
    return cars


def para_navegador(sistema: dict) -> list:
    """Lo que necesita el navegador (Campaña, editor): clave, nombres, tirada, rango y la tabla de modificadores."""
    tablas = tablas_de(sistema)
    return [{"clave": c["key"], "nombre": c["label"], "corto": c["short"], "tirada": c["roll"], "min": c["min"], "max": c["max"],
             "mods": mods_por_valor(c, tablas)} for c in (sistema.get("caracteristicas") or {}).get("lista", [])]


def tablas_de(sistema: dict) -> dict:
    """Las tablas de referencia del sistema (serie < privadas < mundo)."""
    from pathlib import Path
    from systems import cargador
    from utils import tablas_referencia
    mundo = Path(sistema["mundo_ruta"]) / "Sistema" if sistema.get("mundo_ruta") else None
    tablas = tablas_referencia.capas(sistema["id"], cargador.carpeta_serie(sistema["id"]), mundo)
    if sistema["id"] == "adnd2e" and not (tablas_referencia.carpeta_privada("adnd2e") or Path("/nada")).is_dir():
        from systems import reglas_adnd2e                      # tablas completas en el formato de antes (datos_locales/…py)
        antiguas = reglas_adnd2e.tablas_antiguas()
        if antiguas:                                           # hacen de capa privada: mandan sobre las de serie, no sobre las del mundo
            tablas = {**tablas, **{n: t for n, t in antiguas.items() if tablas.get(n, {}).get("origen") != "mundo"}}
    return tablas
