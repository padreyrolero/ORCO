"""Nombre fácil en la red local: http://orco.local:5001 en vez de la IP (mDNS, lo mismo que usan las impresoras).

Se anuncia con la librería zeroconf, sin internet y sin servidor de nombres: cada aparato de la Wi-Fi lo pregunta y este
ordenador contesta. Lo entienden iPhone, iPad, Mac, Windows 10/11 y Linux con avahi; muchos Android no, así que los
códigos QR (con la IP) siguen siendo la forma segura de entrar.

Si en la misma red ya hay otro O.R.C.O. anunciándose con ese nombre (otro portátil, o dos instancias en el mismo equipo),
se usa el siguiente libre: orco-2.local, orco-3.local…

  ORCO_NOMBRE_LOCAL=orco      el nombre a anunciar (por defecto «orco»); «no» para no anunciar ninguno.

Si zeroconf no está instalado o la red no lo permite, no pasa nada: se sigue con la IP y los QR.
"""
import atexit
import os
import re
import socket
import threading

try:
    from zeroconf import IPVersion, ServiceBrowser, ServiceInfo, Zeroconf
except ImportError:                                              # instalaciones de antes: run.sh lo instala al arrancar si falta
    Zeroconf = None

TIPO = "_orco._tcp.local."                                       # el servicio propio de O.R.C.O.: así se ven unos a otros
_estado = {"nombre": None, "zc": None, "info": None}


def _base() -> str | None:
    nombre = os.environ.get("ORCO_NOMBRE_LOCAL", "orco").strip().lower()
    if nombre in ("", "no", "0", "false"):
        return None
    nombre = re.sub(r"[^a-z0-9-]", "-", nombre).strip("-")[:40]
    return nombre or None


def _ocupados(zc, espera: float = 1.5) -> set[str]:
    """Los nombres (orco, orco-2…) que ya anuncian otros O.R.C.O. de la red."""
    vistos: set[str] = set()
    listo = threading.Event()

    class Oyente:
        def add_service(self, zc_, tipo, nombre):
            info = zc_.get_service_info(tipo, nombre, timeout=800)
            if info and info.server:
                vistos.add(info.server.rstrip(".").removesuffix(".local").lower())

        def update_service(self, *a):
            pass

        def remove_service(self, *a):
            pass

    navegador = ServiceBrowser(zc, TIPO, Oyente())
    listo.wait(espera)
    navegador.cancel()
    return vistos


def anunciar(port: int, ips: list[str]) -> str | None:
    """Anuncia <nombre>.local con las IP de la red local (no las de Tailscale) y devuelve «orco.local» (o el que tocó),
    o None si no se ha podido o está desactivado. Se deja de anunciar al cerrar O.R.C.O."""
    base = _base()
    if not base or Zeroconf is None or not ips:
        return None
    try:
        zc = Zeroconf(interfaces=ips, ip_version=IPVersion.V4Only)
    except OSError:
        return None
    try:
        ocupados = _ocupados(zc)
        nombre = next(n for n in [base] + [f"{base}-{i}" for i in range(2, 10)] if n not in ocupados)
        info = ServiceInfo(TIPO, f"O.R.C.O. {nombre}.{TIPO}", addresses=[socket.inet_aton(ip) for ip in ips], port=port,
                           server=f"{nombre}.local.", properties={"ruta": "/view/ficha?elegir=1"})
        zc.register_service(info, allow_name_change=True)
    except Exception:                                            # zeroconf puede fallar de muchas formas según la red
        try:
            zc.close()
        except Exception:
            pass
        return None
    _estado.update(nombre=f"{nombre}.local", zc=zc, info=info)
    atexit.register(retirar)
    return _estado["nombre"]


def retirar() -> None:
    zc, info = _estado["zc"], _estado["info"]
    if not zc:
        return
    try:
        if info:
            zc.unregister_service(info)
        zc.close()
    except Exception:
        pass
    _estado.update(nombre=None, zc=None, info=None)


def nombre() -> str | None:
    """El nombre que se está anunciando («orco.local»), o None."""
    return _estado["nombre"]
