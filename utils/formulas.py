"""Fórmulas sencillas y seguras para los sistemas de juego: «(valor - 10) // 2», «min(fue, 18)», «nivel * 2 + 1».

Solo números, textos entre comillas, nombres de variables, + - * / // %, paréntesis, comparaciones y unas pocas
funciones (min, max, abs, redondear, arriba, abajo, y las que añada quien llama, como mod() o tabla()). Nada de
atributos, índices ni llamadas a otra cosa: se recorre el árbol de la expresión y todo lo que no está en la lista se
rechaza. Los textos solo se comparan o se pasan a una función: no se suman ni se multiplican. Las fórmulas las escribe
el usuario en su sistema.yaml.
"""
import ast
import math
import operator

MAX_LARGO = 300
MAX_TEXTO = 100


class FormulaInvalida(ValueError):
    pass


_BINARIOS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
             ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod}
_COMPARA = {ast.Lt: operator.lt, ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge,
            ast.Eq: operator.eq, ast.NotEq: operator.ne}
FUNCIONES = {"min": min, "max": max, "abs": abs, "redondear": lambda x: math.floor(x + 0.5),
             "arriba": math.ceil, "abajo": math.floor}


def compilar(texto: str, extra=()) -> ast.Expression:
    """Comprueba la fórmula y devuelve su árbol. `extra`: nombres de funciones de más que se admiten (mod, tabla…).
    Lanza FormulaInvalida con un mensaje legible."""
    texto = str(texto or "").strip()
    if not texto:
        raise FormulaInvalida("la fórmula está vacía")
    if len(texto) > MAX_LARGO:
        raise FormulaInvalida("la fórmula es demasiado larga")
    try:
        arbol = ast.parse(texto, mode="eval")
    except SyntaxError:
        raise FormulaInvalida(f"no entiendo la fórmula «{texto}»")
    for nodo in ast.walk(arbol):
        if isinstance(nodo, (ast.Expression, ast.Load, ast.UnaryOp, ast.UAdd, ast.USub, ast.BinOp, ast.Compare, ast.IfExp,
                             ast.Name, *_BINARIOS, *_COMPARA)):
            continue
        if isinstance(nodo, ast.Constant) and isinstance(nodo.value, (int, float)) and not isinstance(nodo.value, bool):
            continue
        if isinstance(nodo, ast.Constant) and isinstance(nodo.value, str) and len(nodo.value) <= MAX_TEXTO:
            continue
        if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name) and not nodo.keywords:
            if nodo.func.id in FUNCIONES or nodo.func.id in extra:
                continue
            raise FormulaInvalida(f"la función «{nodo.func.id}» no existe (valen: {', '.join([*FUNCIONES, *extra])})")
        raise FormulaInvalida(f"la fórmula «{texto}» usa algo que no se admite")
    return arbol


def nombres(texto_o_arbol) -> set:
    """Las variables que usa una fórmula (sin contar las funciones)."""
    arbol = compilar(texto_o_arbol, extra=_TODAS) if isinstance(texto_o_arbol, str) else texto_o_arbol
    funciones = {id(n.func) for n in ast.walk(arbol) if isinstance(n, ast.Call)}
    return {n.id for n in ast.walk(arbol) if isinstance(n, ast.Name) and id(n) not in funciones}


class _Todas:                                     # para nombres(): cualquier función vale
    def __contains__(self, x):
        return True

    def __iter__(self):
        return iter(())


_TODAS = _Todas()


def evaluar(texto_o_arbol, variables: dict, funciones: dict | None = None, por_nombre=()):
    """El resultado (int si es entero, o texto) o None si falta una variable o no se puede calcular (división por cero…).
    `funciones`: las de más que admite (las de `por_nombre` reciben el nombre escrito, p. ej. mod(fue) → «fue»).
    Una variable puede ser un número o un texto (la clase, la raza…)."""
    funciones = funciones or {}
    arbol = compilar(texto_o_arbol, extra=tuple(funciones)) if isinstance(texto_o_arbol, str) else texto_o_arbol

    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant):
            return n.value
        if isinstance(n, ast.Name):
            v = variables.get(n.id)
            if isinstance(v, str) and v.strip():
                return v.strip()
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                raise KeyError(n.id)
            return v
        if isinstance(n, ast.UnaryOp):
            v = ev(n.operand)
            if isinstance(v, str):
                raise TypeError
            return -v if isinstance(n.op, ast.USub) else v
        if isinstance(n, ast.BinOp):
            a, b = ev(n.left), ev(n.right)
            if isinstance(a, str) or isinstance(b, str):
                raise TypeError                     # los textos no se operan (nada de «"a" * 1000000»)
            if abs(a) > 1e9 or abs(b) > 1e9:
                raise OverflowError
            return _BINARIOS[type(n.op)](a, b)
        if isinstance(n, ast.Compare):
            izq = ev(n.left)
            for op, der in zip(n.ops, n.comparators):
                d = ev(der)
                if not _COMPARA[type(op)](izq, d):
                    return 0
                izq = d
            return 1
        if isinstance(n, ast.IfExp):
            return ev(n.body) if ev(n.test) else ev(n.orelse)
        if isinstance(n, ast.Call):
            nombre = n.func.id
            if nombre in funciones:
                if nombre in por_nombre:
                    args = [a.id if isinstance(a, ast.Name) else ev(a) for a in n.args]
                else:
                    args = [ev(a) for a in n.args]
                r = funciones[nombre](*args)
                if r is None:
                    raise KeyError(nombre)
                return r
            args = [ev(a) for a in n.args]
            if any(isinstance(a, str) for a in args):
                raise TypeError
            return FUNCIONES[nombre](*args)
        raise FormulaInvalida("expresión no admitida")

    try:
        r = ev(arbol)
    except (KeyError, ZeroDivisionError, OverflowError, TypeError, ValueError, RecursionError):
        return None
    if isinstance(r, float) and r.is_integer():
        r = int(r)
    return r
