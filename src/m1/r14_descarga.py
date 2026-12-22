"""M1 · Ronda 14 (a posteriori, D33): descarga y registro de las ediciones más recientes, CON red.

Familia «r14» (data/raw/r14/): microdatos de la Encuesta de Salud de España de 2023 y 2025 y tablas 28190 y 28202 de la Encuesta Anual de
Estructura Salarial, y nota de prensa de la ECP a 1-10-2026 (total provisional). Cada fichero queda registrado con URL, licencia, edición,
fecha de descarga y sha256 (src/m1/fuentes.py).
Uso: python3 src/m1/r14_descarga.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fuentes  # noqa: E402

FAM = "r14"
LIC_INE = "INE: reutilización libre citando la fuente (https://www.ine.es/aviso_legal)"
FICHEROS = [
    ("https://www.ine.es/ftp/microdatos/salud/datos_2023.zip", "esde_datos_2023.zip", "2023",
     "Encuesta de Salud de España 2023, microdatos (adulto, hogar y menor, con diseño de registro)", True),
    ("https://www.ine.es/ftp/microdatos/salud/datos_2025.zip", "esde_datos_2025.zip", "2025",
     "Encuesta de Salud de España 2025, microdatos (adulto, hogar y menor, con diseño de registro)", True),
    ("https://www.ine.es/jaxiT3/files/t/csv_bdsc/28190.csv", "eaes_t28190.csv", "2024",
     "EAES, ganancia media anual por trabajador por nacionalidad y sexo, 2008-2024", False),
    ("https://www.ine.es/jaxiT3/files/t/csv_bdsc/28202.csv", "eaes_t28202.csv", "2024",
     "EAES, ganancia media anual por trabajador por comunidad, nacionalidad y sexo, 2008-2024", False),
    ("https://www.ine.es/dyngs/Prensa/ECP3T26.htm", "ecp_nota_3t2026.htm", "1-10-2026 (provisional)",
     "Estadística Continua de Población, nota de prensa: población residente y nacida en el extranjero a 1 de octubre de 2026", False),
]


def main() -> int:
    for url, nombre, ed, desc, grande in FICHEROS:
        p = fuentes.ya_descargado(url) or fuentes.descargar(url, FAM, nombre, LIC_INE, ed, desc, no_versionar=grande)
        print("ok  ", p.relative_to(fuentes.RAIZ).as_posix(), p.stat().st_size, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
