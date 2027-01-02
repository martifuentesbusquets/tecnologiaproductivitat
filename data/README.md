# Dataset de logs sintéticos

Tres archivos inventados para probar SecuLog Guard. No hay datos personales reales: las IP son de rangos reservados para documentación (RFC 5737).

| Archivo | Formato | Eventos | Líneas corruptas |
|---|---|---|---|
| `ssh.log` | sshd con fecha ISO | 44 | 2 |
| `api.jsonl` | un JSON por línea | 68 | 2 |
| `web.log` | formato «common» de Apache | 38 | 2 |

## Alertas esperadas
| Regla | Origen | IP | Qué pasa |
|---|---|---|---|
| Fuerza bruta | SSH | 203.0.113.50 | 8 fallos en 35 s, desde las 11:30 |
| Fuera de horario | SSH | 198.51.100.23 | Acceso correcto de marta a las 03:12 |
| Pico de 401/403 | API | 203.0.113.77 | 14 respuestas en 39 s, desde las 16:45 |

## Casos que no deben avisar
- 4 fallos SSH en 30 s, y 5 fallos repartidos en 8 minutos.
- 9 respuestas 403 en 40 s.
- Accesos a las 07:00:00 y a las 19:59:59.

Para regenerarlo: `python scripts/generar_logs.py`
