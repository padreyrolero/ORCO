from datetime import datetime, timezone

from extensions import db
from database.models.game_state import GameState
from database.models.character import Character
from database.services.mundo_actual import adoptar_huerfanos, mundo_actual


def get_game_state() -> GameState:
    """
    Retrieve the current game state from the database.
    
    If no game state exists, creates a new one with default values:
        - id: 1
        - current_turn: 0
        - round_number: 1
    
    Returns:
        GameState: The current game state object with id=1, or a newly created
                   default game state if none existed in the database.
    """
    mundo = mundo_actual()
    adoptar_huerfanos(mundo)
    state = GameState.query.filter_by(mundo=mundo).order_by(GameState.id).first()
    if state is None:
        state = GameState(current_turn=0, round_number=1, mundo=mundo)
        db.session.add(state)
        db.session.commit()
    
    return state


def count_active_characters() -> int:
    """
    Counts the number of active characters in the database.

    Returns:
        int: The total number of characters where 'is_active' is True.
    """
    return Character.query.filter_by(is_active=True, mundo=mundo_actual()).count()


def _ordered_characters() -> list:
    """Personajes activos en el mismo orden en que se ven en el rooster."""
    from database.services.character_service import get_active_characters
    from database.services.system_state_service import get_active_system_id
    from systems.registry import get_system
    system = get_system(get_active_system_id())
    return get_active_characters(ascending=system.get("initiative_ascending", False))


def _is_defeated_monster(ch: Character) -> bool:
    """Un monstruo con 0 PV o menos sigue apareciendo en el rooster (marcado como
    caído), pero su turno se salta. A los PJ no se les salta nunca."""
    return ch.type_character == "monster" and (ch.health_points or 0) <= 0


def next_turn() -> bool:
    """
    Advances the game state to the next turn, skipping defeated monsters.
    Increments the turn counter; if it wraps around past the end of the roster the
    round number is incremented. Monsters with 0 HP or less remain listed but their
    turn is skipped. If every character is a defeated monster, it advances one step
    as before.
    Returns:
        bool: True if the turn was successfully advanced, False if there are no active characters.
    """
    state = get_game_state()
    chars = _ordered_characters()
    total = len(chars)
    if total == 0:
        return False

    idx = min(state.current_turn, total - 1)
    first_step = None
    for _ in range(total):
        idx += 1
        if idx >= total:
            idx = 0
            state.round_number += 1
        if first_step is None:
            first_step = (idx, state.round_number)
        if not _is_defeated_monster(chars[idx]):
            break
    else:
        # Todos caídos: comportamiento clásico (un paso, sin saltar).
        idx, state.round_number = first_step[0], first_step[1]
    state.current_turn = idx
    db.session.commit()
    return True


def prev_turn() -> bool:
    """
    Moves the game state to the previous character's turn, skipping defeated monsters.
    If it wraps from the first character to the last and the round number is greater
    than one, the round number is decremented.
    Returns:
        bool: True if the turn was successfully moved to the previous character, False otherwise.
    """
    state = get_game_state()
    chars = _ordered_characters()
    total = len(chars)
    if total == 0:
        return False

    idx = min(state.current_turn, total - 1)
    wrapped = False
    first_step = None
    for _ in range(total):
        idx -= 1
        if idx < 0:
            idx = total - 1
            wrapped = True
        if first_step is None:
            first_step = (idx, wrapped)
        if not _is_defeated_monster(chars[idx]):
            break
    else:
        idx, wrapped = first_step
    if wrapped and state.round_number > 1:
        state.round_number -= 1
    state.current_turn = idx
    db.session.commit()
    return True


def touch() -> None:
    """Bump last_updated so tablets detect the change via polling."""
    state = get_game_state()
    state.last_updated = datetime.now(timezone.utc)
    db.session.commit()


def reset_game() -> None:
    """
    Resets the game state to its initial values.

    This function deactivates all characters by setting their `is_active` attribute to False,
    resets the current turn to 0, and sets the round number to 1. All changes are committed
    to the database.
    """
    Character.query.filter_by(mundo=mundo_actual()).update({Character.is_active: False})
    state = get_game_state()
    state.current_turn = 0
    state.round_number = 1
    db.session.commit()