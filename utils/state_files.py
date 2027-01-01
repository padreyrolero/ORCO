import json
from datetime import datetime


def save_screen_command(command_file: str, command_type: str, data=None) -> dict:
    command = {"type": command_type, "data": data, "timestamp": datetime.now().isoformat()}
    with open(command_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(command) + "\n")
    return command


def load_screen_command(command_file: str, default_type: str = "initiative") -> dict:
    try:
        with open(command_file, "r", encoding="utf-8") as f:
            return json.loads(f.readlines()[-1])
    except Exception:
        return {"type": default_type}


# Órdenes que no cambian lo que se ve en la tele (solo sonido o ajustes): no cuentan para «qué hay en la tele».
_NO_VISIBLES = {"audio", "audio_stop", "youtube_audio", "youtube_audio_stop", "youtube_control", "toggle-grid"}


def load_visible_command(command_file: str) -> dict:
    """La última orden que cambió lo que se ve en la pantalla de jugadores (el fichero solo crece: se lee el final)."""
    try:
        with open(command_file, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 65536))
            lineas = f.read().decode("utf-8", "ignore").splitlines()
        for linea in reversed(lineas):
            try:
                orden = json.loads(linea)
            except ValueError:
                continue
            if orden.get("type") not in _NO_VISIBLES:
                return orden
    except OSError:
        pass
    return {"type": "initiative"}


def save_whiteboard_state(state_file: str, state_data, meta: dict = None) -> dict:
    state = {"state": state_data, "timestamp": datetime.now().isoformat()}
    if meta:
        state["meta"] = meta
    with open(state_file, "w", encoding="utf-8") as f:
        json.dump(state, f)
    return state


def load_whiteboard_state(state_file: str) -> dict:
    try:
        with open(state_file, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"state": None}
