"""Historial de la mesa (chat y tiradas) de cada mundo: vive en su carpeta, en Mesa/registro.jsonl, y viaja con el mundo.

Cada línea es una tirada o un mensaje tal como lo guarda la mesa (con su hora). Se consulta por días (un día = una sesión) y un día
se puede guardar como nota Markdown en Mesa/Sesión AAAA-MM-DD.md, legible en Campaña y en Obsidian.
"""
import json
import threading
import time
from collections import Counter
from pathlib import Path

CARPETA = "Mesa"
FICHERO = "registro.jsonl"
_LOCK = threading.Lock()
REPARTIDO = Path(__file__).resolve().parents[1] / "instance" / "historial_repartido.json"


def ruta(mundo: dict) -> Path:
    return Path(mundo["ruta"]) / CARPETA / FICHERO


def apuntar(mundo: dict | None, r: dict) -> None:
    if not mundo:
        return
    p = ruta(mundo)
    with _LOCK:
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
            with open(p, "a", encoding="utf-8") as f:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        except OSError:
            pass


def _leer(mundo: dict) -> list[dict]:
    p = ruta(mundo)
    if not p.is_file():
        return []
    salida = []
    with _LOCK:
        for linea in p.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                salida.append(json.loads(linea))
            except ValueError:
                continue
    return salida


def _dia(r: dict) -> str:
    return time.strftime("%Y-%m-%d", time.localtime(r.get("ts") or 0))


def dias(mundo: dict) -> list[dict]:
    """Los días con mesa, del más reciente al más antiguo: [{dia, mensajes, tiradas, primero, ultimo}]."""
    por_dia: dict[str, Counter] = {}
    horas: dict[str, list] = {}
    for r in _leer(mundo):
        d = _dia(r)
        por_dia.setdefault(d, Counter())["mensajes" if r.get("kind") == "msg" else "tiradas"] += 1
        horas.setdefault(d, []).append(r.get("ts") or 0)
    return [{"dia": d, "mensajes": c["mensajes"], "tiradas": c["tiradas"],
             "primero": time.strftime("%H:%M", time.localtime(min(horas[d]))), "ultimo": time.strftime("%H:%M", time.localtime(max(horas[d])))}
            for d, c in sorted(por_dia.items(), reverse=True)]


def del_dia(mundo: dict, dia: str) -> list[dict]:
    return [r for r in _leer(mundo) if _dia(r) == dia]


def como_nota(mundo: dict, dia: str) -> Path:
    """Escribe Mesa/Sesión <dia>.md con lo que pasó ese día en la mesa (mensajes y tiradas, en orden)."""
    entradas = del_dia(mundo, dia)
    lineas = [f"# Sesión {dia}", "", f"Chat y tiradas de la mesa de **{mundo['nombre']}** el {dia}.", ""]
    for r in entradas:
        hora = time.strftime("%H:%M", time.localtime(r.get("ts") or 0))
        quien = r.get("who") or "?"
        if r.get("kind") == "msg":
            secreto = f" 🔒 → {('Máster' if r.get('para') == 'gm' else r.get('para_nombre') or '')}" if r.get("secreto") else ""
            lineas.append(f"- `{hora}` **{quien}**{secreto}: {r.get('text', '')}")
        else:
            etiqueta = f" ({r['label']})" if r.get("label") else ""
            extra = " **¡crítico!**" if r.get("crit") == "max" else " **¡pifia!**" if r.get("crit") == "min" else ""
            res = " ✓" if r.get("outcome") == "success" else " ✗" if r.get("outcome") == "failure" else ""
            lineas.append(f"- `{hora}` 🎲 **{quien}**{etiqueta}: {r.get('expr', '')} → {r.get('text', '')} = **{r.get('total', '')}**{extra}{res}")
    destino = Path(mundo["ruta"]) / CARPETA / f"Sesión {dia}.md"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return destino


def repartir_registro_viejo(registro: Path, raiz: Path, buscar) -> int:
    """Una vez por instalación: lo del registro común (instance/dice_log.jsonl) pasa al Mesa/registro.jsonl de su mundo."""
    if REPARTIDO.exists() or not registro.is_file():
        return 0
    n = 0
    por_mundo: dict[str, list[str]] = {}
    for linea in registro.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            r = json.loads(linea)
        except ValueError:
            continue
        if r.get("mundo"):
            por_mundo.setdefault(r["mundo"], []).append(linea)
    for mid, lineas in por_mundo.items():
        m = buscar(raiz, mid)
        if not m:
            continue
        p = ruta(m)
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a", encoding="utf-8") as f:
            f.write("\n".join(lineas) + "\n")
        n += len(lineas)
    REPARTIDO.parent.mkdir(parents=True, exist_ok=True)
    REPARTIDO.write_text(json.dumps({"lineas": n}), encoding="utf-8")
    return n
