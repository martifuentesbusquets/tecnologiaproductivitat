"""Normalización de registros al esquema común (SCRUM-13).

Todas las horas se guardan en UTC para poder comparar y ordenar eventos de
orígenes distintos. Las reglas que dependan de la hora local tienen que
convertirla antes.
"""
from dataclasses import dataclass
from datetime import timezone
from pathlib import Path

from seculog.eventos import Evento
from seculog.ingesta import MAX_LINEAS, leer_archivo

ARCHIVOS = {"ssh": "ssh.log", "api": "api.jsonl", "web": "web.log"}

SIN_USUARIO = "-"
ACCIONES_SSH = {"Accepted": "login_correcto", "Failed": "login_fallido"}


def normalizar(registro, origen):
    """Convierte un registro de la ingesta en un Evento."""
    if origen == "ssh":
        accion, codigo = ACCIONES_SSH[registro["resultado"]], registro["resultado"]
    elif origen in ("api", "web"):
        accion, codigo = f"{registro['metodo']} {registro['ruta']}", str(registro["codigo"])
    else:
        raise ValueError(f"origen desconocido: {origen}")
    return Evento(
        hora=registro["hora"].astimezone(timezone.utc),
        origen=origen,
        ip=registro["ip"],
        usuario=registro["usuario"] or SIN_USUARIO,
        accion=accion,
        codigo=codigo,
    )


@dataclass
class Carga:
    """Eventos de todos los orígenes y líneas que no se pudieron usar."""

    eventos: list
    corruptas: int = 0
    truncados: tuple = ()


def cargar_eventos(carpeta, max_lineas=MAX_LINEAS):
    """Lee los archivos de logs de una carpeta y ordena sus eventos por hora.

    Los archivos que no existen se saltan. Si no hay ninguno, lanza
    FileNotFoundError. truncados indica los orígenes que superan max_lineas.
    """
    carpeta = Path(carpeta)
    presentes = {origen: carpeta / nombre for origen, nombre in ARCHIVOS.items()
                 if (carpeta / nombre).is_file()}
    if not presentes:
        raise FileNotFoundError(f"no hay archivos de logs en {carpeta}")
    eventos, corruptas, truncados = [], 0, []
    for origen, ruta in presentes.items():
        lectura = leer_archivo(ruta, origen, max_lineas)
        corruptas += lectura.corruptas
        if lectura.truncado:
            truncados.append(origen)
        for registro in lectura.registros:
            try:
                eventos.append(normalizar(registro, origen))
            except OverflowError:  # Fecha fuera del rango que admite datetime.
                corruptas += 1
    eventos.sort(key=lambda evento: evento.hora)
    return Carga(eventos, corruptas, tuple(truncados))
