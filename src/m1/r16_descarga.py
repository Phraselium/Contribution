"""M1 · Ronda 16 (a posteriori, D37): descarga y registro de las tablas del explorador, CON red.

Familia «r16» (data/raw/r16/): censo anual por país de nacimiento, sexo y provincia (API del INE, una consulta por provincia de la tabla 65035);
población residente por comunidad, edad, sexo y zona de nacimiento (56943) o nacionalidad (56942); condenados por comunidad (25704).
Uso: python3 src/m1/r16_descarga.py
"""
from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fuentes  # noqa: E402

FAM = "r16"
LIC_INE = "INE: reutilización libre citando la fuente (https://www.ine.es/aviso_legal)"
CSV = "https://www.ine.es/jaxiT3/files/t/es/csv_bdsc/{}.csv"
API = "https://servicios.ine.es/wstempus/js/ES"
FICHEROS = [("25704", "2025", "Condenados adultos por comunidad autónoma, sexo y nacionalidad, 2013-2025", False),
            ("56942", "1-1-2026", "ECP: población por comunidad autónoma, edad quinquenal, sexo y nacionalidad", True),
            ("56943", "1-1-2026", "ECP: población por comunidad autónoma, edad quinquenal, sexo y zona de nacimiento", True)]


def baja(url: str, nombre: str, ed: str, desc: str, grande: bool = False) -> None:
    q = fuentes.RAW / FAM / ("grandes" if grande else "") / nombre
    p = q if q.exists() else fuentes.descargar(url, FAM, nombre, LIC_INE, ed, desc, no_versionar=grande)
    print("ok  ", p.relative_to(fuentes.RAIZ).as_posix(), p.stat().st_size, flush=True)


def main() -> int:
    for t, ed, desc, grande in FICHEROS:
        baja(CSV.format(t), f"ine_t{t}.csv", ed, desc, grande)
    with urllib.request.urlopen(f"{API}/VALORES_GRUPOSTABLA/65035/131614", timeout=180) as r:
        prov = {v["Codigo"]: v["Id"] for v in json.load(r) if v["FK_Variable"] == 115}
    assert len(prov) == 52
    for cod, i in [("00", None), *sorted(prov.items())]:
        tv = f"115:{i}" if i else "349:16473"
        baja(f"{API}/DATOS_TABLA/65035?nult=6&tip=AM&tv={tv}", f"censo_t65035_{cod}.json", "1-1-2026",
             f"Censo anual: población por sexo y país de nacimiento (principales), {'total nacional' if cod == '00' else 'provincia ' + cod}, 2021-2026")
    return 0


if __name__ == "__main__":
    sys.exit(main())
