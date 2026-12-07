"""M1-A3 · Bloque 7 (a posteriori): mejora 2, pretendencia de P1-E3a con la EPA 1999-2004 (docs/ampliacion_a3.md, 7).

Solo verificación (capa C4): no cambia ninguna clasificación de la fase 5.
Variable: tasa de empleo de los nacidos en España de 16-64 años con estudios bajos, medias anuales de los cuatro trimestres, por
provincia (50, sin Ceuta ni Melilla), a partir de los microdatos trimestrales anonimizados de la EPA 1999-2004 (diseño disereg_epa9904,
registros de nivel 1). Nacidos en España: región de nacimiento extranjera en blanco (como en F2). Ocupados: AOI 03-04; población: AOI
03-09; la «población contada aparte» (AOI 01-02, servicio militar, hasta 2001) se excluye del numerador y del denominador en todos los
años para que la serie sea homogénea. Estudios bajos: NFORM AN, P1, P2, S1 (2000-2004, la misma correspondencia que F2 para 2005-2020);
en 1999 la variable es ESTUD (clasificación anterior) y se aproxima con los códigos 01-05 (hasta la secundaria obligatoria o el
certificado de escolaridad), con la FP de primer grado (06-07) como media; la correspondencia es aproximada y se dice.
Regresión (la de la pretendencia publicada, F5_P1_PRETEND_p): Δ tasa sobre z_A controlando z_P0 y la suma de cuotas, ponderada por la
población de 2005 de la especificación principal, con EE robustos (HC1) y además p por wild cluster bootstrap restringido de Webb
agrupado por comunidad autónoma (< 40 clusters). Ventanas: 1999→2004 (principal de esta verificación) y 2000→2004 (sin el cambio de
clasificación de estudios). Variante con la tasa estandarizada por edad (pesos de 2005 de los nativos con estudios bajos, los de la
lectura de P1-E3a). No hay AKM0: en la regresión de forma reducida sobre el instrumento la pretendencia publicada tampoco lo usa (se dice).
Salidas: data/processed/a3/epa9904_celdas.csv.gz, output/a3/pretendencia_e3a.csv, pretendencia_e3a_provincias.csv y cifras A3_B7_*.
"""
from __future__ import annotations

import io
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a3_comun as C  # noqa: E402
import econ  # noqa: E402
import f5_p1_shiftshare as p1  # noqa: E402
from comun import UMBRAL_CELDA, Cifras  # noqa: E402

CAMPOS = [("nivel", 12, 13), ("prov", 5, 7), ("e5", 15, 17), ("reg", 29, 32), ("est", 38, 40), ("aoi", 165, 167), ("f", 169, 176)]
E6 = {"16": "16-24", "20": "16-24", "25": "25-34", "30": "25-34", "35": "35-44", "40": "35-44", "45": "45-54", "50": "45-54",
      "55": "55-64", "60": "55-64"}
BAJA_2000 = {"AN", "P1", "P2", "S1"}
BAJA_1999 = {"01", "02", "03", "04", "05"}
FUENTE = "EPA 1999-2004 (INE, microdatos trimestrales anonimizados) y padrón (INE)"


def trimestre(ruta: Path) -> pd.DataFrame:
    with zipfile.ZipFile(ruta) as z:
        nombre = next(n for n in z.namelist() if re.search(r"datos_\dt\d\d", n, re.I))
        txt = z.read(nombre)
    d = pd.read_fwf(io.BytesIO(txt), colspecs=[(a, b) for _, a, b in CAMPOS], names=[c for c, _, _ in CAMPOS], dtype=str,
                    keep_default_na=False)
    d = d[(d.nivel == "1") & d.e5.isin(E6) & d.aoi.isin([f"{i:02d}" for i in range(3, 10)]) & (d.reg.str.strip() == "")]
    m = re.search(r"(\d)t(\d\d)", ruta.name)
    anio = 1900 + int(m.group(2)) if int(m.group(2)) > 50 else 2000 + int(m.group(2))
    est = d.est.str.strip()
    baja = est.isin(BAJA_1999) if anio == 1999 else est.isin(BAJA_2000)
    return pd.DataFrame({"anio": anio, "trim": int(m.group(1)), "prov": d.prov.str.zfill(2), "edad6": d.e5.map(E6),
                         "educ": np.where(baja, "baja", np.where(est == "", "no consta", "media_alta")),
                         "w": pd.to_numeric(d.f, errors="coerce"), "ocu": d.aoi.isin(["03", "04"]).astype(float)})


