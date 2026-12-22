"""M1 · Ronda 11 (a posteriori, exploratorio, C2): hogares implicados por la variación de población 2015-2022 con tasa de jefatura por edad.

F3_VIV_DEMANDA_* aplica una sola tasa de jefatura por grupo y región a la variación total de población, así que un niño menos resta tantos
hogares como un adulto menos y el envejecimiento no cuenta. Aquí la tasa varía con la edad: cada hogar de la ECV se reparte por igual entre sus
miembros adultos y la tasa de un tramo es la media ponderada de esas partes. La variación de población por tramo de 5 años (85 y más agrupado)
sale de la ECP (t56948, 1 de enero de 2015 y de 2022, total nacional).
Conciliación con lo publicado en dos pasos: (1) cambio de fuente (padrón → ECP) y de jefatura regional a nacional, con tasa única; (2) edad.
Sensibilidad: adultos desde 16, 18 o 25 años; cada edición de la ECV por separado; muestreo por hogares (200 réplicas, SEED=20261019, sin
estratos: la ECV pública no los trae). La tasa es la de 2021-2025 en los dos años: no mide cambios de la propensión a formar hogar.
Salidas: output/r11/hogares_*.csv y output/cifras/r11_1_hogares_edad.csv.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import OUT, PROC, RAW, SEED, Cifras  # noqa: E402

O = OUT / "r11"
R11 = "a posteriori (ronda 11)"
FUENTE = "ECP (INE, tabla 56948) y ECV (INE)"
GRUPOS = {"España": "España", "Extranjero": "nacidos fuera"}
REPLICAS = 200


def poblacion(anios: tuple[int, ...] = (2015, 2022)) -> pd.DataFrame:
    """Población a 1 de enero de cada año por grupo y tramo de edad (índice: grupo, e5; columnas: años)."""
    per = {f"1 de enero de {a}": a for a in anios}
    trozos = []
    for ch in pd.read_csv(RAW / "ine_tablas" / "grandes" / "t56948.csv", sep=";", dtype=str, chunksize=1_000_000, encoding="utf-8-sig"):
        ch.columns = ["prov", "edad", "nac", "sexo", "per", "v"]
        trozos.append(ch[(ch.prov == "Total Nacional") & (ch.sexo == "Total") & ch.per.isin(per) & ch.nac.isin(GRUPOS)])
    p = pd.concat(trozos)
    p["v"] = pd.to_numeric(p.v.str.replace(".", "", regex=False), errors="raise")
    p["anio"], p["grupo"] = p.per.map(per), p.nac.map(GRUPOS)
    total = p[p.edad.isin(["Total", "Todas las edades"])].groupby(["grupo", "anio"]).v.sum().unstack("anio")
    x = p[p.edad.str.contains(r"\d")].copy()
    x["e5"] = x.edad.str.extract(r"(\d+)", expand=False).astype(int).clip(upper=85) // 5 * 5
    t = x.groupby(["grupo", "e5", "anio"]).v.sum().unstack("anio")
    assert len(total) == 2 and (t.groupby("grupo").sum() - total).abs().to_numpy().max() < 1, "los tramos de edad no suman el total"
    return t


def ecv() -> pd.DataFrame:
    d = pd.read_csv(PROC / "ecv_personas.csv.gz", usecols=["anio", "hid", "RB050", "edad", "nacimiento3"], low_memory=False)
    d = d[d.anio.between(2021, 2025) & d.nacimiento3.notna() & d.edad.notna()].copy()
    d["hogar"] = d.groupby(["anio", "hid"]).ngroup()
    d["n_hogar"] = d.groupby("hogar").hogar.transform("size")
    d["grupo"] = np.where(d.nacimiento3 == "España", "España", "nacidos fuera")
    d["e5"] = d.edad.clip(upper=85).astype(int) // 5 * 5
    return d


def parte(d: pd.DataFrame, desde: int) -> pd.Series:
    """Parte de hogar de cada persona: 1/adultos si es adulta (si en el hogar no hay ninguno, 1/miembros)."""
    ad = d.edad >= desde
    na = ad.groupby(d.hogar).transform("sum")
    return pd.Series(np.where(na == 0, 1 / d.n_hogar, np.where(ad, 1 / na.clip(lower=1), 0.0)), index=d.index)


def tasa(d: pd.DataFrame, j: pd.Series, w: pd.Series, claves: list[str]) -> pd.Series:
    k = [d[c] for c in claves]
    return (j * w).groupby(k).sum() / w.groupby(k).sum()


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("r11_1_hogares_edad", "src/m1/r11_1_hogares_edad.py")
    pob, d = poblacion(), ecv()
    dif = pob[2022] - pob[2015]
    j18 = parte(d, 18)
    th = lambda x, j, w: (dif * tasa(x, j, w, ["grupo", "e5"]).reindex(dif.index)).groupby("grupo").sum()  # noqa: E731
    det = pob.assign(variacion=dif, tasa_jefatura=tasa(d, j18, d.RB050, ["grupo", "e5"]), n_muestral=d.groupby(["grupo", "e5"]).size())
    assert det.n_muestral.min() >= 50 and det.notna().all().all()
    det["hogares"] = det.variacion * det.tasa_jefatura
    det.reset_index().to_csv(O / "hogares_por_edad.csv", index=False, float_format="%.4f")
    central = det.hogares.groupby("grupo").sum()
    constante = dif.groupby("grupo").sum() * tasa(d, 1 / d.n_hogar, d.RB050, ["grupo"])
    sens = [{"variante": "principal (adultos desde 18 años)", **central}]
    sens += [{"variante": f"adultos desde {e} años", **th(d, parte(d, e), d.RB050)} for e in (16, 25)]
    sens += [{"variante": f"solo ECV {a}", **th(d[d.anio == a], j18[d.anio == a], d.RB050[d.anio == a])} for a in sorted(d.anio.unique())]
    # muestreo: hogares con reposición dentro de cada edición
    rng = np.random.default_rng(SEED)
    hog = d.groupby("hogar").anio.first()
    ids = [hog.index[hog == a].to_numpy() for a in sorted(hog.unique())]
    bs = []
    for _ in range(REPLICAS):
        m = np.bincount(np.concatenate([rng.choice(i, len(i)) for i in ids]), minlength=len(hog))
        bs.append(th(d, j18, d.RB050 * m[d.hogar.to_numpy()]))
    ic = pd.DataFrame(bs).quantile([0.025, 0.975])
    s = pd.DataFrame(sens)
    s.to_csv(O / "hogares_sensibilidad.csv", index=False, float_format="%.0f")
    pub = pd.read_csv(OUT / "f3" / "vivienda_demanda_provincias.csv").assign(g=lambda x: np.where(x.grupo == "España", "España", "nacidos fuera"))
    pub = pub.groupby("g").hogares_implicados.sum()
    pd.DataFrame({"publicado_tasa_unica_padron": pub, "tasa_unica_ecp": constante, "tasa_por_edad_ecp": central, "ic_inf": ic.loc[0.025],
                  "ic_sup": ic.loc[0.975]}).rename_axis("grupo").reset_index().to_csv(O / "hogares_conciliacion.csv", index=False, float_format="%.0f")
    com = (FUENTE, "2015-2022", "España")
    for g, i in (("España", "ESPANA"), ("nacidos fuera", "FUERA")):
        cf.add(f"R11_HOG_EDAD_{i}", round(central[g] / 1e3, 0), "miles de hogares", "Hogares implicados por la variación de población 2015-2022 con tasa "
               f"de jefatura por tramo de edad (ECV 2021-2025), {g}; IC 95 % por muestreo de hogares, sin diseño ({R11})", "C2", *com, g,
               ic_inf=round(ic.loc[0.025, g] / 1e3, 0), ic_sup=round(ic.loc[0.975, g] / 1e3, 0))
        cf.add(f"R11_HOG_EDAD_{i}_RANGO", round(central[g] / 1e3, 0), "miles de hogares", "Hogares implicados con tasa de jefatura por edad: principal y, "
               f"como intervalo, el mínimo y el máximo de {len(s)} variantes (edad adulta desde 16, 18 o 25 años; cada edición de la ECV), {g} ({R11})", "C2",
               *com, g, ic_inf=round(s[g].min() / 1e3, 0), ic_sup=round(s[g].max() / 1e3, 0))
        cf.add(f"R11_HOG_UNICA_{i}", round(constante[g] / 1e3, 0), "miles de hogares", "Hogares implicados con una sola tasa de jefatura nacional por grupo y "
               f"población de la ECP: paso intermedio entre F3_VIV_DEMANDA_* y la tasa por edad, {g} ({R11})", "C2", *com, g)
    jov, may = det.loc["España"].loc[25:44, "hogares"].sum(), det.loc["España"].loc[45:, "hogares"].sum()
    for i, v, t in (("25_44", jov, "de 25 a 44 años"), ("45MAS", may, "de 45 y más años")):
        cf.add(f"R11_HOG_EDAD_ESPANA_{i}", round(v / 1e3, 0), "miles de hogares", f"Hogares implicados por la variación de la población nacida en España {t}, "
               f"con tasa de jefatura por edad ({R11})", "C2", *com, "España")
    cf.escribir()
    print(pd.read_csv(O / "hogares_conciliacion.csv").to_string(), "\n", s.round(0).to_string(), "\n", jov, may)
    return 0


if __name__ == "__main__":
    sys.exit(main())
