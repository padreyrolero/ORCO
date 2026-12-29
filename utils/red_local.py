"""Direcciones de este ordenador en la red, para que los jugadores entren desde el móvil o la tele.

Solo biblioteca estándar y sin salir a internet: funciona también sin conexión, con la Wi-Fi de casa o la de un
móvil compartiendo datos. Primero van las de la red local (192.168…, 10…, 172.16-31…); después, si hay, la de
Tailscale (100.64-127…), que sirve para entrar desde fuera de casa. Para esa se ofrece su nombre de MagicDNS
(equipo.tailnet.ts.net) en vez de la IP, si Tailscale lo da: es el que el jugador reconoce y no cambia.
"""
import functools
import ipaddress
import json
import os
import platform
import re
import socket
import subprocess
import threading
import time

TAILSCALE = ipaddress.ip_network("100.64.0.0/10")


def _tipo(ip: str) -> str | None:
    """'local', 'tailscale' o None si la dirección no le sirve a un jugador (bucle local, enlace local, pública…)."""
    try:
        d = ipaddress.ip_address(ip)
    except ValueError:
        return None
    if d.version != 4 or d.is_loopback or d.is_link_local:
        return None
    if d in TAILSCALE:
        return "tailscale"
    return "local" if d.is_private else None


IPV4 = r"(\d{1,3}(?:\.\d{1,3}){3})"
# Interfaces que no llevan a ningún jugador: Docker, máquinas virtuales, puentes y túneles del propio sistema.
VIRTUAL = re.compile(r"^(docker|br-|veth|virbr|vmnet|vboxnet|lxc|lxd|cni|flannel|podman|bridge\d|utun|awdl|llw|gif|stf)|vEthernet|VirtualBox|VMware|WSL|Hyper-V", re.I)


def _linux() -> list[tuple[str, str]]:
    salida = subprocess.run(["ip", "-4", "-o", "addr", "show"], capture_output=True, text=True, timeout=3).stdout
    return re.findall(rf"^\d+:\s+(\S+)\s+inet {IPV4}/", salida, re.M)


def _mac() -> list[tuple[str, str]]:
    salida, pares, interfaz = subprocess.run(["ifconfig"], capture_output=True, text=True, timeout=3).stdout, [], ""
    for linea in salida.splitlines():
        if linea and not linea[0].isspace():
            interfaz = linea.split(":")[0]
        elif m := re.search(rf"\binet (?:addr:)?{IPV4}\b", linea):
            pares.append((interfaz, m.group(1)))
    return pares


def _windows() -> list[tuple[str, str]]:
    salida, pares, adaptador = subprocess.run(["ipconfig"], capture_output=True, text=True, timeout=3).stdout, [], ""
    for linea in salida.splitlines():
        if linea and not linea[0].isspace() and linea.rstrip().endswith(":"):
            adaptador = linea.rstrip(": ")
        elif m := re.search(rf"IPv4[^:]*:\s*{IPV4}", linea):
            pares.append((adaptador, m.group(1)))
    return pares


def _desde_sistema() -> list[tuple[str, str]]:
    """(interfaz, IPv4) de cada interfaz, preguntando al sistema (ip en Linux, ifconfig en Mac, ipconfig en Windows)."""
    lector = {"Linux": _linux, "Windows": _windows}.get(platform.system(), _mac)
    try:
        return lector()
    except (OSError, subprocess.SubprocessError):
        return []


def _por_ruta() -> list[str]:
    """La IP con la que este equipo saldría hacia fuera (no envía nada: un connect UDP solo elige la interfaz)."""
    ips = []
    for destino in ("192.168.255.255", "10.255.255.255", "8.8.8.8"):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect((destino, 9))
            ips.append(s.getsockname()[0])
        except OSError:
            pass
        finally:
            s.close()
    return ips


# Dónde está la orden «tailscale» en cada sistema (en Mac va dentro de la aplicación si no se instaló la de terminal)
TAILSCALE_CLI = ("tailscale", "/Applications/Tailscale.app/Contents/MacOS/Tailscale",
                 os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Tailscale", "tailscale.exe"))


@functools.lru_cache(maxsize=1)
def nombre_tailscale() -> str | None:
    """El nombre MagicDNS de este equipo en Tailscale (p. ej. mi-portatil.tail1234.ts.net) o None si no lo hay."""
    for orden in TAILSCALE_CLI:
        try:
            salida = subprocess.run([orden, "status", "--json"], capture_output=True, text=True, timeout=3)
        except (OSError, subprocess.SubprocessError):
            continue
        try:
            nombre = (json.loads(salida.stdout).get("Self") or {}).get("DNSName") or ""
        except ValueError:
            continue
        nombre = nombre.rstrip(".")
        if re.fullmatch(r"[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+", nombre):
            return nombre
    return None


def _por_nombre(espera: float = 1.0) -> list[str]:
    """Las IP del nombre de este equipo. Sin red, en Mac resolver el propio nombre puede tardar decenas de segundos
    (y O.R.C.O. no arrancaría mientras): se pregunta en un hilo aparte y, si no contesta a tiempo, se sigue sin ellas."""
    salida: list[str] = []

    def preguntar():
        try:
            salida.extend(a[4][0] for a in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET))
        except OSError:
            pass

    hilo = threading.Thread(target=preguntar, daemon=True)
    hilo.start()
    hilo.join(espera)
    return list(salida) if not hilo.is_alive() else []


