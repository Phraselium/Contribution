"""M1 · Ronda 15 (a posteriori, D36): descarga y registro de las ediciones más recientes, CON red.

Familia «r15» (data/raw/r15/): ediciones posteriores de tres tablas del INE ya usadas (población por país de nacimiento, salario mensual de la EPA y
saldos migratorios). Las anteriores se conservan. Los trimestres de la EPA de 2026 ya estaban registrados (familias epa y a2).
Uso: python3 src/m1/r15_descarga.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fuentes  # noqa: E402

FAM = "r15"
LIC_INE = "INE: reutilización libre citando la fuente (https://www.ine.es/aviso_legal)"
FICHEROS = [
    ("https://www.ine.es/jaxiT3/files/t/es/csv_bdsc/56937.csv", "ine_t56937.csv", "1-1-2026",
     "ECP: población nacional por país de nacimiento, edad quinquenal y sexo, hasta el 1 de enero de 2026", True),
    ("https://www.ine.es/jaxiT3/files/t/es/csv_bdsc/66240.csv", "ine_t66240.csv", "2025",
     "EPA: salarios medios mensuales por tipo de jornada, nacionalidad y decil, 2012-2025", False),
    ("https://www.ine.es/jaxiT3/files/t/es/csv_bdsc/69765.csv", "ine_t69765.csv", "2025",
     "Estadística de Migraciones: saldos por provincia, sexo, edad y país de nacimiento, 2021-2025", True),
]


def main() -> int:
    for url, nombre, ed, desc, grande in FICHEROS:
        q = fuentes.RAW / FAM / ("grandes" if grande else "") / nombre   # la URL ya estaba registrada con la edición anterior
        p = q if q.exists() else fuentes.descargar(url, FAM, nombre, LIC_INE, ed, desc, no_versionar=grande)
        print("ok  ", p.relative_to(fuentes.RAIZ).as_posix(), p.stat().st_size, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
