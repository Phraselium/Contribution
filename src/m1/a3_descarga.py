"""M1-A3 · Descarga y registro de las fuentes nuevas de la ampliación A3 (a posteriori), CON red.

Todo va a la familia «a3» (data/raw/a3/ o grandes/a3/), separada de los crudos de las fases 2-7 y de A2, que no se tocan. Cada
fichero queda registrado con URL, licencia, edición, fecha de descarga y sha256 (src/m1/fuentes.py).

Bloques:
- sepe     avances mensuales del SEPE de julio y noviembre de 2025 y de junio y julio de 2026 (el de noviembre de 2026 ya está
           registrado en A2): variación interanual por provincia y meses alrededor del cambio de tendencia (bloque 1).
- epa9904  microdatos trimestrales de la EPA de 1T 1999 a 4T 2004 y su diseño de registro (bloque 7). 1996-1998 no están en el
           servidor del INE (404): NO ESTIMABLE con ellos.
- eese     Encuesta Europea de Salud en España 2020, fichero de adultos (bloque 6).
Uso: python3 src/m1/a3_descarga.py [sepe|epa9904|eese|todo]
"""
from __future__ import annotations

import sys
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fuentes  # noqa: E402

FAM = "a3"
LIC_INE = "INE: reutilización libre citando la fuente (https://www.ine.es/aviso_legal)"
LIC_SEPE = ("SEPE: reutilización según Ley 37/2007 y RD 1495/2011, condiciones generales de datos.gob.es, citando la fuente "
            "(https://www.sepe.es/HomeSepe/mas-informacion-contacto/aviso-legal.html; https://datos.gob.es/es/aviso-legal)")
AV = "https://www.sepe.es/SiteSepe/contenidos/que_es_el_sepe/estadisticas/datos_avance/datos/datos_20{a}/Av_sispe_{a}{m}.xls"
SEPE = [("25", "07"), ("25", "11"), ("26", "06"), ("26", "07")]
MES = {"06": "junio", "07": "julio", "11": "noviembre"}
EPA = "https://www.ine.es/ftp/microdatos/epa/"


def _bajar(url, nombre, lic, ed, desc, no_versionar=False) -> int:
    try:
        p = fuentes.ya_descargado(url) or fuentes.descargar(url, FAM, nombre, lic, ed, desc, no_versionar=no_versionar)
        print("ok  ", p.relative_to(fuentes.RAIZ).as_posix(), p.stat().st_size, flush=True)
        return 0
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
        print("FALLA", nombre, e, flush=True)
        return 1


def main() -> int:
    b = sys.argv[1] if len(sys.argv) > 1 else "todo"
    err = 0
    if b in ("sepe", "todo"):
        for a, m in SEPE:
            err += _bajar(AV.format(a=a, m=m), f"sepe_avance_20{a}{m}.xls", LIC_SEPE, f"20{a}-{m}",
                          f"SEPE, datos avance de {MES[m]} de 20{a} (paro, contratos, prestaciones)")
    if b in ("epa9904", "todo"):
        err += _bajar(EPA + "disereg_epa9904.zip", "epa_disereg_epa9904.zip", LIC_INE, "1999-2004",
                      "EPA, diseño de registro de los microdatos de 1999-2004")
        for yy in ("99", "00", "01", "02", "03", "04"):
            for t in "1234":
                err += _bajar(EPA + f"datos_{t}t{yy}.zip", f"epa_datos_{t}t{yy}.zip", LIC_INE, f"{t}T {yy}",
                              f"EPA, microdatos trimestrales {t}T de 19{yy}" if yy == "99" else
                              f"EPA, microdatos trimestrales {t}T de 20{yy}", no_versionar=True)
    if b in ("eese", "todo"):
        err += _bajar("https://www.ine.es/ftp/microdatos/enceursalud/datos_2020_individual.zip", "eese_datos_2020_individual.zip",
                      LIC_INE, "2020", "Encuesta Europea de Salud en España 2020, microdatos de adultos (con diseño de registro)",
                      no_versionar=True)
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
