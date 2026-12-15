"""Tiradas de dados: la tirada la hace siempre el servidor (misma para todos los que la ven).

Expresiones admitidas: «1d20+3», «2d6+1d4-1», «4d6kh3» (se queda con los 3 más altos), «2d20kl1»
(se queda con el más bajo), «d100» y números sueltos. Límites: 50 dados por término, 2-1000 caras, 8 términos.
"""
import random
import re

_RNG = random.SystemRandom()
_TOKEN = re.compile(r"\s*([+-]?)\s*(?:(\d*)d(\d+)(?:(kh|kl)(\d+))?|(\d+))", re.I)


class DiceError(ValueError):
    pass


def parse_and_roll(expr: str) -> dict:
    text = (expr or "").strip().lower().replace(" ", "")
    if not text:
        raise DiceError("Expresión vacía")
    if len(text) > 60:
        raise DiceError("Expresión demasiado larga")

    pos, terms, total = 0, [], 0
    while pos < len(text):
        m = _TOKEN.match(text, pos)
        if not m or m.end() == pos:
            raise DiceError(f"No entiendo «{expr}»")
        pos = m.end()
        sign = -1 if m.group(1) == "-" else 1
        if m.group(6) is not None:                       # número suelto
            n = int(m.group(6))
            terms.append({"kind": "mod", "value": sign * n})
            total += sign * n
            continue
        count = int(m.group(2)) if m.group(2) else 1
        sides = int(m.group(3))
        if not (1 <= count <= 50) or not (2 <= sides <= 1000):
            raise DiceError("Dados fuera de rango (1-50 dados, 2-1000 caras)")
        rolls = [_RNG.randint(1, sides) for _ in range(count)]
        kept_idx = list(range(count))
        if m.group(4):
            k = int(m.group(5))
            if not (1 <= k <= count):
                raise DiceError("Cantidad a conservar fuera de rango")
            order = sorted(range(count), key=lambda i: rolls[i], reverse=(m.group(4) == "kh"))
            kept_idx = sorted(order[:k])
        subtotal = sign * sum(rolls[i] for i in kept_idx)
        terms.append({"kind": "dice", "count": count, "sides": sides, "sign": sign, "rolls": rolls, "kept": kept_idx,
                      "keep": (m.group(4) or "") + (m.group(5) or ""), "subtotal": subtotal})
        total += subtotal
        if len(terms) > 8:
            raise DiceError("Demasiados términos")

    dice_terms = [t for t in terms if t["kind"] == "dice"]
    mod = sum(t["value"] for t in terms if t["kind"] == "mod")
    crit = None
    # Crítico/pifia solo cuando lo que cuenta es un único d20 (o 2d20 con ventaja/desventaja)
    d20 = [t for t in dice_terms if t["sides"] == 20]
    if len(d20) == 1 and len(dice_terms) == 1 and len(d20[0]["kept"]) == 1:
        v = d20[0]["rolls"][d20[0]["kept"][0]]
        crit = "max" if v == 20 else "min" if v == 1 else None
    return {"expr": text, "terms": terms, "mod": mod, "total": total, "crit": crit, "text": describe(terms)}


def describe(terms) -> str:
    parts = []
    for i, t in enumerate(terms):
        if t["kind"] == "mod":
            parts.append(("+" if t["value"] >= 0 else "−") + str(abs(t["value"])))
            continue
        vals = []
        for idx, r in enumerate(t["rolls"]):
            vals.append(str(r) if idx in t["kept"] else f"({r})")
        body = f"[{', '.join(vals)}]"
        sign = "−" if t["sign"] < 0 else ("+" if i else "")
        parts.append(f"{sign}{body}")
    return " ".join(parts)