def celdas() -> pd.DataFrame:
    p = C.PROC_A3 / "epa9904_celdas.csv.gz"
    if p.exists():
        return pd.read_csv(p, dtype={"prov": str})
    filas = []
    for ruta in sorted((C.RAW_A3 / "grandes").glob("epa_datos_*.zip")):
        d = trimestre(ruta)
        g = d.assign(wo=d.w * d.ocu).groupby(["anio", "trim", "prov", "edad6", "educ"])
        filas.append(pd.DataFrame({"pob": g.w.sum(), "ocu": g.wo.sum(), "n_obs": g.size()}).reset_index())
    c = pd.concat(filas, ignore_index=True)
    assert c.groupby("anio").trim.nunique().eq(4).all() and set(c.anio) == set(range(1999, 2005))
    # medias anuales de los cuatro trimestres (el factor eleva a la población de cada trimestre)
    c = c.groupby(["anio", "prov", "edad6", "educ"]).agg(pob=("pob", "sum"), ocu=("ocu", "sum"), n_obs=("n_obs", "sum")).reset_index()
    c[["pob", "ocu"]] /= 4
    C.PROC_A3.mkdir(parents=True, exist_ok=True)
    c.to_csv(p, index=False, float_format="%.3f")
    return c


def tasas(c: pd.DataFrame, w05: pd.Series) -> pd.DataFrame:
    b = c[c.educ == "baja"]
    g = b.groupby(["prov", "anio"])
    t = pd.DataFrame({"tasa": g.ocu.sum() / g.pob.sum(), "n_obs": g.n_obs.sum()})
    e = b.groupby(["prov", "anio", "edad6"]).apply(lambda x: x.ocu.sum() / x.pob.sum() if x.pob.sum() > 0 else np.nan,
                                                   include_groups=False).unstack()
    t["tasa_estand"] = (e[w05.index] * w05).sum(axis=1) / (e[w05.index].notna() * w05).sum(axis=1)
    return t.reset_index()


def instrumento() -> pd.DataFrame:
    """z_A, z_P0, suma de cuotas y población de 2005 de la especificación principal de P1 (el mismo cálculo que p1.pretendencia)."""
    spec = p1.PRINCIPAL
    P, E, c = p1.padron(), p1.ecp(), p1.epa_nativos()
    ctrl0, bart, paro = p1.controles(c)
    vacio = pd.DataFrame(index=pd.MultiIndex.from_tuples([], names=["prov", "anio"]))
    d, *_ = p1.panel(dict(spec, diseno="apilado"), P, E, vacio, (ctrl0, bart), paro)
    dA = d[d.periodo == "A"].set_index("prov")
    tot = P[P.nacionalidad == "total"].pivot_table(index=["anio", "prov"], columns="pais", values="valor", aggfunc="sum").fillna(0)
    nt = tot.groupby(level=0).sum()
    sh = P[(P.anio == spec["base"]) & (P.nacionalidad == ("extranjera" if spec["solo_extranjera"] else "total"))].pivot_table(
        index="prov", columns="pais", values="valor", aggfunc="sum").fillna(0)
    cuota = sh.div(sh.sum(axis=0).where(sh.sum(axis=0) > 0), axis=1).fillna(0)
    dM0 = (nt.loc[2005] - nt.loc[1998]).reindex(cuota.columns).fillna(0)
    z0 = (cuota * dM0).sum(axis=1) / dA.pob0.reindex(cuota.index)
    w05 = c[(c.anio == 2005) & (c.educ == "baja") & (c.edad6 != "65+")].groupby("edad6").pob.sum()
    out = pd.DataFrame({"zA": dA.z, "z0": z0, "suma": dA.suma_cuotas, "w": dA.pob0})
    out.attrs["w05"] = w05 / w05.sum()
    return out


