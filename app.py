import os
from flask import Flask

_env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
if os.path.exists(_env_path):
    for _line in open(_env_path):
        _line = _line.strip()
        if _line and not _line.startswith("#") and "=" in _line:
            _k, _v = _line.split("=", 1)
            os.environ.setdefault(_k.strip(), _v.strip())

from extensions import db
from database.seed import seed_db
from routes.views import bp as views_bp
from routes.api_characters import bp as api_characters_bp
from routes.api_game import bp as api_game_bp
from routes.api_media import bp as api_media_bp
from routes.api_screen import bp as api_screen_bp
from routes.api_whiteboard import bp as api_whiteboard_bp
try:                                                          # asistente con IA (RAG): opcional, necesita requirements-ia.txt
    from routes.api_assistant import bp as api_assistant_bp
except ImportError as _e:
    api_assistant_bp = None
    print(f"O.R.C.O.: asistente con IA desactivado ({_e}); instala requirements-ia.txt para usarlo", flush=True)
from routes.api_players import bp as api_players_bp
from routes.api_campaigns import bp as api_campaigns_bp
from routes.api_generators import bp as api_generators_bp
from routes.api_pnj_categorias import bp as api_pnj_categorias_bp
from routes.api_equipo import bp as api_equipo_bp
from routes.api_pnj_roster import bp as api_pnj_roster_bp
from routes.api_rag import bp as api_rag_bp
from routes.api_screen_config import bp as api_screen_config_bp
from routes.api_torch import bp as api_torch_bp
from routes.api_youtube_links import bp as api_youtube_links_bp
from routes.api_prepared_media import bp as api_prepared_media_bp
from routes.api_escenas import bp as api_escenas_bp, ficheros_bp as escenario_ficheros_bp
from routes.api_table import bp as api_table_bp
from routes.api_peticiones import bp as api_peticiones_bp
from routes.campana import bp as campana_bp
from routes.mapa import bp as mapa_bp
from routes.relaciones import bp as relaciones_bp
from routes.ayuda import bp as ayuda_bp
from routes.mundos import bp as mundos_bp, pagina as mundos_pagina_bp
from routes.orco import bp as orco_bp
from routes.red import bp as red_bp
from routes.sistema import bp as sistema_bp


def create_app():
    """
    Initialize and configure the Flask application. Creates a Flask app instance with the following setup:
        - Loads configuration from config.Config
        - Registers multiple API blueprints for views, characters, game, media, screen, and whiteboard
        - Initializes the database with the app instance
    Returns:
        Flask: Configured Flask application instance ready to run.
    """
    app = Flask(__name__)
    app.config.from_object("config.Config")
    app.jinja_env.auto_reload = True

    app.register_blueprint(views_bp)
    app.register_blueprint(api_characters_bp)
    app.register_blueprint(api_game_bp)
    app.register_blueprint(api_media_bp)
    app.register_blueprint(api_screen_bp)
    app.register_blueprint(api_whiteboard_bp)
    if api_assistant_bp is not None:
        app.register_blueprint(api_assistant_bp)
    else:
        from routes.api_assistant_apagado import bp as api_assistant_apagado_bp
        app.register_blueprint(api_assistant_apagado_bp)
    app.register_blueprint(api_players_bp)
    app.register_blueprint(api_campaigns_bp)
    app.register_blueprint(api_generators_bp)
    app.register_blueprint(api_pnj_categorias_bp)
    app.register_blueprint(api_equipo_bp)
    app.register_blueprint(api_pnj_roster_bp)
    app.register_blueprint(api_rag_bp)
    app.register_blueprint(api_screen_config_bp)
    app.register_blueprint(api_torch_bp)
    app.register_blueprint(api_youtube_links_bp)
    app.register_blueprint(api_prepared_media_bp)
    app.register_blueprint(api_escenas_bp)
    app.register_blueprint(escenario_ficheros_bp)
    app.register_blueprint(api_table_bp)
    app.register_blueprint(api_peticiones_bp)
    app.register_blueprint(campana_bp)
    app.register_blueprint(mapa_bp)
    app.register_blueprint(mundos_bp)
    app.register_blueprint(mundos_pagina_bp)
    app.register_blueprint(orco_bp)
    app.register_blueprint(red_bp)
    app.register_blueprint(sistema_bp)
    app.register_blueprint(relaciones_bp)
    app.register_blueprint(ayuda_bp)

    db.init_app(app)

    @app.before_request
    def _solo_jugadores_por_internet():                          # el enlace público (Funnel) no tiene contraseña: solo lo de los jugadores
        from utils.publico import permitido_por_internet
        from flask import jsonify, redirect, request
        if "Tailscale-Funnel-Request" not in request.headers or permitido_por_internet(request.method, request.path):
            return None
        if request.method == "GET" and not request.path.startswith("/api/"):
            return redirect("/view/ficha?elegir=1")
        return jsonify({"error": "esto no está disponible desde el enlace público de internet"}), 403

    @app.context_processor
    def _mundo_activo():                                         # el mundo en el que se está, disponible en todas las plantillas
        from modulos.hexmapa import servidor as hexmapa
        from modulos.hexmapa import mundos
        return {"mundo_activo": hexmapa.MUNDO, "herramientas": mundos.herramientas(hexmapa.MUNDO)}

    return app


