# SecuLog Guard: arquitectura

Flujo: ingesta -> normalizacion -> reglas -> alertas -> informe

## Amenazas (STRIDE)
| Amenaza | Riesgo | Medida |
|---|---|---|
| Spoofing | IP o usuario falsos en el log | validar la IP |
| Tampering | log manipulado | abrir solo en lectura |
| Repudiation | no saber que alerto | informe con fecha y regla |
| Information disclosure | secretos en el repo | variables de entorno |
| Denial of service | archivo enorme | limite de lineas |
| Elevation of privilege | ejecutar contenido del log | nunca se evalua |

## Definition of Done
Codigo en develop, probado, revisado por el otro y con commit que cita la incidencia.
