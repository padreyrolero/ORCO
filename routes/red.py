"""Conectar jugadores: direcciones de este ordenador en la red y sus códigos QR.

  GET /jugadores                       página con los QR (ficha del móvil, pantalla de la tele, mapa de jugadores)
  GET /api/red                         {"puerto", "ips": [{"ip", "tipo"}], "destinos": {clave: {"ruta", "nombre", "para"}}}
  GET /red/qr.svg?destino=ficha&ip=…   el QR en SVG; solo de nuestros destinos y nuestras IP (no es un generador de QR abierto)
  GET/POST /api/red/internet           abrir o cerrar la mesa a internet con Tailscale Funnel (solo desde la red local o Tailscale)
"""
import io

from flask import Blueprint, Response, abort, jsonify, render_template, request

from utils.red_local import funnel_abrir, funnel_cerrar, funnel_estado, ips_locales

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


def _redes() -> list[dict]:
    """Por dónde pueden entrar los jugadores: [{"ip", "tipo", "base"}]; la de internet solo si el Funnel está abierto."""
    redes = [{**d, "base": f"http://{d['ip']}:{_puerto()}"} for d in ips_locales()]
    est = funnel_estado(_puerto())
    if est["activo"]:
        redes.append({"ip": "internet", "tipo": "internet", "base": est["url"], "nombre": est["url"].split("//")[1]})
    return redes


def _por_funnel() -> bool:
    """¿Esta petición ha llegado desde internet por Funnel? (Tailscale marca esas peticiones con una cabecera)."""
    return "Tailscale-Funnel-Request" in request.headers


@bp.get("/api/red")
def api_red():
    return jsonify({"puerto": _puerto(), "ips": ips_locales(), "destinos": DESTINOS, "qr": segno is not None})


@bp.get("/red/qr.svg")
def qr_svg():
    destino, ip = request.args.get("destino", "ficha"), request.args.get("ip", "")
    redes = _redes()
    if destino not in DESTINOS or not redes:
        abort(404)
    red = next((d for d in redes if d["ip"] == ip), redes[0])
    if segno is None:
        return Response("segno no está instalado: ejecuta install.sh (o pip install -r requirements.txt)", 501, mimetype="text/plain")
    salida = io.BytesIO()                                       # SVG completo (con xmlns) y solo viewBox: escala a cualquier tamaño
    segno.make(red["base"] + DESTINOS[destino]["ruta"], error="m").save(salida, kind="svg", border=3, dark="#16110c", light="#ffffff",
                                                  xmldecl=False, omitsize=True, title=DESTINOS[destino]["nombre"])
    return Response(salida.getvalue(), mimetype="image/svg+xml", headers={"Cache-Control": "no-store"})


@bp.get("/jugadores")
def pagina():
    redes = _redes()
    from utils import nombre_local
    return render_template("jugadores.html", destinos=DESTINOS, redes=redes, bases={d["ip"]: d["base"] for d in redes},
                           puerto=_puerto(), qr=segno is not None, internet=funnel_estado(_puerto()), por_funnel=_por_funnel(),
                           nombre_local=None if _por_funnel() else nombre_local.nombre())


@bp.get("/api/red/internet")
def internet_estado():
    return jsonify({**funnel_estado(_puerto()), "manejable": not _por_funnel()})


@bp.post("/api/red/internet")
def internet_cambiar():
    if _por_funnel():                                           # quien entra desde internet no puede abrir ni cerrar la puerta
        abort(403)
    datos = request.get_json(silent=True) or {}
    if datos.get("accion") == "abrir":
        try:
            horas = min(max(float(datos.get("horas") or 0), 0), 72)
        except (TypeError, ValueError):
            horas = 0
        ok, mensaje = funnel_abrir(_puerto(), horas)
    elif datos.get("accion") == "cerrar":
        ok, mensaje = funnel_cerrar(_puerto())
    else:
        abort(400)
    return jsonify({"ok": ok, "mensaje": mensaje, **funnel_estado(_puerto())}), (200 if ok else 502)
