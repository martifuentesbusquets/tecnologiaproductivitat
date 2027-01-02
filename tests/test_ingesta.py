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


if __name__ == "__main__":
    unittest.main()
