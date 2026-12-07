"""M1-A2 · Bloque 2 (a posteriori): sectores y ocupaciones por origen. Descriptivo (C1 y C4), sin causalidad. Sin red.

Fuentes: EPA (rama ACT1 a 1 dígito, 10 agrupaciones de la CNAE-09, 2008-; gran grupo OCUP1 de la CNO-11, 2011-), afiliación a
la Seguridad Social (extranjeros por nacionalidad y total, por sección CNAE; segunda fuente independiente) y EES 2018 y 2022
(nacionalidad; 27 agrupaciones de actividad y 17 grupos de ocupación).
Salidas en output/a2/: sector_cuotas.csv, ocupacion_cuotas.csv, sector_contribucion.csv, sector_tres_niveles.csv,
ocupacion_tres_niveles.csv, afiliacion_seccion.csv, salarios_sector.csv, salarios_ocupacion.csv; cifras en
output/cifras/a2_2_sectores.csv. Celdas de microdatos con < 50 observaciones muestrales, suprimidas.
Años completos 2008-2025 (medias de cuatro trimestres); 2026 = media de 2026T1-T3 (con la edición nueva del 3T, solo A2).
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
import econ  # noqa: E402
import f2_ees  # noqa: E402
from a2_comun import A2, AFI, EES, EPA, OCUPACIONES, PROC_A2, RAMAS, SECCIONES, O  # noqa: E402
from comun import RAW, UMBRAL_CELDA, Cifras  # noqa: E402
from niveles import _dummies, tres_niveles  # noqa: E402

ULT = 2025


def ocupados() -> pd.DataFrame:
    d = pd.read_csv(PROC_A2 / "grandes" / "epa_ocupados.csv.gz", dtype={"prov": str, "sector": str, "ocup": str})
    d["sector"] = d["sector"].str.strip()
    d["ocup"] = d["ocup"].str.strip()
    return d


def anual(d: pd.DataFrame, dims: list[str]) -> pd.DataFrame:
    """Medias anuales (años completos) y media 2026T1-T3 etiquetada como año 2026."""
    nt = d.groupby("anio")["trim"].nunique()
    a = d.groupby(["anio"] + dims, dropna=False)[["ocu", "horas", "n_obs"]].sum().reset_index()
    a["ocu"] = a["ocu"] / a["anio"].map(nt)
    a["horas"] = a["horas"] / a["anio"].map(nt)
    return a


def cuotas_por(d: pd.DataFrame, col: str, etiquetas: dict, desde: int) -> pd.DataFrame:
    x = d[d.anio >= desde]
    x = x.assign(fuera=np.where(x.grupo == "España", "España", "nacidos fuera"))
    a = anual(x, ["fuera", "grupo", col])
    tot = a.groupby(["anio", col])["ocu"].sum().rename("ocu_total")
    f = a[a.fuera == "nacidos fuera"].groupby(["anio", col])[["ocu", "n_obs"]].sum()
    out = f.join(tot).reset_index()
    out["cuota_fuera"] = out.ocu / out.ocu_total
    out["etiqueta"] = out[col].map(etiquetas)
    out = out.rename(columns={"n_obs": "n_muestral"})
    out.loc[out.n_muestral < UMBRAL_CELDA, "cuota_fuera"] = np.nan
    g = a.groupby(["anio", "grupo", col])[["ocu", "n_obs"]].sum().reset_index()
    g["cuota_en_sector"] = g.ocu.to_numpy() / np.asarray(g.set_index(["anio", col]).index.map(tot), float)
    g["distribucion_grupo"] = g.ocu / g.groupby(["anio", "grupo"])["ocu"].transform("sum")
    g = g.rename(columns={"n_obs": "n_muestral"})
    g.loc[g.n_muestral < UMBRAL_CELDA, ["cuota_en_sector", "distribucion_grupo"]] = np.nan
    g["etiqueta"] = g[col].map(etiquetas)
    return out, g


def contribucion(d: pd.DataFrame, a0: int, a1: int) -> pd.DataFrame:
    x = d[d.anio.isin([a0, a1])]
    x = x.assign(fuera=np.where(x.grupo == "España", "España", "nacidos fuera"))
    a = anual(x, ["fuera", "sector"])
    p = a.pivot_table(index=["sector", "fuera"], columns="anio", values="ocu", aggfunc="sum").fillna(0)
    n = a.pivot_table(index=["sector", "fuera"], columns="anio", values="n_obs", aggfunc="sum").fillna(0)
    p["variacion"] = p[a1] - p[a0]
    total = p["variacion"].sum()
    p["contribucion_pct_total"] = 100 * p["variacion"] / total
    p["n_muestral"] = n[[a0, a1]].min(axis=1)
    p = p.reset_index()
    p["etiqueta"] = p.sector.map(RAMAS)
    p["periodo"] = f"{a0}-{a1}"
    p.loc[p.n_muestral < UMBRAL_CELDA, ["variacion", "contribucion_pct_total"]] = np.nan
    return p.rename(columns={a0: "ocupados_inicio", a1: "ocupados_fin"})


def tres_niveles_cat(d: pd.DataFrame, col: str, cats: list[str], anio: int, agrupar: bool) -> pd.DataFrame:
    """Probabilidad de trabajar en cada categoría, frente a los nacidos en España, en los tres niveles (MCO lineal ponderado por
    celdas; errores agrupados por provincia)."""
    x = d[d.anio == anio].copy()
    if agrupar:
        x["grupo"] = np.where(x.grupo == "España", "España", "Nacidos fuera")
    dims = ["prov", "grupo", "sexo", "edad6", "educ", "resid"]
    tot = x.groupby(dims)[["ocu", "n_obs"]].sum()
    out = []
    for c in cats:
        s = x[x[col] == c].groupby(dims)["ocu"].sum()
        cel = tot.join(s.rename("ocu_c")).fillna({"ocu_c": 0.0}).reset_index()
        cel["y"] = cel.ocu_c / cel.ocu
        r = tres_niveles(cel, "y", "ocu", n_col="n_obs")
        r[col] = c
        out.append(r)
    return pd.concat(out, ignore_index=True)


def afiliacion(cf: Cifras) -> pd.DataFrame:
    a = pd.read_csv(PROC_A2 / "afiliacion_seccion.csv.gz", dtype={"prov": str})
    n = a[a.prov == "00"].copy()
    n["cuota_extranjeros"] = n.extranjeros / n.total
    n["etiqueta"] = n.seccion.map(SECCIONES)
    n.to_csv(O / "afiliacion_seccion.csv", index=False)
    for (anio, cnae), per in (((ULT, "CNAE-09"), str(ULT)), ((2026, "CNAE-25"), "2026 (enero-septiembre)")):
        x = n[(n.anio == anio) & (n.cnae == cnae)].set_index("seccion")
        if "TOTAL" in x.index:
            cf.add(f"A2_AFI_CUOTA_EXT_TOTAL_{anio}", round(100 * x.loc["TOTAL", "cuota_extranjeros"], 1), "% de afiliados",
                   f"Afiliados extranjeros sobre el total (RG y RETA), media anual ({A2}; {cnae})", "C1", AFI, per, "España", "extranjeros")
        if cnae == "CNAE-09":
            for s in ("A", "F", "I", "T", "G", "Q", "N", "H"):
                if s in x.index:
                    cf.add(f"A2_AFI_CUOTA_EXT_{s}_{anio}", round(100 * x.loc[s, "cuota_extranjeros"], 1), "% de afiliados",
                           f"Afiliados extranjeros sobre el total en la sección {s} ({SECCIONES[s]}), media anual ({A2})", "C1",
                           AFI, per, "España", "extranjeros")
    x12 = n[(n.anio == 2012) & (n.cnae == "CNAE-09")].set_index("seccion")
    if "TOTAL" in x12.index:
        cf.add("A2_AFI_CUOTA_EXT_TOTAL_2012", round(100 * x12.loc["TOTAL", "cuota_extranjeros"], 1), "% de afiliados",
               f"Afiliados extranjeros sobre el total (RG y RETA), media anual ({A2})", "C1", AFI, "2012", "España", "extranjeros")
    return n


# ── EES: brechas salariales dentro de cada sector y ocupación ──────────────────────────────────────────────────────────
def ees(anio: int) -> pd.DataFrame:
    d = f2_ees.leer(anio)
    with zipfile.ZipFile(RAW / "ees" / "grandes" / f"datos_{anio}.zip") as z:
        n = [x for x in z.namelist() if re.match(r"(?i)^csv/ees_\d{4}\.(csv|tab)$", x)][0]
        c = pd.read_csv(io.BytesIO(z.read(n)), sep="\t", dtype=str, usecols=["CNACE", "CNO1"], keep_default_na=False)
    d["cnace2"] = c["CNACE"].str.strip().to_numpy()
    d["cno17"] = c["CNO1"].str.strip().to_numpy()
    d = d[(d.salario_hora > 1) & (d.salario_hora < 500) & (d.factor > 0)].copy()
    d["lw"] = np.log(d.salario_hora)
    return d


def brechas_dentro(d: pd.DataFrame, col: str) -> pd.DataFrame:
    out = []
    for c, x in d.groupby(col):
        n_ext = int(x.extranjero.sum())
        fila = {col: c, "n_muestral": n_ext, "n_total": len(x), "cuota_ext_asalariados": np.average(x.extranjero, weights=x.factor)}
        if n_ext >= UMBRAL_CELDA:
            g = x.extranjero.to_numpy(float)
            cl = x.establecimiento.astype(str).to_numpy()
            k = np.ones((len(x), 1))
            x = x.assign(es=x.edad.astype(str) + "|" + x.sexo.astype(str))
            for nivel, X in (("bruto", np.column_stack([k, g])), ("edad y sexo", np.column_stack([k, g, _dummies(x, ["es"])])),
                             ("completo", np.column_stack([k, g, _dummies(x, ["es", "estudios", "nuts1"])]))):
                r = econ.ols(x.lw.to_numpy(float), X, cl, x.factor.to_numpy(float))
                fila[f"brecha_{nivel}"] = 100 * (np.exp(r["b"][1]) - 1)
                fila[f"ee_{nivel}"] = 100 * r["se"][1]
        else:
            fila["cuota_ext_asalariados"] = np.nan
        out.append(fila)
    return pd.DataFrame(out)


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("a2_2_sectores", "src/m1/a2_2_sectores.py")
    d = ocupados()
    d = d[d.sector.isin(RAMAS)]
    # 1. cuotas por rama (2008-) y por ocupación (2011-)
    s_f, s_g = cuotas_por(d, "sector", RAMAS, 2008)
    o_f, o_g = cuotas_por(d[d.ocup.isin(OCUPACIONES)], "ocup", OCUPACIONES, 2011)
    s_f.to_csv(O / "sector_cuotas.csv", index=False)
    s_g.to_csv(O / "sector_cuotas_grupo.csv", index=False)
    o_f.to_csv(O / "ocupacion_cuotas.csv", index=False)
    o_g.to_csv(O / "ocupacion_cuotas_grupo.csv", index=False)
    for (tab, col, eti, pref) in ((s_f, "sector", RAMAS, "RAMA"), (o_f, "ocup", OCUPACIONES, "OCUP")):
        for a in (2008 if pref == "RAMA" else 2011, ULT, 2026):
            x = tab[tab.anio == a]
            per = "2026T1-T3" if a == 2026 else str(a)
            for _, r in x.iterrows():
                if pd.notna(r.cuota_fuera):
                    cf.add(f"A2_EPA_CUOTA_FUERA_{pref}{r[col]}_{a}", round(100 * r.cuota_fuera, 1), "% de ocupados",
                           f"Nacidos fuera sobre los ocupados de {'la rama' if pref == 'RAMA' else 'el gran grupo'} «{eti[r[col]]}» ({A2})",
                           "C1", EPA, per, "España", "nacidos fuera")
    tot = anual(d.assign(fuera=np.where(d.grupo == "España", "E", "F")), ["fuera"])
    for a in (2008, ULT, 2026):
        x = tot[tot.anio == a].set_index("fuera")["ocu"]
        cf.add(f"A2_EPA_CUOTA_FUERA_TOTAL_{a}", round(100 * x["F"] / x.sum(), 1), "% de ocupados",
               f"Nacidos fuera sobre el total de ocupados ({A2})", "C1", EPA, "2026T1-T3" if a == 2026 else str(a), "España",
               "nacidos fuera")
    # 2. contribución al empleo creado
    c = pd.concat([contribucion(d, 2014, ULT), contribucion(d, 2019, ULT)])
    c.to_csv(O / "sector_contribucion.csv", index=False)
    for per, x in c.groupby("periodo"):
        f = x[x.fuera == "nacidos fuera"]["variacion"].sum() / x["variacion"].sum()
        cf.add(f"A2_EPA_CONTRIB_FUERA_{per.replace('-', '_')}", round(100 * f, 1), "% de la variación del empleo",
               f"Parte del aumento de los ocupados aportada por los nacidos fuera ({A2}; medias anuales)", "C1", EPA, per, "España",
               "nacidos fuera")
    # 3. tres niveles: probabilidad de trabajar en cada rama y ocupación (2025)
    tn_s = pd.concat([tres_niveles_cat(d, "sector", list(RAMAS), ULT, agr).assign(definicion=lab)
                      for agr, lab in ((True, "nacidos fuera"), (False, "grupo de origen"))])
    tn_o = pd.concat([tres_niveles_cat(d[d.ocup.isin(OCUPACIONES)], "ocup", list(OCUPACIONES), ULT, agr).assign(definicion=lab)
                      for agr, lab in ((True, "nacidos fuera"), (False, "grupo de origen"))])
    tn_s.to_csv(O / "sector_tres_niveles.csv", index=False)
    tn_o.to_csv(O / "ocupacion_tres_niveles.csv", index=False)
    for tab, col, eti, pref in ((tn_s, "sector", RAMAS, "RAMA"), (tn_o, "ocup", OCUPACIONES, "OCUP")):
        x = tab[(tab.definicion == "nacidos fuera")]
        for _, r in x.iterrows():
            if pd.isna(r.brecha):
                continue
            cf.add(f"A2_EPA_DIF_{pref}{r[col]}_{r.nivel_ajuste.replace(' ', '_')}", round(100 * r.brecha, 1), "pp",
                   f"Diferencia en la probabilidad de trabajar en «{eti[r[col]]}», nacidos fuera frente a nacidos en España "
                   f"({r.nivel_ajuste}; {A2})", "C1" if r.nivel_ajuste == "bruto" else "C4", EPA, str(ULT), "España",
                   "nacidos fuera", nivel_ajuste=r.nivel_ajuste, ic_inf=round(100 * (r.brecha - 1.96 * r.ee), 1),
                   ic_sup=round(100 * (r.brecha + 1.96 * r.ee), 1))
    # 4. afiliación por sección (segunda fuente)
    afiliacion(cf)
    # 5. salarios por sector y ocupación (EES)
    for anio in (2018, 2022):
        e = ees(anio)
        for col, nom in (("cnace2", "sector"), ("cno17", "ocupacion")):
            b = brechas_dentro(e, col)
            b["anio"] = anio
            b.to_csv(O / f"salarios_{nom}_{anio}.csv", index=False)
            if anio == 2022:
                for _, r in b.dropna(subset=["brecha_completo"]).iterrows():
                    for nivel in ("bruto", "completo"):
                        cf.add(f"A2_EES_BRECHA_{nom.upper()}_{r[col]}_{nivel}", round(r[f"brecha_{nivel}"], 1), "% del salario por hora",
                               f"Brecha salarial por hora de los trabajadores extranjeros frente a los españoles dentro de "
                               f"{'la actividad' if nom == 'sector' else 'el grupo de ocupación'} {r[col]} de la EES ({nivel}; "
                               f"{'edad, sexo, estudios y NUTS1' if nivel == 'completo' else 'sin ajuste'}; sin años de residencia; {A2})",
                               "C1" if nivel == "bruto" else "C4", EES, str(anio), "España", "extranjeros (nacionalidad)",
                               nivel_ajuste=nivel, ic_inf=round(r[f"brecha_{nivel}"] - 1.96 * r[f"ee_{nivel}"], 1),
                               ic_sup=round(r[f"brecha_{nivel}"] + 1.96 * r[f"ee_{nivel}"], 1))
    cf.escribir()
    print("a2_2_sectores: hecho;", len(cf.filas), "cifras")
    return 0


if __name__ == "__main__":
    sys.exit(main())
