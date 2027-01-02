"""Ingesta de logs (SCRUM-12).

Cada lector recibe una línea y devuelve un registro con los campos propios de
su origen. Si la línea no es válida, lanza ValueError.
"""
import json
import re
from datetime import datetime

_SSH = re.compile(
    r"(?P<hora>\S+) \S+ sshd\[\d+\]: (?P<resultado>Accepted|Failed) password "
    r"for (?P<usuario>\S+) from (?P<ip>\S+) port \d+ ssh2"
)

_WEB = re.compile(
    r'(?P<ip>\S+) - (?P<usuario>\S+) \[(?P<hora>[^\]]+)\] '
    r'"(?P<metodo>[A-Z]+) (?P<ruta>\S+) HTTP/[\d.]+" (?P<codigo>\d{3}) (?:\d+|-)'
)


def _hora_iso(texto):
    hora = datetime.fromisoformat(texto)
    if hora.tzinfo is None:
        raise ValueError("la hora no indica zona horaria")
    return hora


def leer_linea_ssh(linea):
    """Lee una línea de sshd con fecha ISO."""
    campos = _SSH.fullmatch(linea)
    if campos is None:
        raise ValueError("no es una línea de acceso de sshd")
    return {
        "hora": _hora_iso(campos["hora"]),
        "ip": campos["ip"],
        "usuario": campos["usuario"],
        "resultado": campos["resultado"],
    }


def leer_linea_api(linea):
    """Lee una línea de la API: un objeto JSON."""
    datos = json.loads(linea)
    if not isinstance(datos, dict):
        raise ValueError("la línea no es un objeto JSON")
    try:
        hora, ip, usuario = datos["time"], datos["ip"], datos["user"]
        metodo, ruta, codigo = datos["method"], datos["path"], datos["status"]
    except KeyError as falta:
        raise ValueError(f"falta el campo {falta}") from None
    if not all(isinstance(campo, str) for campo in (hora, ip, metodo, ruta)):
        raise ValueError("un campo de texto tiene otro tipo")
    if usuario is not None and not isinstance(usuario, str):
        raise ValueError("el usuario no es texto")
    if type(codigo) is not int:
        raise ValueError("el código no es un número entero")
    return {
        "hora": _hora_iso(hora),
        "ip": ip,
        "usuario": usuario,
        "metodo": metodo,
        "ruta": ruta,
        "codigo": codigo,
    }


def leer_linea_web(linea):
    """Lee una línea del panel web en formato «common» de Apache."""
    campos = _WEB.fullmatch(linea)
    if campos is None:
        raise ValueError("no sigue el formato común de Apache")
    return {
        "hora": datetime.strptime(campos["hora"], "%d/%b/%Y:%H:%M:%S %z"),
        "ip": campos["ip"],
        "usuario": None if campos["usuario"] == "-" else campos["usuario"],
        "metodo": campos["metodo"],
        "ruta": campos["ruta"],
        "codigo": int(campos["codigo"]),
    }
