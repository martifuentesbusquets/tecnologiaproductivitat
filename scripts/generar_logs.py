"""Genera los logs sintéticos de SecuLog Guard (SCRUM-11).

Uso: python scripts/generar_logs.py
Escribe data/ssh.log, data/api.jsonl y data/web.log. Con la misma semilla
siempre salen los mismos archivos. Las IP son de rangos reservados para
documentación (RFC 5737) y los usuarios son inventados.
"""
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

SEMILLA = 11
ZONA = timezone(timedelta(hours=1))
DIA = datetime(2026, 12, 28, tzinfo=ZONA)
DATA = Path(__file__).resolve().parent.parent / "data"

USUARIOS = {"ana": "192.0.2.10", "luis": "192.0.2.11", "marta": "192.0.2.12"}
IP_FUERZA_BRUTA = "203.0.113.50"
IP_FUERA_HORARIO = "198.51.100.23"
IP_PICO_403 = "203.0.113.77"


def hora(h, m=0, s=0):
    return DIA + timedelta(hours=h, minutes=m, seconds=s)


def hora_laboral(rng):
    """Instante al azar entre las 08:00 y las 18:59."""
    return hora(8) + timedelta(seconds=rng.randrange(11 * 3600))


def ssh(t, usuario, ip, ok):
    resultado = "Accepted" if ok else "Failed"
    linea = f"{t.isoformat()} srv01 sshd[1200]: {resultado} password for {usuario} from {ip} port 50022 ssh2"
    return t, linea


def api(t, usuario, ip, ruta, codigo):
    evento = {"time": t.isoformat(), "ip": ip, "user": usuario,
              "method": "GET", "path": ruta, "status": codigo}
    return t, json.dumps(evento)


def web(t, usuario, ip, ruta, codigo):
    marca = t.strftime("%d/%b/%Y:%H:%M:%S %z")
    return t, f'{ip} - {usuario} [{marca}] "GET {ruta} HTTP/1.1" {codigo} 512'


def logs_ssh(rng):
    filas = [ssh(hora_laboral(rng), u, ip, True) for u, ip in USUARIOS.items() for _ in range(8)]
    # Límites del horario permitido: no deben avisar.
    filas += [ssh(hora(7), "ana", USUARIOS["ana"], True),
              ssh(hora(19, 59, 59), "luis", USUARIOS["luis"], True)]
    # Casi fuerza bruta: 4 fallos en 30 s, y 5 fallos repartidos en 8 min.
    filas += [ssh(hora(9, 15, 10 * i), "luis", USUARIOS["luis"], False) for i in range(4)]
    filas += [ssh(hora(12, 2 * i), "marta", USUARIOS["marta"], False) for i in range(5)]
    # ANOMALÍA 1: 8 fallos en 35 s desde una misma IP.
    filas += [ssh(hora(11, 30, 5 * i), "admin", IP_FUERZA_BRUTA, False) for i in range(8)]
    # ANOMALÍA 2: acceso correcto a las 03:12.
    filas.append(ssh(hora(3, 12, 44), "marta", IP_FUERA_HORARIO, True))
    return filas


def logs_api(rng):
    rutas = ["/v1/pedidos", "/v1/clientes", "/v1/estado"]
    filas = [api(hora_laboral(rng), u, ip, rng.choice(rutas), 200)
             for u, ip in USUARIOS.items() for _ in range(15)]
    # Casi un pico: 9 respuestas 403 en 40 s.
    filas += [api(hora(10, 20, 5 * i), "ana", USUARIOS["ana"], "/v1/admin", 403) for i in range(9)]
    # ANOMALÍA 3: 14 respuestas 401/403 en 39 s desde una misma IP.
    filas += [api(hora(16, 45, 3 * i), None, IP_PICO_403, f"/v1/admin/{i}", 401 if i % 2 else 403)
              for i in range(14)]
    return filas


def logs_web(rng):
    rutas = ["/panel", "/panel/informes", "/panel/perfil"]
    filas = [web(hora_laboral(rng), u, ip, rng.choice(rutas), 200)
             for u, ip in USUARIOS.items() for _ in range(12)]
    filas += [web(hora(13, 5), "-", "192.0.2.40", "/panel/no-existe", 404),
              web(hora(17, 40), "luis", USUARIOS["luis"], "/panel/admin", 403)]
    return filas


def guardar(nombre, filas, corruptas):
    """Ordena por hora e intercala líneas corruptas para probar la ingesta."""
    lineas = [linea for _, linea in sorted(filas, key=lambda f: f[0])]
    for i, mala in enumerate(corruptas, start=1):
        lineas.insert(i * len(lineas) // (len(corruptas) + 1), mala)
    (DATA / nombre).write_text("\n".join(lineas) + "\n", encoding="utf-8", newline="\n")
    print(f"{nombre}: {len(lineas)} líneas ({len(corruptas)} corruptas)")


def main():
    rng = random.Random(SEMILLA)
    DATA.mkdir(exist_ok=True)
    guardar("ssh.log", logs_ssh(rng), ["#### linea cortada", "2026-12-28T10:"])
    guardar("api.jsonl", logs_api(rng), ['{"time": "2026-12-28T12:00', "null"])
    guardar("web.log", logs_web(rng), ["GET /panel sin formato", "- - - [] 200"])


if __name__ == "__main__":
    main()
