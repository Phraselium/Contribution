"""M1 · Ronda 14 (a posteriori, D33): hogares que implica la población hasta 2026 y población nacida fuera por provincia a 1-1-2026.

Hogares (C2, contabilidad con supuestos): mismo método que la ronda 11 (r11_1_hogares_edad.py), con la misma tasa de jefatura por edad
(ECV 2021-2025), llevado de 2015-2022 a 2015-2026 con la misma tabla de la ECP (t56948). Se publican también 2022-2026 y sus extremos.
Provincias (C1): la ECP a 1-1-2026 sustituye en el mapa al padrón de 2022; el empalme se comprueba comparando las dos fuentes en 2022.
Total nacional (C1, provisional): población nacida fuera a 1-10-2026, leída de la nota de prensa de la ECP registrada en data/raw/r14.
Salidas: output/r14/hogares_*.csv, output/r14/provincias_2026.csv y output/cifras/r14_1_poblacion.csv.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r11_1_hogares_edad as R11  # noqa: E402
from comun import OUT, RAW, SEED, Cifras  # noqa: E402

O = OUT / "r14"
R14 = "a posteriori (ronda 14)"
PERIODOS = [(2015, 2022), (2022, 2026), (2015, 2026)]
ECP = "ECP (INE, tabla 56948)"


def ecp_provincias(anio: int) -> pd.Series:
    """Cuota de nacidos fuera por provincia a 1 de enero, en % (índice: código de provincia)."""
    trozos = []
    for ch in pd.read_csv(RAW / "ine_tablas" / "grandes" / "t56948.csv", sep=";", dtype=str, chunksize=1_000_000, encoding="utf-8-sig"):
        ch.columns = ["prov", "edad", "nac", "sexo", "per", "v"]
        trozos.append(ch[(ch.per == f"1 de enero de {anio}") & (ch.sexo == "Total") & ch.edad.isin(["Total", "Todas las edades"])
                         & ch.nac.isin(["Total", "Extranjero"]) & (ch.prov != "Total Nacional")])
    p = pd.concat(trozos)
    p["v"] = pd.to_numeric(p.v.str.replace(".", "", regex=False), errors="raise")
    t = p.assign(prov=p.prov.str[:2]).pivot(index="prov", columns="nac", values="v")
    assert len(t) == 52
    return 100 * t["Extranjero"] / t["Total"]


def nota_ecp() -> tuple[int, int]:
    """(nacidos fuera, población residente) a 1 de octubre de 2026, de la nota de prensa del INE."""
    t = (RAW / "r14" / "ecp_nota_3t2026.htm").read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
    tot = re.search(r"se situó en ([\d.]+) habitantes a 1 de octubre de 2026", t)
    fue = re.search(r"nacida en el extranjero -de ([\d.]+) personas-", t)
    return tuple(int(m.group(1).replace(".", "")) for m in (fue, tot))


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("r14_1_poblacion", "src/m1/r14_1_poblacion.py")
    pob, d = R11.poblacion((2015, 2022, 2026)), R11.ecv()
    claves = ["grupo", "e5"]

    def hogares(x: pd.DataFrame, j: pd.Series, w: pd.Series) -> pd.DataFrame:
        t = R11.tasa(x, j, w, claves).reindex(pob.index)
        return pd.DataFrame({p: ((pob[p[1]] - pob[p[0]]) * t).groupby("grupo").sum() for p in PERIODOS})

    j18 = R11.parte(d, 18)
    central = hogares(d, j18, d.RB050)
    r11 = pd.read_csv(OUT / "r11" / "hogares_por_edad.csv").groupby("grupo").hogares.sum()
    assert (central[(2015, 2022)] - r11).abs().max() < 1, "2015-2022 no reproduce la ronda 11"
    sens = {"principal (adultos desde 18 años)": central}
    sens.update({f"adultos desde {e} años": hogares(d, R11.parte(d, e), d.RB050) for e in (16, 25)})
    sens.update({f"solo ECV {a}": hogares(d[d.anio == a], j18[d.anio == a], d.RB050[d.anio == a]) for a in sorted(d.anio.unique())})
    s = pd.concat({k: v.T.rename_axis(["desde", "hasta"]) for k, v in sens.items()}, names=["variante"]).reset_index()
    s.to_csv(O / "hogares_sensibilidad.csv", index=False, float_format="%.0f")
    # muestreo: hogares con reposición dentro de cada edición de la ECV, como en la ronda 11
    rng = np.random.default_rng(SEED)
    hog = d.groupby("hogar").anio.first()
    ids = [hog.index[hog == a].to_numpy() for a in sorted(hog.unique())]
    bs = []
    for _ in range(R11.REPLICAS):
        m = np.bincount(np.concatenate([rng.choice(i, len(i)) for i in ids]), minlength=len(hog))
        bs.append(hogares(d, j18, d.RB050 * m[d.hogar.to_numpy()]).stack([0, 1], future_stack=True))
    ic = pd.DataFrame(bs).quantile([0.025, 0.975])
    det = pob.assign(tasa_jefatura=R11.tasa(d, j18, d.RB050, claves), n_muestral=d.groupby(claves).size())
    assert det.n_muestral.min() >= 50 and det.notna().all().all()
    for a, b in PERIODOS:
        det[f"hogares_{a}_{b}"] = (det[b] - det[a]) * det.tasa_jefatura
    det.reset_index().to_csv(O / "hogares_por_edad.csv", index=False, float_format="%.4f")
    for g, i in (("España", "ESPANA"), ("nacidos fuera", "FUERA")):
        for a, b in PERIODOS[1:]:
            com = (R11.FUENTE, f"{a}-{b}", "España", g)
            cf.add(f"R14_HOG_EDAD_{i}_{a}_{b}", round(central.loc[g, (a, b)] / 1e3), "miles de hogares", f"Hogares implicados por la variación de población "
                   f"{a}-{b} con tasa de jefatura por tramo de edad (ECV 2021-2025), {g}; IC 95 % por muestreo de hogares, sin diseño ({R14})", "C2",
                   *com, ic_inf=round(ic.loc[0.025, (g, a, b)] / 1e3), ic_sup=round(ic.loc[0.975, (g, a, b)] / 1e3))
        x = s[(s.desde == 2015) & (s.hasta == 2026)][g]
        cf.add(f"R14_HOG_EDAD_{i}_2015_2026_RANGO", round(central.loc[g, (2015, 2026)] / 1e3), "miles de hogares", "Hogares implicados 2015-2026: principal y, "
               f"como intervalo, el mínimo y el máximo de {len(x)} variantes (edad adulta desde 16, 18 o 25 años; cada edición de la ECV), {g} ({R14})", "C2",
               R11.FUENTE, "2015-2026", "España", g, ic_inf=round(x.min() / 1e3), ic_sup=round(x.max() / 1e3))
    h = det.loc["España", "hogares_2015_2026"]
    for i, v, t in (("0_24", h.loc[:20].sum(), "de menos de 25 años"), ("25_44", h.loc[25:44].sum(), "de 25 a 44 años"),
                    ("45MAS", h.loc[45:].sum(), "de 45 y más años")):
        cf.add(f"R14_HOG_EDAD_ESPANA_{i}_2015_2026", round(v / 1e3), "miles de hogares", f"Hogares implicados por la variación de la población nacida en España "
               f"{t}, 2015-2026, con tasa de jefatura por edad ({R14})", "C2", R11.FUENTE, "2015-2026", "España", "España")

    # provincias
    e22, e26 = ecp_provincias(2022), ecp_provincias(2026)
    pub = pd.read_csv(OUT / "f3" / "poblacion_provincias_ecp.csv", dtype={"prov": str}).set_index("prov").cuota_fuera * 100
    assert (e26 - pub).abs().max() < 1e-6
    pad = pd.read_csv(OUT / "f3" / "poblacion_provincias.csv", dtype={"prov": str})
    pad = 100 * pad[(pad.anio == 2022) & (pad.grupo != "España")].groupby("prov").cuota.sum()
    pad.index = pad.index.str.zfill(2)
    t = pd.DataFrame({"padron_2022": pad, "ecp_2022": e22, "ecp_2026": e26})
    assert len(t) == 52 and t.notna().all().all()
    t.assign(dif_fuente_2022=t.ecp_2022 - t.padron_2022, variacion_2022_2026=t.ecp_2026 - t.ecp_2022).rename_axis("prov").reset_index().to_csv(
        O / "provincias_2026.csv", index=False, float_format="%.3f")
    f = e26
    for i, q, v in (("MAX", f.idxmax(), f.max()), ("MIN", f.idxmin(), f.min())):
        cf.add(f"R14_POB_FUERA_PROV_{i}_2026", round(v, 1), "%", f"Provincia con {'mayor' if i == 'MAX' else 'menor'} cuota de nacidos fuera ({q}) ({R14})", "C1",
               ECP, "1-1-2026", f"provincia {q}", "nacidos fuera")
    dif = t.ecp_2022 - t.padron_2022
    cf.add("R14_POB_PROV_DIF_FUENTE_2022", round(dif.abs().max(), 1), "pp", f"Mayor diferencia provincial, en valor absoluto, entre la ECP y el padrón en la cuota "
           f"de nacidos fuera a 1-1-2022 (provincia {dif.abs().idxmax()}) ({R14})", "C1", f"{ECP} y padrón (INE)", "1-1-2022", "provincias", "nacidos fuera")
    fuera, total = nota_ecp()
    cf.add("R14_POB_FUERA_ECP_OCT2026", round(100 * fuera / total, 1), "% de la población", f"Población nacida fuera de España a 1 de octubre de 2026, dato "
           f"provisional ({fuera} de {total} residentes) ({R14})", "C1", "ECP (INE, nota de prensa del tercer trimestre de 2026)", "1-10-2026", "España",
           "nacidos fuera")
    cf.escribir()
    print((central / 1e3).round(1).to_string(), "\n", s[s.hasta == 2026].round(0).to_string(), "\n", h.round(0).to_string())
    print(t.describe().round(2).to_string(), "\n", dif.sort_values().round(2).iloc[[0, 1, -2, -1]].to_string(), f.idxmax(), f.idxmin())
    return 0


if __name__ == "__main__":
    sys.exit(main())
