"""El mundo activo, para separar por mundo lo que se guarda en la base de datos (de momento, la iniciativa)."""
from sqlalchemy import text

from extensions import db


def mundo_actual() -> str:
    """El id del mundo activo («» si no hay ninguno o el módulo Mapa no está cargado)."""
    try:
        from modulos.hexmapa import servidor as hexmapa
        return (hexmapa.MUNDO or {}).get("id") or ""
    except Exception:
        return ""


def adoptar_huerfanos(mundo: str) -> None:
    """Lo guardado antes de que la iniciativa fuera por mundo (mundo vacío) pasa al primer mundo que se use."""
    for tabla in ("characters", "game_states"):
        db.session.execute(text(f"UPDATE {tabla} SET mundo = :m WHERE mundo IS NULL"), {"m": mundo})
