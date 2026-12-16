"""El bestiario del mundo y el JSON de Foundry (bestiario_es.json).

Las criaturas son un .md cada una en el Bestiario/ del mundo. El JSON es el formato que importa la macro de Foundry (FGG):
  - migrar(): un mundo que solo tiene el JSON pasa a tener sus .md (una vez: si ya hay alguna ficha, no se toca nada).
  - exportar(): el JSON se genera desde los .md cuando haga falta para Foundry.
No depende de Flask.
"""
import json
from pathlib import Path

from systems import fichas

JSON = "bestiario_es.json"
# clave del JSON de Foundry → clave de la ficha de criatura (AD&D 2e); «notas» va al texto libre de la ficha
EQUIVALENCIAS = {"nombre": "nombre", "carpeta": "categoria", "hd_texto": "dg", "pg_dado": "pg_dado", "pg_medio": "pg_medio",
                 "hd_salv": "salva_como", "ca": "ca", "thac0": "thac0", "mov": "movimiento", "ataques": "ataques",
                 "moral": "moral", "xp": "px", "alineamiento": "alineamiento", "apariciones": "aparicion", "tamano": "tamaño"}
NUMEROS = {"pg_medio", "hd_salv", "ca", "thac0", "mov", "moral", "xp"}     # en el JSON van como números


def _hay_fichas(carpeta: Path) -> bool:
    return any(fichas.es_ficha(p) for p in carpeta.glob("*.md"))


def migrar(carpeta: Path, hoja: dict) -> int:
    """Crea un .md por criatura del JSON si la carpeta aún no tiene ninguna ficha. Devuelve cuántas creó.
    El JSON se queda donde está (lo sigue usando Foundry); a partir de ahora mandan los .md."""
    carpeta = Path(carpeta)
    origen = carpeta / JSON
    if not origen.is_file() or _hay_fichas(carpeta):
        return 0
    try:
        criaturas = json.loads(origen.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0
    creadas = 0
    for c in criaturas if isinstance(criaturas, list) else []:
        if not isinstance(c, dict) or not c.get("nombre"):
            continue
        try:
            ruta = carpeta / f"{fichas.nombre_fichero(c['nombre'])}.md"
        except fichas.FichaInvalida:
            continue
        if ruta.exists():
            continue
        datos = {EQUIVALENCIAS[k]: v for k, v in c.items() if k in EQUIVALENCIAS and v not in (None, "")}
        fichas.escribir(ruta, hoja, datos, cuerpo=str(c.get("notas") or ""))
        creadas += 1
    return creadas


def exportar(carpeta: Path, hoja: dict) -> list[dict]:
    """El bestiario del mundo en el formato del JSON de Foundry (lo que lee la macro de importación)."""
    inversa = {v: k for k, v in EQUIVALENCIAS.items()}
    salida = []
    for ruta in sorted(Path(carpeta).glob("*.md")):
        if not fichas.es_ficha(ruta):
            continue
        try:
            ficha = fichas.leer(ruta, hoja)
        except (OSError, fichas.FichaInvalida):
            continue
        criatura = {}
        for clave, valor in ficha["meta"].items():
            k = inversa.get(clave)
            if k and valor not in (None, ""):
                if k in NUMEROS:
                    try:
                        valor = int(valor)
                    except (TypeError, ValueError):
                        pass
                criatura[k] = valor
        if ficha["cuerpo"].strip():
            criatura["notas"] = ficha["cuerpo"].strip()
        criatura.setdefault("nombre", ruta.stem)
        salida.append(criatura)
    return sorted(salida, key=lambda c: str(c["nombre"]).lower())
