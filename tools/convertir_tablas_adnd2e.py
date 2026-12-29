"""Convierte las tablas de AD&D 2e del formato de antes (variables de Python en datos_locales/adnd2e_completo.py)
en tablas de referencia: una nota Markdown por tabla, que se pueden ver y editar en O.R.C.O. y en Obsidian.

    python tools/convertir_tablas_adnd2e.py <carpeta de destino> [fichero .py]

Por defecto lee datos_locales/adnd2e_completo.py. Después, en el .env:

    ORCO_TABLAS_PRIVADAS=<carpeta de destino sin «/adnd2e»>

(las tablas quedan en <destino>/adnd2e/). Lo que no defina tu fichero sale de las tablas de ejemplo.
"""
import os
import runpy
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.environ["ORCO_DATOS_ADND2E"] = "/nada"                 # para leer el ejemplo tal cual, sin los datos locales

from systems import reglas_adnd2e  # noqa: E402


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    destino = Path(sys.argv[1]).expanduser() / "adnd2e"
    origen = Path(sys.argv[2]) if len(sys.argv) > 2 else RAIZ / "datos_locales" / "adnd2e_completo.py"
    if not origen.is_file():
        sys.exit(f"No encuentro {origen}")
    es_dato = lambda k: (k.isupper() and not k.startswith("_")) or k == "_PERICIAS_LADRON_DESTREZA_TABLA"
    ejemplo = {k: v for k, v in runpy.run_path(str(RAIZ / "systems" / "adnd2e_data.py")).items() if es_dato(k)}
    propios = {k: v for k, v in runpy.run_path(str(origen)).items() if k in ejemplo}
    hechas = reglas_adnd2e.escribir(reglas_adnd2e.a_tablas({**ejemplo, **propios}), destino)
    print(f"{len(hechas)} tablas en {destino} ({len(propios)} variables tuyas, el resto de ejemplo).")
    print(f"Pon en el .env:  ORCO_TABLAS_PRIVADAS={destino.parent}")


if __name__ == "__main__":
    main()
