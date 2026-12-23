"""M1 · Ronda 17 (D38): cifras de estudios de otros autores que la web cita, y una cifra propia que matiza un titular.

Las de otros autores se copian del resumen o del texto del estudio (fichas en docs/literatura/), se rotulan con su autor y NO son estimaciones de M1:
capa C4, clasificación ASOCIACIÓN, con independencia del diseño que declare cada autor. La propia sale de output/r16/explorador.csv.
Salida: output/cifras/r17_1_revision.csv.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import OUT, Cifras  # noqa: E402

FC = "Fernández y Calvo (2026), SSRN 10.2139/ssrn.6932623, sin revisión por pares"
OCDE = "OCDE (2021), International Migration Outlook, cap. 4, 10.1787/29f23e9d-en"
VIV = "Romero (2026), estudio de vivienda, phraselium.github.io/vivienda-espana-evidencia/inmigracion.html, consultado el 23-12-2026"
IRI = "Iribas de la Puerta (2026), 10.1108/S0147-91212026000053B004"
NO = np.nan
# id, valor, inferior, superior, unidad, descripción, fuente, periodo, ámbito, grupo
AJENAS = [
    ("R17_VIV_FC_COMPRA", 60, 50, 87, "% de la subida real",
     "Parte de la subida real acumulada del precio de compra que el estudio atribuye a la inmigración; intervalo: rango de robustez de los autores",
     FC, "2018-2025", "España, provincias", "nacidos fuera"),
    ("R17_VIV_FC_ALQUILER", 41, 33, 60, "% de la subida real",
     "Parte de la subida real acumulada del alquiler que el estudio atribuye a la inmigración; intervalo: rango de robustez de los autores",
     FC, "2018-2025", "España, provincias", "nacidos fuera"),
    ("R17_VIV_HERMANO", 12, -20, 42, "% de la subida real",
     "Parte de la subida real del precio desde 2022 asociada a la inmigración al aplicar efectos de estudios publicados; intervalo: según el estudio",
     VIV, "2022-2026", "España", "nacidos fuera"),
    ("R17_FIS_OCDE_INDIVIDUAL", 1.70, NO, NO, "% del PIB",
     "Saldo fiscal de los nacidos en el extranjero, solo partidas individualizables, media anual",
     OCDE, "2006-2018", "España", "nacidos fuera"),
    ("R17_FIS_OCDE_TODO", -0.15, NO, NO, "% del PIB",
     "Saldo fiscal de los nacidos en el extranjero, con todo el gasto público, media anual",
     OCDE, "2006-2018", "España", "nacidos fuera"),
    ("R17_SEG_IRIBAS_HURTOS", 8, 6, 10, "%",
     "Aumento de la tasa de hurtos por cada punto más de inmigrantes irregulares en la población; el autor da un intervalo de 6 a 10 y el valor es su centro",
     IRI, "2010-2019", "España, provincias", "extranjeros en situación irregular"),
]


def main() -> int:
    cf = Cifras("r17_1_revision", "src/m1/r17_1_revision.py")
    for i, v, a, b, u, d, f, p, am, g in AJENAS:
        cf.add(i, v, u, d + " (cifra de otro estudio)", "C4", f, p, am, g, nivel_ajuste="el del estudio citado", clasificacion="ASOCIACIÓN", ic_inf=a, ic_sup=b)
    t = pd.read_csv(OUT / "r16" / "explorador.csv", dtype={"ccaa": str})
    x = t[(t.tema == "empleo") & (t.origen == "África") & (t.sexo == "hombre") & (t.ccaa == "00")].iloc[0]
    dif = x.valor - x.ref
    assert bool(x.clara) and dif < 0   # solo se afirma la diferencia si el intervalo excluye el cero
    cf.add("R17_EMP_H_AFRICA", round(dif, 1), "pp",
           "Tasa de empleo de los hombres nacidos en África menos la de los nacidos en España de la misma edad", "C1", "EPA (INE, microdatos trimestrales)",
           "4T2025-3T2026", "España", "nacidos en África", nivel_ajuste="edad y sexo")
    cf.escribir()
    print(f"r17_1_revision: {len(cf.filas)} cifras")
    return 0


if __name__ == "__main__":
    sys.exit(main())
