"""Esquema común de eventos (SCRUM-13)."""
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Evento:
    """Un acceso o una petición, con los mismos campos para cualquier origen.

    hora     fecha y hora en UTC
    origen   ssh, api o web
    ip       dirección IP del cliente, tal como aparece en el log
    usuario  nombre del usuario, o "-" si el log no lo indica
    accion   login_correcto o login_fallido en SSH; método y ruta en API y web
    codigo   Accepted o Failed en SSH; código HTTP en API y web
    """

    hora: datetime
    origen: str
    ip: str
    usuario: str
    accion: str
    codigo: str