def ips_locales() -> list[dict]:
    """[{"ip": "192.168.1.20", "tipo": "local"}, …]: primero la de salida a la red, luego el resto; Tailscale al final."""
    interfaces = _desde_sistema()
    vistas = {ip for nombre, ip in interfaces                            # las virtuales no se ofrecen, salvo Tailscale
              if VIRTUAL.search(nombre) and _tipo(ip) != "tailscale"}            # (que en Mac va por un utun)
    candidatas = _por_ruta() + [ip for _, ip in interfaces] + _por_nombre()
    locales, tailscale = [], []
    for ip in candidatas:
        tipo = _tipo(ip)
        if tipo and ip not in vistas:
            vistas.add(ip)
            (locales if tipo == "local" else tailscale).append({"ip": ip, "tipo": tipo})
    if tailscale and (nombre := nombre_tailscale()):              # una sola entrada de Tailscale, con su nombre
        tailscale = [{"ip": nombre, "tipo": "tailscale", "ip_numerica": tailscale[0]["ip"]}]
    return locales + tailscale


# --- Abrir la mesa a internet con Tailscale Funnel (para jugadores sin Tailscale) -----------------------------------
# Funnel solo admite los puertos HTTPS 443, 8443 y 10000. Es opcional: sin la orden «tailscale» (o sin Funnel activado en
# la cuenta) el panel de /jugadores dice que no está disponible y todo lo demás sigue igual.
FUNNEL_PUERTO = int(os.environ.get("ORCO_FUNNEL_PUERTO", "8443"))
_cierre = {"timer": None, "hasta": None}                          # cierre automático (en memoria: se pierde si se reinicia O.R.C.O.)


def _tailscale(*args: str, timeout: int = 20):
    """Ejecuta «tailscale <args>»; None si no hay ninguna orden instalada."""
    for orden in TAILSCALE_CLI:
        try:
            return subprocess.run([orden, *args], capture_output=True, text=True, timeout=timeout)
        except FileNotFoundError:
            continue
        except (OSError, subprocess.SubprocessError) as e:
            return subprocess.CompletedProcess(args, 1, "", str(e))
    return None


def _proxy_del_funnel(nombre: str) -> tuple[bool, str | None]:
    """(abierto a internet, a dónde apunta) para nuestro puerto HTTPS de Funnel."""
    r = _tailscale("serve", "status", "--json", timeout=5)
    try:
        datos = json.loads(r.stdout) if r and r.returncode == 0 and r.stdout.strip() else {}
    except ValueError:
        datos = {}
    clave = f"{nombre}:{FUNNEL_PUERTO}"
    destino = (((datos.get("Web") or {}).get(clave) or {}).get("Handlers") or {}).get("/", {}).get("Proxy")
    return bool((datos.get("AllowFunnel") or {}).get(clave)), destino


def funnel_estado(puerto_local: str) -> dict:
    """{"disponible", "activo", "url", "hasta", "motivo"}: si esta instancia (puerto_local) está abierta a internet."""
    nombre = nombre_tailscale()
    if not nombre:
        return {"disponible": False, "activo": False, "motivo": "Tailscale no está instalado o no está conectado en este ordenador."}
    abierto, destino = _proxy_del_funnel(nombre)
    propio = destino in (f"http://127.0.0.1:{puerto_local}", f"http://localhost:{puerto_local}")
    if destino and not propio:
        return {"disponible": False, "activo": False, "motivo": f"El puerto {FUNNEL_PUERTO} de Funnel ya lo usa otra cosa ({destino})."}
    return {"disponible": True, "activo": bool(abierto and propio), "url": f"https://{nombre}:{FUNNEL_PUERTO}",
            "hasta": _cierre["hasta"] if abierto and propio else None}


def _cancelar_cierre() -> None:
    if _cierre["timer"]:
        _cierre["timer"].cancel()
    _cierre["timer"] = _cierre["hasta"] = None


def funnel_cerrar(puerto_local: str) -> tuple[bool, str]:
    """Cierra el Funnel, solo si apunta a esta instancia (no toca el de otras cosas)."""
    est = funnel_estado(puerto_local)
    if not est["disponible"]:
        return False, est["motivo"]
    _cancelar_cierre()
    if not est["activo"]:
        return True, "Ya estaba cerrado."
    r = _tailscale("funnel", f"--https={FUNNEL_PUERTO}", "off")
    return (r is not None and r.returncode == 0), ("Cerrado." if r and r.returncode == 0 else ((r.stderr or r.stdout).strip() if r else "No encuentro tailscale."))


def funnel_abrir(puerto_local: str, horas: float = 0) -> tuple[bool, str]:
    """Abre el Funnel hacia esta instancia. horas > 0: se cierra solo pasado ese tiempo."""
    est = funnel_estado(puerto_local)
    if not est["disponible"]:
        return False, est["motivo"]
    r = _tailscale("funnel", "--bg", f"--https={FUNNEL_PUERTO}", f"http://127.0.0.1:{puerto_local}", timeout=25)
    if r is None or r.returncode != 0:
        return False, ((r.stderr or r.stdout).strip() if r else "No encuentro tailscale.") or "Tailscale no pudo abrir Funnel."
    _cancelar_cierre()
    if horas and horas > 0:
        t = threading.Timer(horas * 3600, funnel_cerrar, args=(puerto_local,))
        t.daemon = True
        t.start()
        _cierre["timer"], _cierre["hasta"] = t, int(time.time() + horas * 3600)
    return True, "Abierto."
