"""M1 · Ronda 6, R6-M5 (a posteriori, D23): delincuencia registrada con el mismo estándar en las dos direcciones. Sin red; solo lee las
salidas del bloque 11 de A4 (output/a4/delincuencia_*.csv).

1. Serie del nivel y del cociente: tasa total de condenados por 1.000 residentes de 18 y más (españoles y extranjeros juntos) y cociente
   extranjeros/españoles a igual edad y sexo, con sus tramos (2013-2019, 2020-2022, 2023-último año): una afirmación sobre el nivel
   («ha disparado la delincuencia») no se evalúa con el cociente.
2. Cotas de medida en las dos direcciones: hacia abajo, como en A4 (0-20 % de condenados extranjeros no residentes y 0-20 % de residentes
   extranjeros no empadronados); hacia arriba, 0-20 % de extranjeros contados en la ECP que ya no residen (bajas por caducidad que se
   fechan tarde, A4.9), que reduce el denominador. Supuestos, no estimaciones.
3. Prisión en Europa (Eurostat): proporción de extranjeros entre los reclusos (la cantidad literal de la afirmación) con su posición y la
   mediana de los países con dato desde 2022, además del cociente de tasas de reclusión.
Salidas: output/r6/delincuencia_serie.csv y cifras R6_M5_*.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import OUT, Cifras  # noqa: E402

O = OUT / "r6"
A4 = OUT / "a4"
R6 = "a posteriori (ronda 6)"
F_INE = "INE, Estadística de la Población Condenada (tabla 25645) y ECP (tabla 56947)"


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("r6_5_delincuencia", "src/m1/r6_5_delincuencia.py")
    t = pd.read_csv(A4 / "delincuencia_tasas_adultos.csv")
    t = t[t.nac.isin(["española", "extranjera"])]
    tot = t.groupby("anio")[["condenados", "poblacion_18"]].sum()
    s = pd.DataFrame({"tasa_total": 1000 * tot.condenados / tot.poblacion_18})
    p = t.pivot_table(index="anio", columns="nac", values="tasa_edad_sexo")
    s["cociente_est"] = p["extranjera"] / p["española"]
    s.to_csv(O / "delincuencia_serie.csv", float_format="%.4f")
    a0, a1 = int(s.index.min()), int(s.index.max())
    for a in (a0, 2019, a1):
        cf.add(f"R6_M5_TASA_TOTAL_{a}", round(float(s.loc[a, "tasa_total"]), 2), "por 1.000 residentes de 18 y más",
               f"Condenados (españoles y extranjeros) por 1.000 residentes de 18 y más, {a} ({R6})", "C1", F_INE, str(a), "España", "todos")
    for nom, (i, j) in {"2013_2019": (a0, 2019), "2020_2022": (2020, 2022), f"2023_{a1}": (2023, a1)}.items():
        x = s.loc[i:j, "cociente_est"]
        cf.add(f"R6_M5_COCIENTE_EST_{nom}", round(float(x.mean()), 2), "razón",
               f"Cociente extranjeros/españoles de condenados por 1.000 residentes de 18 y más a igual edad y sexo, {i}-{j}: media e intervalo "
               f"mínimo-máximo del tramo ({R6})", "C4", F_INE, f"{i}-{j}", "España", "extranjeros (nacionalidad)", nivel_ajuste="edad y sexo",
               ic_inf=round(float(x.min()), 2), ic_sup=round(float(x.max()), 2))
    c = pd.read_csv(A4 / "delincuencia_cotas.csv")
    base = float(c[(c.no_residentes == 0) & (c.no_empadronados == 0)].cociente.iloc[0])
    arriba = base / 0.8
    cf.add("R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES", round(base, 2), "razón",
           "Cociente extranjeros/españoles a igual edad y sexo, 2025, e intervalo de medida en las dos direcciones: hacia abajo 0-20 % de "
           "condenados no residentes y 0-20 % de residentes no empadronados (A4); hacia arriba 0-20 % de extranjeros de la ECP que ya no "
           f"residen ({R6})", "C2", F_INE, "2025", "España", "extranjeros (nacionalidad)", nivel_ajuste="edad y sexo",
           ic_inf=round(float(c.cociente.min()), 2), ic_sup=round(arriba, 2))
    e = pd.read_csv(A4 / "delincuencia_prisiones_europa.csv")
    u = e.sort_values("TIME_PERIOD").groupby("geo").tail(1)
    u = u[u.TIME_PERIOD >= 2022].sort_values("peso_ext_reclusos", ascending=False).reset_index(drop=True)
    es = u[u.geo == "ES"].iloc[0]
    fe = "Eurostat (crim_pris_ctz y migr_pop1ctz)"
    cf.add("R6_M5_PRISION_PESO_EXT_MEDIANA", round(float(u.peso_ext_reclusos.median()), 1), "% de los reclusos",
           f"Mediana de la proporción de extranjeros entre los reclusos en los {len(u)} países europeos con dato desde 2022 ({R6})", "C1", fe,
           "2022-2024", "Europa", "extranjeros (nacionalidad)")
    cf.add("R6_M5_PRISION_PESO_EXT_ES_PUESTO", int(u.index[u.geo == "ES"][0]) + 1, "posición",
           f"Posición de España por proporción de extranjeros entre los reclusos (1 = mayor), de {len(u)} países europeos ({R6})", "C1", fe,
           str(int(es.TIME_PERIOD)), "Europa", "extranjeros (nacionalidad)")
    cf.add("R6_M5_PRISION_N_PAISES", len(u), "países", f"Países europeos con dato de reclusos por nacionalidad desde 2022 ({R6})", "C1", fe,
           "2022-2024", "Europa", "extranjeros (nacionalidad)")
    cf.add("R6_M5_PRISION_COCIENTE_MEDIANA", round(float(u.cociente.median()), 2), "razón",
           f"Mediana del cociente de tasas de reclusión extranjeros/nacionales en esos países ({R6})", "C1", fe, "2022-2024", "Europa",
           "extranjeros (nacionalidad)")
    cf.escribir()
    print(s.round(3).to_string())
    print(base, arriba, u[["geo", "peso_ext_reclusos", "cociente"]].head(14).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