def regresion(y: pd.Series, z: pd.DataFrame, ccaa: pd.Series) -> dict:
    r = pd.concat([y.rename("y"), z, ccaa.rename("ccaa")], axis=1).dropna()
    X = np.column_stack([np.ones(len(r)), r.zA, r.z0, r.suma])
    o = econ.ols(r.y.to_numpy(), X, None, r.w.to_numpy())
    from scipy import stats
    t = o["b"][1] / o["se"][1]
    p_wcb = econ.wcr_boot(r.y.to_numpy(), X, 1, r.ccaa.to_numpy(), B=9999, w=r.w.to_numpy())["p"]
    return {"coef_zA": float(o["b"][1]), "ee": float(o["se"][1]), "p": float(2 * (1 - stats.norm.cdf(abs(t)))),
            "p_wcb_ccaa": float(p_wcb), "n": len(r), "clusters": int(r.ccaa.nunique())}


def main() -> int:
    C.O.mkdir(parents=True, exist_ok=True)
    c = celdas()
    z = instrumento()
    t = tasas(c, z.attrs["w05"])
    assert t.prov.nunique() >= 50
    from territorio import PROV   # código de provincia → (nombre, comunidad), el mismo que usa wcb_ccaa de P1
    ccaa = pd.Series({k: v[1] for k, v in PROV.items()})
    tv = t.pivot(index="prov", columns="anio", values=["tasa", "tasa_estand", "n_obs"])
    filas, cf = [], Cifras("a3_7_pretendencia_epa", "src/m1/a3_7_pretendencia_epa.py")
    for var in ("tasa", "tasa_estand"):
        for a0 in (1999, 2000):
            y = 100 * (tv[(var, 2004)] - tv[(var, a0)])
            ok = (tv[("n_obs", 2004)] >= UMBRAL_CELDA) & (tv[("n_obs", a0)] >= UMBRAL_CELDA)
            r = regresion(y[ok].reindex(z.index), z, ccaa)
            filas.append({"variable": var, "ventana": f"{a0}-2004", **r})
    res = pd.DataFrame(filas)
    res.to_csv(C.O / "pretendencia_e3a.csv", index=False, float_format="%.5f")
    tv.columns = [f"{a}_{b}" for a, b in tv.columns]
    tv.join(z.drop(columns="w")).to_csv(C.O / "pretendencia_e3a_provincias.csv", float_format="%.5f")
    for _, x in res.iterrows():
        k = f"{'ESTAND' if x.variable == 'tasa_estand' else 'TASA'}_{x.ventana.replace('-', '_')}"
        desc = (f"Pretendencia de P1-E3a: Δ de la tasa de empleo de los nacidos en España de 16-64 con estudios bajos "
                f"{x.ventana.replace('-', '→')}{' (estandarizada por edad, pesos de 2005)' if x.variable == 'tasa_estand' else ''}, en pp, "
                f"sobre z_A controlando z_P0 ({x.n} provincias; EPA anterior a la ruptura de 2005) ({C.A3})")
        cf.add(f"A3_B7_PRETEND_{k}_COEF", round(x.coef_zA, 2), "pp por unidad de z_A", desc, "C4", FUENTE, x.ventana, "50 provincias",
               "nacidos en España", nivel_ajuste="z_P0 y suma de cuotas", ic_inf=round(x.coef_zA - 1.96 * x.ee, 2),
               ic_sup=round(x.coef_zA + 1.96 * x.ee, 2))
        de = float(z.zA.std())
        cf.add(f"A3_B7_PRETEND_{k}_1DE", round(x.coef_zA * de, 1), "pp", desc.replace(
            "Pretendencia", f"Pretendencia por una desviación típica de z_A ({de:.3f})"), "C4", FUENTE, x.ventana, "50 provincias",
            "nacidos en España", nivel_ajuste="z_P0 y suma de cuotas")
        cf.add(f"A3_B7_PRETEND_{k}_p", round(x.p, 3), "p", desc.replace("Pretendencia", "p (HC1) de la pretendencia"), "C4", FUENTE,
               x.ventana, "50 provincias", "nacidos en España", nivel_ajuste="z_P0 y suma de cuotas")
        cf.add(f"A3_B7_PRETEND_{k}_p_WCB", round(x.p_wcb_ccaa, 3), "p", desc.replace(
            "Pretendencia", f"p del wild cluster bootstrap de Webb por comunidad ({x.clusters} clusters) de la pretendencia"), "C4", FUENTE,
            x.ventana, "50 provincias", "nacidos en España", nivel_ajuste="z_P0 y suma de cuotas")
    cf.escribir()
    print(f"a3_7_pretendencia_epa: {len(cf.filas)} cifras")
    print(res.round(4).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
