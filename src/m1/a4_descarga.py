"""M1-A4 · Descarga y registro de las fuentes nuevas de la ampliación A4 (a posteriori), CON red.

Todo va a la familia «a4» (data/raw/a4/), separada de los crudos de las fases 2-7 y de A2 y A3, que no se tocan. Cada fichero queda
registrado con URL, licencia, edición, fecha de descarga y sha256 (src/m1/fuentes.py). Los bloques 1-8 usan crudos ya registrados
(ECV, EPA, EES, Eurostat, ECP, EDUCAbase); los intentos fallidos (Ministerio de Transportes, Seguridad Social) se documentan en los
scripts de cada bloque y en docs/ampliacion_a4.md.
Bloques:
- familias   INE, Movimiento Natural de la Población e Indicadores Demográficos Básicos: nacimientos por país de nacimiento de la madre
             (España/extranjero) y su edad; nacimientos por país de nacimiento de la madre; tasa global e indicador coyuntural de
             fecundidad y tasas por edad según nacionalidad de la madre (bloque 9).
- delincuencia  ver la lista DELITO (bloque 11).
Uso: python3 src/m1/a4_descarga.py [familias|delincuencia|todo]
"""
from __future__ import annotations

import sys
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fuentes  # noqa: E402

FAM = "a4"
LIC_INE = "INE: reutilización libre citando la fuente (https://www.ine.es/aviso_legal)"
T = "https://www.ine.es/jaxiT3/files/t/es/csv_bdsc/{}.csv"
FAMILIAS = {"77169": "MNP: nacimientos por país de nacimiento (España/Extranjero), edad de la madre y grupo de edad del otro progenitor",
            "58930": "MNP: nacimientos por país de nacimiento de la madre",
            "1407": "IDB: indicador coyuntural de fecundidad según orden del nacimiento y nacionalidad (española/extranjera) de la madre",
            "29293": "IDB: tasas de fecundidad según nacionalidad (española/extranjera) y grupo de edad de la madre"}
LIC_EST = "Eurostat: reutilización libre citando la fuente (Decisión 2011/833/UE; https://ec.europa.eu/eurostat/about-us/policies/copyright)"
DELITO: dict[str, tuple[str, str, str]] = {
    "ine_t25645.csv": (T.format("25645"), LIC_INE, "INE, Estadística de la Población Condenada Adulta, tabla 25645: personas condenadas según "
                                                    "sexo, edad y nacionalidad"),
    "ine_t49050.csv": (T.format("49050"), LIC_INE, "INE, Población Condenada Adulta, tabla 49050: delitos según tipo y nacionalidad"),
    "ine_t26024.csv": (T.format("26024"), LIC_INE, "INE, Población Condenada Adulta, tabla 26024: delitos según lugar de condena y nacionalidad"),
    "ine_t25721.csv": (T.format("25721"), LIC_INE, "INE, Población Condenada Menor de Edad, tabla 25721: menores condenados según sexo, edad "
                                                    "y nacionalidad"),
    "crim_pris_ctz.csv.gz": ("https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/crim_pris_ctz?format=SDMX-CSV&compressed=true",
                             LIC_EST, "Eurostat crim_pris_ctz: población reclusa por nacionalidad (nacionales y extranjeros)"),
}


def _bajar(url, nombre, lic, ed, desc) -> int:
    try:
        p = fuentes.ya_descargado(url) or fuentes.descargar(url, FAM, nombre, lic, ed, desc)
        print("ok  ", p.relative_to(fuentes.RAIZ).as_posix(), p.stat().st_size, flush=True)
        return 0
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
        print("FALLA", nombre, e, flush=True)
        return 1


def main() -> int:
    b = sys.argv[1] if len(sys.argv) > 1 else "todo"
    err = 0
    if b in ("familias", "todo"):
        for t, desc in FAMILIAS.items():
            err += _bajar(T.format(t), f"ine_t{t}.csv", LIC_INE, "consulta 2026-12", f"INE, tabla {t}. {desc}")
    if b in ("delincuencia", "todo"):
        for nombre, (url, lic, desc) in DELITO.items():
            err += _bajar(url, nombre, lic, "consulta 2026-12", desc)
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
