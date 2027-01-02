"""Ingesta de logs (SCRUM-12).

Cada lector recibe una línea y devuelve un registro con los campos propios de
su origen. Si la línea no es válida, lanza ValueError.
"""
import re
from datetime import datetime

_SSH = re.compile(
    r"(?P<hora>\S+) \S+ sshd\[\d+\]: (?P<resultado>Accepted|Failed) password "
    r"for (?P<usuario>\S+) from (?P<ip>\S+) port \d+ ssh2"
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
