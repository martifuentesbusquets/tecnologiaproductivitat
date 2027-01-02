# SecuLog Guard

Auditoría básica de logs de SSH, API y web. Necesita Python 3.11 o posterior y
no usa librerías externas.

## Qué hay hecho
- `data/`: logs sintéticos para las pruebas.
- `seculog/ingesta.py`: lee los tres formatos y cuenta las líneas corruptas.
- `seculog/normalizacion.py`: convierte todo a eventos con los mismos campos.

## Pruebas
`python -m unittest`
