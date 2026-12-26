"""Qué se puede usar entrando por el enlace público de internet (Tailscale Funnel, «Abrir la mesa a internet»).

Ese enlace no tiene contraseña, así que solo deja pasar lo que usan los jugadores desde el móvil y la pantalla de jugadores:
su ficha, la iniciativa (con sus PG y su estrés), el turno, la mesa (chat, tiradas, presencia) y las peticiones al máster.
La Mesa, Campaña, Mapa, Sistema, Ajustes, Mundos y el resto de la API del máster quedan cerrados. Desde la Wi-Fi de casa o
desde Tailscale no cambia nada.
"""
import re

TODOS = None
PERMITIDO = [
    ({"GET"}, r"/view/ficha"),                                         # la ficha del jugador (a la que lleva el QR)
    ({"GET"}, r"/player(/screen)?"),                                   # la pantalla de jugadores (solo mirar)
    ({"GET"}, r"/static/.*"),
    ({"GET"}, r"/mundo/retratos/.+"),                                  # los retratos que viven en el mundo
    ({"GET"}, r"/grimorio/[a-z0-9_]+/retratos/.+"),                    # y los de los monstruos del grimorio
    ({"GET"}, r"/(manifest\.json|favicon\.ico)"),
    (TODOS, r"/api/table/(roll|chat|rolls|presence(/[^/]+)?|sheet/\d+|sheet-pj/[^/]+)"),   # chat, tiradas, presencia, ficha (no el historial)
    (TODOS, r"/api/peticiones(/.*)?"),                                 # pedir curarse o cambiar un campo
    ({"GET", "POST"}, r"/api/characters"),                             # ver la iniciativa y apuntarse
    ({"PUT", "POST"}, r"/api/characters/\d+/(hp|stress)"),             # daño y estrés del propio personaje
    ({"GET"}, r"/api/players(/[^/]+)?"),                               # los PJ del mundo, para elegir quién eres
    ({"GET"}, r"/api/game/poll"),
    ({"POST"}, r"/api/game/(next|prev)-turn"),
    ({"GET"}, r"/api/(screen/command|torch/state|whiteboard/load|audio/list)"),
]
_REGLAS = [(metodos, re.compile(f"^{patron}$")) for metodos, patron in PERMITIDO]


def permitido_por_internet(metodo: str, ruta: str) -> bool:
    if metodo in ("HEAD", "OPTIONS"):
        metodo = "GET"
    return any((metodos is None or metodo in metodos) and r.match(ruta) for metodos, r in _REGLAS)
