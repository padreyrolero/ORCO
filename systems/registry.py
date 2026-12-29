import os

from systems import cargador

TIPOS_GRIMORIO = ("conjuro", "regla")                            # fichas que viven en el grimorio del sistema, no en el mundo

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
# Ruta "por defecto" de campañas (opcional). Si no está configurada, cada
# sistema queda sin campaña por defecto — el usuario puede registrar sus
# propias carpetas desde el botón "+ Añadir campaña" de la pestaña Campañas.
VAULT_PARTIDAS = os.environ.get("VAULT_PARTIDAS", "")


def _vault_partidas_sub(*parts: str) -> str:
    """os.path.join que no degenera en ruta relativa cuando VAULT_PARTIDAS
    está vacío — en ese caso, sin campaña por defecto para ese sistema."""
    return os.path.join(VAULT_PARTIDAS, *parts) if VAULT_PARTIDAS else ""

DEFAULT_SYSTEM = "adnd2e"


def _raiz_mundos():
    """Carpeta madre de los mundos (para la biblioteca del usuario, <madre>/Sistemas)."""
    try:
        from modulos.hexmapa import servidor as hexmapa
        return hexmapa.PARTIDAS
    except Exception:                                            # sin el módulo Mapa (pruebas, utilidades sueltas)
        return None


def _mundo_activo():
    try:
        from modulos.hexmapa import servidor as hexmapa
        return hexmapa.MUNDO
    except Exception:
        return None


def _completar(sistema: dict, mundo: dict | None = None) -> dict:
    # Lo que depende del .env y no del sistema: la carpeta de campañas por defecto del vault (heredado de Pantallasistemas).
    sistema["vault_partidas_path"] = _vault_partidas_sub("AD&D") if sistema["id"] == "adnd2e" else ""
    # Con un mundo activo, las fichas (PJ, PNJ, criaturas) son las de su carpeta: un .md por ficha en PJ/, PNJ/, Bestiario/…
    # Conjuros y reglas son fichas del grimorio (no del mundo): si la copia del sistema del mundo es anterior y no las define,
    # se toman del sistema de serie con el mismo id.
    if not all(t in sistema["sheets"] for t in TIPOS_GRIMORIO):
        serie = cargador.biblioteca(None).get(sistema["id"])
        if serie:
            sistema["sheets"] = {**{t: h for t, h in serie["sheets"].items() if t in TIPOS_GRIMORIO}, **sistema["sheets"]}
    if not sistema.get("caracteristicas_propias"):            # copia del sistema anterior a las características: las de serie
        serie = cargador.biblioteca(None).get(sistema["id"])
        if serie and serie.get("caracteristicas", {}).get("lista"):
            sistema["caracteristicas"] = serie["caracteristicas"]
    from utils import grimorio                                 # el grimorio compartido del sistema (Grimorios/<id>/), si ya lo tiene
    propias = grimorio.rutas(_raiz_mundos(), sistema["id"])
    if propias:
        sistema["resources"] = {**sistema["resources"], **propias}
    sistema["world_dirs"] = {}
    sistema["mundo_ruta"] = str(mundo["ruta"]) if mundo else ""
    if mundo:
        sistema["world_dirs"] = {tipo: str(mundo["ruta"] / h["folder"]) for tipo, h in sistema["sheets"].items()
                                 if tipo not in TIPOS_GRIMORIO}
        sistema["resources"]["players"] = sistema["world_dirs"]["pj"]
    _opciones_de_tablas(sistema)
    from systems import calculados                             # lo que necesitan los campos calculados al leer una ficha
    ctx = calculados.contexto(sistema)
    for hoja in sistema["sheets"].values():
        if any(c.get("type") == "calc" for c in hoja.get("fields", [])):
            hoja["calculo"] = ctx
    return sistema


def _opciones_de_tablas(sistema: dict) -> None:
    """Las listas con «opciones_de» toman sus opciones de la primera columna de esa tabla de referencia (la del mundo, la
    privada o la de serie). Una copia del sistema anterior que no lo tenga lo hereda del campo con la misma clave en el de serie."""
    serie = None
    tablas = None
    for tipo, hoja in sistema["sheets"].items():
        for campo in hoja.get("fields", []):
            if campo.get("type") != "select":
                continue
            if not campo.get("options_from"):
                if serie is None:
                    serie = cargador.biblioteca(None).get(sistema["id"]) or {}
                igual = next((c for c in (serie.get("sheets", {}).get(tipo) or {}).get("fields", []) if c["key"] == campo["key"]), None)
                if not (igual and igual.get("options_from")):
                    continue
                campo["options_from"] = igual["options_from"]
            if tablas is None:
                from systems.caracteristicas import tablas_de
                tablas = tablas_de(sistema)
            tabla = tablas.get(campo["options_from"])
            if tabla and tabla.get("filas"):
                campo["options"] = [str(f[0]).strip() for f in tabla["filas"] if str(f[0]).strip()]


def get_system(system_id: str) -> dict:
    """El sistema con ese id: la copia del mundo activo si es de ese sistema; si no, el de la biblioteca."""
    mundo = _mundo_activo()
    if mundo:
        propio = cargador.del_mundo(mundo["ruta"])
        if propio and propio["id"] == system_id:
            return _completar(propio, mundo)
    biblioteca = cargador.biblioteca(_raiz_mundos())
    if not biblioteca:
        raise RuntimeError(f"No hay ningún sistema de juego en {cargador.SERIE}: falta la carpeta «sistemas» de O.R.C.O.")
    sistema = biblioteca.get(system_id) or biblioteca.get(DEFAULT_SYSTEM) or next(iter(biblioteca.values()))
    return _completar(sistema, mundo if mundo and mundo.get("sistema") == sistema["id"] else None)


def get_all_systems() -> list[dict]:
    return [_completar(s) for s in cargador.biblioteca(_raiz_mundos()).values()]