def main():
    """
    Run the Flask application.
    This function creates a Flask app instance, seeds the database with initial data, and starts the development server. 
    The host and port can be configured via environment variables (HOST and PORT), defaulting to 0.0.0.0:5001.
    Environment Variables:
        HOST (str): The host address to bind the server to. Defaults to "0.0.0.0".
        PORT (str): The port number to bind the server to. Defaults to "5001".
    Returns:
        None: Starts the Flask development server (blocking call).
    """
    app = create_app()
    seed_db(app)

    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "5001"))
    print(f"🚀 O.R.C.O. en marcha: en este ordenador, http://127.0.0.1:{port}/master")
    if host in ("0.0.0.0", ""):
        from utils.red_local import ips_locales
        ips = ips_locales()
        for d in ips:
            donde = "desde fuera de casa (Tailscale)" if d["tipo"] == "tailscale" else "en la misma Wi-Fi"
            print(f"📱 Jugadores {donde}: http://{d['ip']}:{port}/view/ficha?elegir=1")
        from utils import nombre_local
        nombre = nombre_local.anunciar(port, [d["ip"] for d in ips if d["tipo"] == "local"])
        if nombre:
            print(f"📱 O con nombre, en la misma Wi-Fi: http://{nombre}:{port}/view/ficha?elegir=1"
                  " (iPhone, iPad, Mac y Windows; en Android, mejor el QR)")
        if ips:
            print(f"   Códigos QR para escanear: http://127.0.0.1:{port}/jugadores")
            import platform
            sistema = platform.system()
            if sistema == "Darwin":
                print("   La primera vez, el Mac pregunta si Python puede «aceptar conexiones entrantes»: pulsa Permitir"
                      " (si no, los móviles no entran).")
            elif sistema == "Windows":
                print("   La primera vez, Windows pregunta si Python puede comunicarse en la red: marca «redes privadas» y Permitir"
                      " (si no, los móviles no entran).")
            else:
                print(f"   Si usas un cortafuegos (ufw), abre el puerto: sudo ufw allow {port}/tcp")
        else:
            print("📱 No encuentro ninguna red: conecta este ordenador a la Wi-Fi para que entren los jugadores.")
    else:
        print(f"ℹ️  Solo se escucha en {host} (HOST): los móviles de los jugadores no podrán entrar.")
    if os.environ.get("ORCO_ABRIR"):                   # run.sh / run.bat: abrir el navegador cuando ya se esté escuchando
        _abrir_navegador_al_arrancar(port, os.environ["ORCO_ABRIR"])
    app.run(host=host, port=port, threaded=True)


def _abrir_navegador_al_arrancar(port: int, ruta: str) -> None:
    """Abre el navegador en http://127.0.0.1:<port><ruta> en cuanto el servidor acepta conexiones (hasta 60 s).
    Antes se abría a los 2 segundos a ciegas: si el arranque tardaba (un Mac sin red), la página se quedaba esperando."""
    import socket
    import threading
    import time
    import webbrowser

    def esperar_y_abrir():
        fin = time.time() + 60
        while time.time() < fin:
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=1):
                    break
            except OSError:
                time.sleep(0.3)
        url = f"http://127.0.0.1:{port}{ruta if ruta.startswith('/') else '/intro'}"
        if not webbrowser.open(url):
            print(f"👉 Abre el navegador en {url}")

    threading.Thread(target=esperar_y_abrir, daemon=True).start()


if __name__ == "__main__":
    main()
