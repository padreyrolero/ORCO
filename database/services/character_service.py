from extensions import db
from database.models.character import Character
from database.services.mundo_actual import adoptar_huerfanos, mundo_actual

# Iniciativa por tirada de Velocidad (Mothership). Se guarda en `initiative` como
# tres niveles que el orden normal (mayor primero) ya ordena bien:
# PJ que pasa (2) → monstruos (1) → PJ que falla (0).
SPEED_SAVE_PASSED, SPEED_SAVE_MONSTER, SPEED_SAVE_FAILED = 2, 1, 0


def speed_save_active() -> bool:
    from database.services.system_state_service import get_active_system_id
    from systems.registry import get_system
    return get_system(get_active_system_id()).get("initiative_mode") == "speed_save"


def speed_save_value(type_character: str, passed: bool = True) -> int:
    if type_character == "monster":
        return SPEED_SAVE_MONSTER
    return SPEED_SAVE_PASSED if passed else SPEED_SAVE_FAILED


def get_active_characters(ascending: bool = False):
    """
    Retrieve all active characters ordered by initiative and name.

    Args:
        ascending (bool): AD&D 2ª Edición y derivados resuelven la iniciativa
            al revés que la mayoría de sistemas — el valor más bajo actúa
            primero. Por defecto se mantiene el orden descendente histórico
            (mayor iniciativa primero).

    Returns:
        list[Character]: A sorted list of active Character objects.
    """
    order = Character.initiative.asc() if ascending else Character.initiative.desc()
    mundo = mundo_actual()
    adoptar_huerfanos(mundo)
    return (
        Character.query
        .filter_by(is_active=True, mundo=mundo)
        .order_by(order, Character.name.asc())
        .all()
    )


def add_character(data: dict) -> Character:
    """
    Create and persist a new character to the database.

    Args:
        data (dict): A dictionary containing character attributes. Supported keys:
            - name (str): Character name (required)
            - initiative (int, optional): Initiative value. Defaults to 0.
            - hp or health_points (int, optional): Current health points. Defaults to 0.
            - max_hp or max_health_points (int, optional): Maximum health points. Defaults to 0.
            - type or type_character (str, optional): Character type. Defaults to "player".
            - slug or monster_slug (str, optional): Monster identifier/slug. Defaults to None.

    Returns:
        Character: The newly created and persisted Character instance.
    """
    try:
        if not data or "name" not in data:
            raise KeyError("Required 'name' key missing from data dictionary")
        
        tipo = data.get("type", data.get("type_character", "player"))
        initiative = int(data.get("initiative", 0))
        if speed_save_active():
            initiative = speed_save_value(tipo, bool(data.get("passed", True)))
        ch = Character(
            name=data["name"],
            initiative=initiative,
            health_points=int(data.get("hp", data.get("health_points", 0)) or 0),
            max_health_points=int(data.get("max_hp", data.get("max_health_points", 0)) or 0),
            type_character=data.get("type", data.get("type_character", "player")),
            monster_slug=data.get("slug", data.get("monster_slug")),
            stress=int(data.get("stress", 0) or 0),
            max_stress=int(data.get("max_stress", 0) or 0),
            is_active=True,
            mundo=mundo_actual(),
        )
        db.session.add(ch)
        db.session.commit()
        return ch

    except ValueError as e:
        db.session.rollback()
        raise ValueError(f"Invalid numeric value: {str(e)}")
    except Exception as e:
        db.session.rollback()
        raise Exception(f"Database operation failed: {str(e)}")


def soft_delete_character(char_id: int) -> bool:
    """
    Soft delete a character by marking it as inactive.

    Args:
        char_id (int): The ID of the character to soft delete.

    Returns:
        bool: True if the character was successfully soft deleted, False if the character was not found.
    """
    ch = Character.query.get(char_id)
    if ch:
        ch.is_active = False
        db.session.commit()
        marker_inactive = True
    else:
        marker_inactive = False

    return marker_inactive


def update_hp(char_id: int, hp: int) -> bool:
    """
    Update the health points of a character.
    Args:
        char_id (int): The unique identifier of the character to update.
        hp (int): The new health points value to set for the character.
    Returns:
        bool: True if the character was found and health points were updated successfully,
              False if the character with the given char_id does not exist.
    """
    ch = Character.query.get(char_id)
    if ch:
        ch.health_points = int(hp)
        db.session.commit()
        updated_hp = True
    else:
        updated_hp = False
    
    return updated_hp


def update_stress(char_id: int, stress: int) -> bool:
    ch = Character.query.get(char_id)
    if ch:
        ch.stress = int(stress)
        db.session.commit()
        return True
    return False


def update_initiative(char_id: int, initiative: int) -> bool:
    ch = Character.query.get(char_id)
    if ch:
        if speed_save_active():
            initiative = speed_save_value(ch.type_character, int(initiative) >= 1)
        ch.initiative = int(initiative)
        db.session.commit()
        return True
    return False


def get_character(char_id: int) -> Character | None:
    return Character.query.get(char_id)