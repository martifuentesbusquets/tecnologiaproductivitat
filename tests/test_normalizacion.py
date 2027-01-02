import shutil
import tempfile
import unittest
from dataclasses import astuple
from datetime import datetime, timezone
from pathlib import Path

from seculog import ingesta
from seculog.eventos import Evento
from seculog.normalizacion import cargar_eventos, normalizar

DATA = Path(__file__).resolve().parent.parent / "data"


def utc(hora, minuto):
    return datetime(2026, 12, 28, hora, minuto, tzinfo=timezone.utc)


class Normalizar(unittest.TestCase):
    def test_ssh(self):
        registro = ingesta.leer_linea_ssh(
            "2026-12-28T11:30:00+01:00 srv01 sshd[1200]: Failed password "
            "for admin from 203.0.113.50 port 50022 ssh2")
        self.assertEqual(
            normalizar(registro, "ssh"),
            Evento(utc(10, 30), "ssh", "203.0.113.50", "admin", "login_fallido", "Failed"))

    def test_api(self):
        registro = ingesta.leer_linea_api(
            '{"time": "2026-12-28T16:45:00+01:00", "ip": "203.0.113.77", "user": null, '
            '"method": "GET", "path": "/v1/admin/0", "status": 403}')
        self.assertEqual(
            normalizar(registro, "api"),
            Evento(utc(15, 45), "api", "203.0.113.77", "-", "GET /v1/admin/0", "403"))

    def test_web(self):
        registro = ingesta.leer_linea_web(
            '192.0.2.11 - luis [28/Dec/2026:17:40:00 +0100] "GET /panel/admin HTTP/1.1" 403 512')
        self.assertEqual(
            normalizar(registro, "web"),
            Evento(utc(16, 40), "web", "192.0.2.11", "luis", "GET /panel/admin", "403"))

    def test_origen_desconocido(self):
        with self.assertRaises(ValueError):
            normalizar({}, "ftp")


class CargarEventos(unittest.TestCase):
    def test_dataset(self):
        carga = cargar_eventos(DATA)
        self.assertEqual(len(carga.eventos), 44 + 68 + 38)
        self.assertEqual(carga.corruptas, 6)
        self.assertEqual(carga.truncados, ())
        self.assertEqual({evento.origen for evento in carga.eventos}, {"ssh", "api", "web"})

    def test_campos_completos_y_en_orden(self):
        eventos = cargar_eventos(DATA).eventos
        for evento in eventos:
            self.assertTrue(all(astuple(evento)), evento)
            self.assertEqual(evento.hora.tzinfo, timezone.utc)
        horas = [evento.hora for evento in eventos]
        self.assertEqual(horas, sorted(horas))

    def test_falta_un_archivo(self):
        with tempfile.TemporaryDirectory() as carpeta:
            shutil.copy(DATA / "ssh.log", carpeta)
            self.assertEqual(len(cargar_eventos(carpeta).eventos), 44)

    def test_carpeta_sin_logs(self):
        with tempfile.TemporaryDirectory() as carpeta, self.assertRaises(FileNotFoundError):
            cargar_eventos(carpeta)

    def test_archivo_truncado(self):
        self.assertEqual(cargar_eventos(DATA, max_lineas=50).truncados, ("api",))

    def test_fecha_fuera_de_rango(self):
        with tempfile.TemporaryDirectory() as carpeta:
            (Path(carpeta) / "ssh.log").write_text(
                "0001-01-01T00:00:00+01:00 srv01 sshd[1]: Failed password "
                "for a from 192.0.2.1 port 1 ssh2\n", encoding="utf-8")
            carga = cargar_eventos(carpeta)
        self.assertEqual((carga.eventos, carga.corruptas), ([], 1))


if __name__ == "__main__":
    unittest.main()
