"""Ingesta de logs (SCRUM-12).

Cada lector recibe una línea y devuelve un registro con los campos propios de
su origen. Si la línea no es válida, lanza ValueError. leer_archivo() aplica el
lector a un archivo entero, omite las líneas corruptas y las cuenta.
"""
import json
import re
from dataclasses import dataclass
from datetime import datetime

MAX_LINEAS = 1_000_000  # Evita que un archivo enorme agote la memoria.

_SSH = re.compile(
    r"(?P<hora>\S+) \S+ sshd\[\d+\]: (?P<resultado>Accepted|Failed) password "
    r"for (?:invalid user )?(?P<usuario>\S+) from (?P<ip>\S+) port \d+ ssh2"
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


LECTORES = {"ssh": leer_linea_ssh, "api": leer_linea_api, "web": leer_linea_web}


@dataclass
class Lectura:
    """Resultado de leer un archivo."""

    registros: list
    corruptas: int = 0
    truncado: bool = False


def leer_archivo(ruta, origen, max_lineas=MAX_LINEAS):
    """Lee un archivo de logs del origen indicado: ssh, api o web.

    El archivo se abre solo en lectura. Las líneas vacías no cuentan y las
    corruptas se omiten. Si hay más de max_lineas, el resto no se lee y
    truncado queda en True.
    """
    try:
        lector = LECTORES[origen]
    except KeyError:
        raise ValueError(f"origen desconocido: {origen}") from None
    lectura = Lectura(registros=[])
    with open(ruta, encoding="utf-8", errors="replace") as archivo:
        for numero, linea in enumerate(archivo, start=1):
            if numero > max_lineas:
                lectura.truncado = True
                break
            linea = linea.strip()
            if not linea:
                continue
            try:
                lectura.registros.append(lector(linea))
            except (ValueError, RecursionError):
                lectura.corruptas += 1
    return lectura
