"""Normalización de registros al esquema común (SCRUM-13)."""
from seculog.eventos import Evento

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
        hora=registro["hora"],
        origen=origen,
        ip=registro["ip"],
        usuario=registro["usuario"] or SIN_USUARIO,
        accion=accion,
        codigo=codigo,
    )
