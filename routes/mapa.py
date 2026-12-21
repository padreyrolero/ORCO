"""Módulo Mapa de O.R.C.O.: Hexmapa (mapas de hexes, regiones, fichas, grupos, viaje, clima y encuentros) dentro de Flask.

La lógica es la de Hexmapa (modulos/hexmapa/servidor.py) sin tocar: este blueprint le pasa cada petición de /mapa/…
a su gestor HTTP y devuelve lo que conteste. Su página usa rutas relativas, así que funciona igual bajo /mapa/.
  /mapa/             editor (vista de máster)
  /mapa/jugadores    pantalla de jugadores (con ?grupo=g2 sigue a ese grupo)
  /mapa/api/…        la API de Hexmapa (proyecto, cambios, fichas, encuentros, campañas, diario…)
"""
import io
import json

from flask import render_template, Blueprint, Response, redirect, request

from modulos.hexmapa import servidor as hexmapa

bp = Blueprint("mapa", __name__)
hexmapa.iniciar()


class _Peticion(hexmapa.App):
    """El gestor de Hexmapa, alimentado desde Flask en lugar de desde un socket."""

    def __init__(self, metodo, ruta, cuerpo, cabeceras):          # noqa: no llama al __init__ de BaseHTTPRequestHandler
        self.command, self.path, self.rfile, self.headers, self.respuesta = metodo, ruta, io.BytesIO(cuerpo), cabeceras, None

    def responder(self, codigo, cuerpo, tipo="application/json; charset=utf-8"):
        datos = cuerpo if isinstance(cuerpo, bytes) else json.dumps(cuerpo, ensure_ascii=False).encode()
        self.respuesta = (codigo, datos, tipo)

    def log_message(self, *a):
        pass


@bp.route("/mapa")
def raiz():
    return redirect("/mapa/")                                       # con barra: las rutas relativas de la página cuelgan de /mapa/


@bp.route("/mapa/", defaults={"resto": ""}, methods=["GET", "POST"])
@bp.route("/mapa/<path:resto>", methods=["GET", "POST"])
def pasar(resto):
    cuerpo = request.get_data() if request.method == "POST" else b""
    ruta = "/" + resto + (("?" + request.query_string.decode()) if request.query_string else "")
    p = _Peticion(request.method, ruta, cuerpo, {"Content-Length": str(len(cuerpo))})
    (p.do_POST if request.method == "POST" else p.do_GET)()
    codigo, datos, tipo = p.respuesta or (500, b'{"error": "sin respuesta"}', "application/json")
    if codigo == 200 and tipo.startswith("text/html"):                 # la página del Mapa lleva la barra común de O.R.C.O.
        datos = datos.replace(b"<!--ORCO_BARRA-->", render_template("layout/orco_barra.html", orco_activo="mapa").encode())
    return Response(datos, status=codigo, content_type=tipo, headers={"Cache-Control": "no-store"})
