"""Estado compartido de la «mesa»: jugadores conectados (en memoria) y registro de tiradas (con copia en disco)."""
import json
import os
import threading
import time
from collections import deque

_LOCK = threading.Lock()
_ROLLS = deque(maxlen=200)
_PRESENCE = {}          # client_id -> {char_id, name, role, ts}
_STATE = {"next_id": 1, "loaded": False, "path": None}
PRESENCE_TTL = 30       # segundos sin latido para dejar de contar como conectado


def _load(path):
    if _STATE["loaded"]:
        return
    _STATE["loaded"], _STATE["path"] = True, path
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f.readlines()[-200:]:
                try:
                    r = json.loads(line)
                    _ROLLS.append(r)
                    _STATE["next_id"] = max(_STATE["next_id"], int(r.get("id", 0)) + 1)
                except ValueError:
                    pass
    except OSError:
        pass


def add_roll(path, roll: dict) -> dict:
    with _LOCK:
        _load(path)
        roll = dict(roll, id=_STATE["next_id"], ts=time.time())
        _STATE["next_id"] += 1
        _ROLLS.append(roll)
        try:
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps(roll, ensure_ascii=False) + "\n")
        except OSError:
            pass
        return roll


def get_rolls(path, since=None, limit=15):
    with _LOCK:
        _load(path)
        rolls = list(_ROLLS)
    if since is not None:
        return [r for r in rolls if r["id"] > since][-50:]
    return rolls[-limit:]


def touch_presence(client_id, char_id, name, role):
    now = time.time()
    with _LOCK:
        _PRESENCE[client_id] = {"char_id": char_id, "name": name, "role": role, "ts": now}
        for k in [k for k, v in _PRESENCE.items() if now - v["ts"] > 600]:   # limpieza de clientes antiguos
            del _PRESENCE[k]


def drop_presence(client_id):
    with _LOCK:
        _PRESENCE.pop(client_id, None)


def get_presence():
    now = time.time()
    with _LOCK:
        activos = [v for v in _PRESENCE.values() if now - v["ts"] <= PRESENCE_TTL]
    vistos, out = set(), []
    for v in sorted(activos, key=lambda x: -x["ts"]):
        key = (v["role"], v["char_id"], v["name"])
        if key in vistos:
            continue
        vistos.add(key)
        out.append({"char_id": v["char_id"], "name": v["name"], "role": v["role"]})
    return out
