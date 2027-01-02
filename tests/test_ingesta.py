import json
import unittest

from seculog import ingesta


class LectorSSH(unittest.TestCase):
    LINEA = ("2026-12-28T11:30:00+01:00 srv01 sshd[1200]: Failed password "
             "for admin from 203.0.113.50 port 50022 ssh2")

    def test_linea_valida(self):
        registro = ingesta.leer_linea_ssh(self.LINEA)
        self.assertEqual(registro["ip"], "203.0.113.50")
        self.assertEqual(registro["usuario"], "admin")
        self.assertEqual(registro["resultado"], "Failed")
        self.assertEqual(registro["hora"].isoformat(), "2026-12-28T11:30:00+01:00")

    def test_linea_invalida(self):
        for linea in ("", "#### linea cortada", "2026-12-28T10:",
                      self.LINEA.replace("2026-12-28", "2026-13-40"),
                      self.LINEA.replace("+01:00", "")):
            with self.subTest(linea=linea), self.assertRaises(ValueError):
                ingesta.leer_linea_ssh(linea)


class LectorAPI(unittest.TestCase):
    DATOS = {"time": "2026-12-28T16:45:00+01:00", "ip": "203.0.113.77", "user": None,
             "method": "GET", "path": "/v1/admin/0", "status": 403}

    def test_linea_valida(self):
        registro = ingesta.leer_linea_api(json.dumps(self.DATOS))
        self.assertEqual(registro["codigo"], 403)
        self.assertEqual(registro["ruta"], "/v1/admin/0")
        self.assertIsNone(registro["usuario"])

    def test_linea_invalida(self):
        sin_ip = {clave: valor for clave, valor in self.DATOS.items() if clave != "ip"}
        casos = ["", '{"time": "2026-12-28T12:00', "null", "[]", json.dumps(sin_ip),
                 json.dumps({**self.DATOS, "status": "403"}),
                 json.dumps({**self.DATOS, "time": 5}),
                 json.dumps({**self.DATOS, "user": 7})]
        for linea in casos:
            with self.subTest(linea=linea), self.assertRaises(ValueError):
                ingesta.leer_linea_api(linea)


class LectorWeb(unittest.TestCase):
    LINEA = ('192.0.2.40 - - [28/Dec/2026:13:05:00 +0100] '
             '"GET /panel/no-existe HTTP/1.1" 404 512')

    def test_linea_valida(self):
        registro = ingesta.leer_linea_web(self.LINEA)
        self.assertEqual(registro["ip"], "192.0.2.40")
        self.assertEqual(registro["codigo"], 404)
        self.assertIsNone(registro["usuario"])
        self.assertEqual(registro["hora"].isoformat(), "2026-12-28T13:05:00+01:00")

    def test_linea_invalida(self):
        for linea in ("", "GET /panel sin formato", "- - - [] 200",
                      self.LINEA.replace("28/Dec", "40/Dec")):
            with self.subTest(linea=linea), self.assertRaises(ValueError):
                ingesta.leer_linea_web(linea)


if __name__ == "__main__":
    unittest.main()
