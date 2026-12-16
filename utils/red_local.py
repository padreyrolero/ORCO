"""Direcciones de este ordenador en la red, para que los jugadores entren desde el móvil o la tele.

Solo biblioteca estándar y sin salir a internet: funciona también sin conexión, con la Wi-Fi de casa o la de un
móvil compartiendo datos. Primero van las de la red local (192.168…, 10…, 172.16-31…); después, si hay, la de
Tailscale (100.64-127…), que sirve para entrar desde fuera de casa.
"""
import ipaddress
import platform
import re
import socket
import subprocess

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


def ips_locales() -> list[dict]:
    """[{"ip": "192.168.1.20", "tipo": "local"}, …]: primero la de salida a la red, luego el resto; Tailscale al final."""
    interfaces = _desde_sistema()
    vistas = {ip for nombre, ip in interfaces                            # las virtuales no se ofrecen, salvo Tailscale
              if VIRTUAL.search(nombre) and _tipo(ip) != "tailscale"}            # (que en Mac va por un utun)
    candidatas = _por_ruta() + [ip for _, ip in interfaces]
    try:
        candidatas += [a[4][0] for a in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)]
    except OSError:
        pass
    locales, tailscale = [], []
    for ip in candidatas:
        tipo = _tipo(ip)
        if tipo and ip not in vistas:
            vistas.add(ip)
            (locales if tipo == "local" else tailscale).append({"ip": ip, "tipo": tipo})
    return locales + tailscale
