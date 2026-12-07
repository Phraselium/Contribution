"""M1-A4 · Bloque 2 (a posteriori): mejora 6, tasas de salida por grupo de nacimiento y edad (docs/ampliacion_a4.md, 2).

Tasas anuales de emigración al extranjero por grupo (nacidos en otro país de la UE-27; nacidos fuera de la UE-27) y edad quinquenal:
emigraciones (Eurostat migr_emi4ctb, edad cumplida, que para España reproduce la Estadística de Migraciones del INE) sobre el stock
medio del año (ECP del INE, tabla 56937, 1 de enero de t y t+1), media de 2021-2024 (la serie del INE con la metodología actual).
El ciclo vital de F4 se recalcula con esas tasas en lugar de una tasa común: el riesgo de salir a la edad x tras y años de residencia es
tasa(grupo, x) × riesgo relativo por duración de F4 (1; 0,5; 0,25; 0,1) normalizado para que su media, ponderada por el stock según
años de residencia (EPA), sea 1. Las variantes de F4 se conservan: sin salidas, riesgo decreciente a la mitad, decreciente y constante
por duración (en «constante» solo varía con la edad). Mismas 24 combinaciones (salida × descuento × bienes públicos) y mismo comparador
nativo que F4. No sustituye ninguna cifra de F4: se publica junto a F4_VA_*.
NO ESTIMABLE: totalización de cotizaciones (Reglamento 883/2004, Convenio Iberoamericano) y coste sanitario S1 por origen.
Salidas: output/a4/tasas_salida_edad.csv, ciclo_vital_salidas_edad.csv y cifras A4_B2_*.
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a4_comun as C  # noqa: E402
import f4_ciclo_vital as CV  # noqa: E402
from comun import RAW, Cifras  # noqa: E402

GR = {"Resto UE": ("EU27_2020_FOR", "UE27_2020 sin España"), "Resto del mundo": ("NEU27_2020_FOR", None)}
ANIOS = [2021, 2022, 2023, 2024]
FUENTE = "Eurostat migr_emi4ctb (Estadística de Migraciones del INE) y ECP del INE (tabla 56937)"


def e5_eurostat(a: str) -> int | None:
    if a == "Y_LT5":
        return 0
    if a.startswith("Y") and "-" in a and a not in ("Y15-64",):
        lo = int(a[1:].split("-")[0])
        return lo if lo <= 85 else 85
    if a in ("Y_GE100",):
        return 85
    return None


def tasas() -> pd.DataFrame:
    e = pd.read_csv(RAW / "eurostat" / "migr_emi4ctb.csv.gz", low_memory=False)
    e = e[(e.geo == "ES") & (e.sex == "T") & (e.agedef == "COMPLET") & e.TIME_PERIOD.isin(ANIOS)]
    e["e5"] = e.age.map(e5_eurostat)
    e = e.dropna(subset=["e5"])
    t = pd.read_csv(RAW / "ine_tablas" / "t56937.csv", sep=";", dtype=str)
    t = t[(t.Sexo == "Total") & t.Periodo.str.startswith("1 de enero de")]
    t["anio"] = t.Periodo.str[-4:].astype(int)
    t["v"] = pd.to_numeric(t.Total.str.replace(".", "", regex=False), errors="coerce")
    ed = t["Grupo quinquenal de edad"]
    t = t[ed != "Todas las edades"].copy()
    t["e5"] = t["Grupo quinquenal de edad"].str.extract(r"(\d+)").astype(int).clip(upper=85)
    col = t.columns[0]
    pv = t.pivot_table(index=["anio", "e5"], columns=col, values="v", aggfunc="sum")
    stock = {"Resto UE": pv["UE27_2020 sin España"], "Resto del mundo": pv["Extranjero"] - pv["UE27_2020 sin España"]}
    filas = []
    for g, (cb, _) in GR.items():
        em = e[e.c_birth == cb].groupby(["TIME_PERIOD", "e5"]).OBS_VALUE.sum()
        for a in ANIOS:
            for x in sorted(em.loc[a].index):
                s = (stock[g].loc[(a, x)] + stock[g].loc[(a + 1, x)]) / 2
                filas.append({"grupo": g, "anio": a, "e5": int(x), "emigraciones": em.loc[(a, x)], "stock_medio": s})
    f = pd.DataFrame(filas)
    r = f.groupby(["grupo", "e5"])[["emigraciones", "stock_medio"]].sum().reset_index()
    r["tasa"] = r.emigraciones / r.stock_medio
    return r


def main() -> int:
    C.O.mkdir(parents=True, exist_ok=True)
    r = tasas()
    r.to_csv(C.O / "tasas_salida_edad.csv", index=False, float_format="%.6f")
    tasa = {(g, int(x)): v for g, x, v in r[["grupo", "e5", "tasa"]].itertuples(index=False)}
    P, q = CV.perfiles(), CV.supervivencia()
    r_obs = CV.tasa_retorno()
    k = CV.riesgo_inicial(1.0)       # normalización de los riesgos relativos por duración (media ponderada por el stock = 1)
    CV.TRASLADO_BP["valor"] = CV.traslado_bienes()
    estado = {}
    original = CV.riesgo

    def riesgo_edad(y, modo, r_obs_, h0):
        if modo == "ninguno":
            return 0.0
        x = estado["a0"] + y
        base = tasa[(estado["g"], min(x // 5 * 5, 85))]
        if modo == "constante":
            return base
        h = base * k * next(v for a, b, v in CV.DUR if a <= y < b)
        return h / 2 if modo == "decreciente_mitad" else h
    filas = []
    CV.riesgo = riesgo_edad
    try:
        for g, a0, modo, dto, bienes in itertools.product(["Resto UE", "Resto del mundo"], [0, 20, 30, 40, 50], CV.MODOS, [0.02, 0.03, 0.04],
                                                         ["medio", "marginal"]):
            estado.update(g=g, a0=a0)
            filas.append({"grupo": g, "edad_llegada": a0, "retorno": modo, "descuento": dto, "bienes": bienes,
                          **CV.vida(a0, g, P, q, modo, 0.0, dto, bienes, r_obs, CV.riesgo_inicial(r_obs))})
    finally:
        CV.riesgo = original
    for a0, dto, bienes in itertools.product([0, 20, 30, 40, 50], [0.02, 0.03, 0.04], ["medio", "marginal"]):
        filas.append({"grupo": "España", "edad_llegada": a0, "retorno": "ninguno", "descuento": dto, "bienes": bienes,
                      **CV.vida(a0, "España", P, q, "ninguno", 0.0, dto, bienes, r_obs, 0.0)})
    v = pd.DataFrame(filas)
    v.to_csv(C.O / "ciclo_vital_salidas_edad.csv", index=False, float_format="%.2f")
    cf = Cifras("a4_2_tasas_salida", "src/m1/a4_2_tasas_salida.py")
    total = r.groupby("grupo")[["emigraciones", "stock_medio"]].sum()
    for g in GR:
        gid = g.replace(" ", "_")
        cf.add(f"A4_B2_TASA_SALIDA_{gid}", round(100 * total.loc[g].emigraciones / total.loc[g].stock_medio, 1), "% anual",
               f"Tasa anual de emigración al extranjero de los nacidos en {g}, todas las edades (media 2021-2024; F4 usa una tasa común de "
               f"{100 * r_obs:.1f} %) ({C.A4})", "C1", FUENTE, "2021-2024", "España", g)
        for lo, hi, nombre in ((20, 34, "20_34"), (35, 64, "35_64"), (65, 85, "65MAS")):
            x = r[(r.grupo == g) & r.e5.between(lo, hi)]
            cf.add(f"A4_B2_TASA_SALIDA_{gid}_{nombre}", round(100 * x.emigraciones.sum() / x.stock_medio.sum(), 1), "% anual",
                   f"Tasa anual de emigración al extranjero de los nacidos en {g}, {nombre.replace('_', '-').replace('MAS', ' y más')} años "
                   f"(media 2021-2024) ({C.A4})", "C1", FUENTE, "2021-2024", "España", g)
    nat = v[v.grupo == "España"]
    for g in GR:
        gid = g.replace(" ", "_")
        for a0 in (0, 20, 30, 40, 50):
            x = v[(v.grupo == g) & (v.edad_llegada == a0)]
            p = x[(x.retorno == "decreciente") & (x.descuento == 0.03) & (x.bienes == "medio")].iloc[0]
            cf.add(f"A4_B2_VA_{gid}_LLEGADA_{a0}", round(p.va_total / 1e3, 0), "miles de € (VA en 2024)",
                   f"Valor actual de por vida de quien llega a los {a0} años, nacidos en {g}, con tasas de salida por grupo y edad (principal "
                   f"de F4 en lo demás; intervalo: 24 combinaciones) ({C.A4})", "C2", "Perfiles M1 y " + FUENTE, "2024", "España", g,
                   ic_inf=round(x.va_total.min() / 1e3, 0), ic_sup=round(x.va_total.max() / 1e3, 0))
            if a0 == 0:
                continue
            dif = x.merge(nat[nat.edad_llegada == a0][["descuento", "bienes", "va_total"]], on=["descuento", "bienes"], suffixes=("", "_nat"))
            dif = dif.assign(d=dif.va_total - dif.va_total_nat)
            pd_ = dif[(dif.retorno == "decreciente") & (dif.descuento == 0.03) & (dif.bienes == "medio")].d.iloc[0]
            cf.add(f"A4_B2_VA_DIF_NAT_{gid}_LLEGADA_{a0}", round(pd_ / 1e3, 0), "miles de € (VA)",
                   f"Diferencia con un nacido en España de la misma edad, llegada a los {a0}, nacidos en {g}, con tasas de salida por grupo y "
                   f"edad (intervalo: 24 combinaciones) ({C.A4})", "C2", "Perfiles M1 y " + FUENTE, "2024", "España", g,
                   ic_inf=round(dif.d.min() / 1e3, 0), ic_sup=round(dif.d.max() / 1e3, 0))
    cf.escribir()
    print(f"a4_2_tasas_salida: {len(cf.filas)} cifras")
    print(r.pivot_table(index="e5", columns="grupo", values="tasa").round(4).to_string())
    for f in cf.filas:
        if "_VA_" in f["id"]:
            print(f["id"], f["valor"], f["ic_inf"], f["ic_sup"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
