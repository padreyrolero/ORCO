"""Campos calculados de las fichas: un campo con «tipo: calculado» y una «formula» que sale de otros campos.

    - {clave: gac0, nombre: GAC0, tipo: calculado, formula: 'tabla("GAC0 por nivel", nivel, tabla("Clases", clase, "Grupo"))'}
    - {clave: ataque, nombre: Ataque, tipo: calculado, formula: "nivel + mod(fue)"}

Además de lo de utils.formulas (cuentas, comparaciones, min, max…), una fórmula puede usar:
    mod(fue)                         el modificador de esa característica, según el sistema
    tabla("Tabla", buscado, "Col")   la celda de una tabla de referencia: la fila cuya primera columna es «buscado»

El valor se calcula al leer la ficha (no se guarda en la nota). Si no se puede calcular (falta un dato, la clase no está
en la tabla…), vale lo que la nota tenga escrito en ese campo, si tiene algo.
"""
from utils import formulas

FUNCIONES = ("mod", "tabla")


def validar(formula: str) -> None:
    """Lanza formulas.FormulaInvalida si la fórmula no vale."""
    formulas.compilar(formula, extra=FUNCIONES)


def contexto(sistema: dict) -> dict:
    """Lo que necesita aplicar() del sistema, en datos sencillos (la hoja se manda tal cual al navegador)."""
    return {"sistema": sistema["id"], "mundo": sistema.get("mundo_ruta", ""),
            "caracteristicas": (sistema.get("caracteristicas") or {}).get("lista", [])}


def _funciones(ctx: dict, variables: dict) -> dict:
    from systems import caracteristicas
    from utils import tablas_referencia
    tablas = {}

    def todas():
        if not tablas:
            tablas.update(caracteristicas.tablas_de({"id": ctx["sistema"], "mundo_ruta": ctx.get("mundo")}) or {"": None})
        return tablas

    def mod(nombre):
        n = str(nombre).strip().lower()
        car = next((c for c in ctx.get("caracteristicas", [])
                    if n in (str(c.get("key", "")).lower(), str(c.get("short", "")).lower(), str(c.get("label", "")).lower())), None)
        if not car:
            return None
        return caracteristicas.modificador(car, variables.get(car["key"]), todas())

    def tabla(nombre, buscado, columna):
        return tablas_referencia.celda(todas().get(str(nombre)), buscado, str(columna))

    return {"mod": mod, "tabla": tabla}


def aplicar(hoja: dict, meta: dict) -> dict:
    """Pone en `meta` el valor de los campos calculados de la hoja (en su sitio). Devuelve {clave: motivo} de los que no
    se han podido calcular."""
    campos = [f for f in hoja.get("fields", []) if f.get("type") == "calc" and f.get("formula")]
    if not campos:
        return {}
    ctx = hoja.get("calculo") or {}
    if not ctx.get("sistema"):
        return {}
    variables = {k: v for k, v in meta.items() if isinstance(v, (int, float, str)) and not isinstance(v, bool)}
    for k, v in list(variables.items()):                          # «3» escrito como texto cuenta como número
        if isinstance(v, str) and v.strip().lstrip("-").isdigit():
            variables[k] = int(v.strip())
    funciones = _funciones(ctx, variables)
    pendientes = list(campos)
    for _ in range(len(campos)):                                  # uno calculado puede usar otro: se repite hasta que no cambie
        quedan = []
        for f in pendientes:
            r = formulas.evaluar(f["formula"], variables, funciones, por_nombre=("mod",))
            if r is None:
                quedan.append(f)
            else:
                variables[f["key"]] = meta[f["key"]] = r
        if len(quedan) == len(pendientes):
            break
        pendientes = quedan
    fallos = {}
    for f in pendientes:
        faltan = sorted(n for n in formulas.nombres(f["formula"]) if n not in variables)
        fallos[f["key"]] = ("falta: " + ", ".join(faltan)) if faltan else "no sale en las tablas"
    return fallos
