"""Conectar jugadores: direcciones de este ordenador en la red y sus códigos QR.

  GET /jugadores                       página con los QR (ficha del móvil, pantalla de la tele, mapa de jugadores)
  GET /api/red                         {"puerto", "ips": [{"ip", "tipo"}], "destinos": {clave: {"ruta", "nombre", "para"}}}
  GET /red/qr.svg?destino=ficha&ip=…   el QR en SVG; solo de nuestros destinos y nuestras IP (no es un generador de QR abierto)
"""
import io

from flask import Blueprint, Response, abort, jsonify, render_template, request

from utils.red_local import ips_locales

try:
    import segno
except ImportError:                                             # instalaciones de antes: run.sh lo instala al arrancar si falta
    segno = None

bp = Blueprint("red", __name__)

DESTINOS = {
    "ficha":    {"ruta": "/view/ficha?elegir=1",     "nombre": "Ficha del jugador", "para": "En el móvil de cada jugador: vida, dados, chat y turnos."},
    "pantalla": {"ruta": "/player/screen",  "nombre": "Pantalla de la mesa", "para": "En la tele o el segundo monitor: lo que proyectas."},
    "mapa":     {"ruta": "/mapa/jugadores", "nombre": "Mapa de jugadores", "para": "El mapa con la niebla, para una tablet en la mesa."},
}


def _puerto() -> str:
    """El puerto en el que escucha de verdad el servidor (no el de un proxy delante, como Tailscale Serve)."""
    return str(request.environ.get("SERVER_PORT") or request.host.rpartition(":")[2] or "5001")


def _url(ip: str, destino: str) -> str:
    return f"http://{ip}:{_puerto()}{DESTINOS[destino]['ruta']}"


@bp.get("/api/red")
def api_red():
    return jsonify({"puerto": _puerto(), "ips": ips_locales(), "destinos": DESTINOS, "qr": segno is not None})


@bp.get("/red/qr.svg")
def qr_svg():
    destino, ip = request.args.get("destino", "ficha"), request.args.get("ip", "")
    ips = [d["ip"] for d in ips_locales()]
    if destino not in DESTINOS or not ips:
        abort(404)
    if ip not in ips:
        ip = ips[0]
    if segno is None:
        return Response("segno no está instalado: ejecuta install.sh (o pip install -r requirements.txt)", 501, mimetype="text/plain")
    salida = io.BytesIO()                                       # SVG completo (con xmlns) y solo viewBox: escala a cualquier tamaño
    segno.make(_url(ip, destino), error="m").save(salida, kind="svg", border=3, dark="#16110c", light="#ffffff",
                                                  xmldecl=False, omitsize=True, title=DESTINOS[destino]["nombre"])
    return Response(salida.getvalue(), mimetype="image/svg+xml", headers={"Cache-Control": "no-store"})


@bp.get("/jugadores")
def pagina():
    return render_template("jugadores.html", destinos=DESTINOS, ips=ips_locales(), puerto=_puerto(), qr=segno is not None)
