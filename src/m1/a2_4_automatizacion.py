"""M1-A2 · Bloque 4 (a posteriori): automatización, robotización e IA por ocupación, sector y origen. Exploratorio (C4) salvo
los datos de uso de robots e IA en empresas (C1). Sin red. Ningún resultado es causal: riesgo o exposición técnica ≠ automatización
efectiva (Arntz, Gregory y Zierahn, 2016).

Índices por ocupación (ISCO-08 a 4 dígitos), todos de ficheros públicos registrados en data/raw/a2:
- OIT 2025 (Gmyrek et al., Working Paper 140, tabla A1): exposición media a la IA generativa (0-1) y gradiente (sin exposición,
  exposición mínima, gradientes 1-4).
- Eloundou et al. (2024): exposición a los LLM, β = E1 + ½E2 valorada por GPT-4 (O*NET-SOC 2019).
- Webb (2020), recopilado en el repositorio de Eloundou et al.: percentil de exposición a robots, a software y a la IA (SOC 2010).
- Frey y Osborne (2017), recopilado en el mismo repositorio: probabilidad de automatización (SOC 2010).
Pasarelas: O*NET-SOC 2019 ↔ ESCO/ISCO-08 (O*NET Resource Center; el código SOC 2010 de 6 dígitos se enlaza por los 7 primeros
caracteres del O*NET-SOC 2019); CNO-11 ↔ CIUO-08 (INE). Agregación: cada ISCO-08 de 4 dígitos pesa el empleo de España de su
grupo ISCO a 2 dígitos (Eurostat lfsa_egai2d, 2025) repartido a partes iguales entre sus ocupaciones con dato, y se reparte a
partes iguales entre las CNO-11 con las que se corresponde; de ahí al gran grupo CNO-11 (EPA, 1 dígito) y a los 17 grupos de la EES.
Con un dígito, la variación dentro de cada gran grupo se pierde (diferencias por origen atenuadas): la EES con 17 grupos sirve de
contraste.
Robots e IA por sector: Eurostat, encuesta de uso de TIC en empresas de 10 o más asalariados (isoc_eb_p3dn2, 2022: empresas que
usan robots industriales o de servicio; isoc_eb_ain2, 2025: empresas que usan alguna tecnología de IA), ponderado con la
estructura por sección de los afiliados extranjeros y no extranjeros (secciones cubiertas por la encuesta); y explotaciones agrarias
que usan robótica (ef_mp_digi, 2023). Robots instalados por sector (IFR): de pago, NO ESTIMABLE con datos públicos.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import econ  # noqa: E402
from a2_2_sectores import anual, ees, ocupados  # noqa: E402
from a2_comun import A2, AFI, EES, EPA, OCUPACIONES, PROC_A2, RAMAS, RAW_A2, SECCIONES, O  # noqa: E402
from comun import UMBRAL_CELDA, Cifras  # noqa: E402
from niveles import _dummies, tres_niveles  # noqa: E402

ULT = 2025
INDICES = {"oit": "exposición a la IA generativa (OIT 2025, 0-1)", "eloundou": "exposición a los LLM (Eloundou et al. 2024, β, 0-1)",
           "webb_robot": "exposición a robots (Webb 2020, percentil 0-100)", "webb_software": "exposición a software (Webb 2020, percentil)",
           "webb_ia": "exposición a la IA (Webb 2020, percentil)", "frey_osborne": "probabilidad de automatización (Frey y Osborne, 0-1)",
           "oit_expuesta": "en ocupación expuesta a la IA generativa (OIT, gradientes 1-4)",
           "oit_alta": "en ocupación muy expuesta a la IA generativa (OIT, gradientes 3-4)",
           "fo_alto": "en ocupación con riesgo alto de automatización (Frey y Osborne > 0,7)",
           "robot_alto": "en ocupación muy expuesta a robots (Webb, percentil ≥ 75)"}
FUENTE_IDX = {"oit": "OIT, Working Paper 140 (2025)", "eloundou": "Eloundou et al. (2024), repositorio de replicación",
              "webb_robot": "Webb (2020) en el repositorio de Eloundou et al.", "webb_software": "Webb (2020) en el repositorio de Eloundou et al.",
              "webb_ia": "Webb (2020) en el repositorio de Eloundou et al.", "frey_osborne": "Frey y Osborne (2017) en el repositorio de Eloundou et al.",
              "oit_expuesta": "OIT, Working Paper 140 (2025)", "oit_alta": "OIT, Working Paper 140 (2025)",
              "fo_alto": "Frey y Osborne (2017) en el repositorio de Eloundou et al.", "robot_alto": "Webb (2020) en el repositorio de Eloundou et al."}


# ── índices a ISCO-08 de 4 dígitos ─────────────────────────────────────────────────────────────────────────────────────
def oit() -> pd.DataFrame:
    return leer_oit((RAW_A2 / "oit_wp140_index.html").read_text(encoding="utf-8"))


def leer_oit(t: str) -> pd.DataFrame:
    """Tabla A1 del Working Paper 140 de la OIT (página HTML): gradiente, ISCO-08 de 4 dígitos, título, media y desviación."""
    t = re.sub(r"\s+", " ", re.sub(r"&nbsp;", " ", re.sub(r"<[^>]+>", " ", t)))
    seg = t[t.find("Table A1. ISCO-08 occupations by exposure gradient"):]
    filas = re.findall(r"(Not Exposed|Minimal Exposure|Gradient \d) (\d{4}) ([^0-9]+?) (\d(?:\.\d+)?) (\d(?:\.\d+)?) ", seg)
    d = pd.DataFrame(filas, columns=["gradiente", "isco4", "titulo", "oit", "oit_sd"]).drop_duplicates("isco4")
    d["oit"] = d.oit.astype(float)
    d["oit_expuesta"] = d.gradiente.str.startswith("Gradient").astype(float)
    d["oit_alta"] = d.gradiente.isin(["Gradient 3", "Gradient 4"]).astype(float)
    return d.set_index("isco4")


def pasarela_onet() -> pd.DataFrame:
    x = pd.read_excel(RAW_A2 / "onet_esco_to_onetsoc.xlsx", header=None, dtype=str, skiprows=4).iloc[:, [0, 2]]
    x.columns = ["esco", "onet"]
    x = x.dropna()
    x["isco4"] = x.esco.str.split(".").str[0].str.zfill(4)
    x["soc6"] = x.onet.str[:7]
    return x[x.isco4.str.fullmatch(r"\d{4}")].drop_duplicates(["isco4", "onet"])


def externos() -> pd.DataFrame:
    p = pasarela_onet()
    e = pd.read_csv(RAW_A2 / "eloundou_occ_level.csv").rename(columns={"O*NET-SOC Code": "onet", "dv_rating_beta": "eloundou"})
    a = pd.read_csv(RAW_A2 / "eloundou_autoScores.csv", usecols=["simpleOcc", "year", "pct_robot", "pct_software", "pct_ai", "freyOsborne"])
    a = a[a.year == a.year.max()].rename(columns={"simpleOcc": "soc6", "pct_robot": "webb_robot", "pct_software": "webb_software",
                                                    "pct_ai": "webb_ia", "freyOsborne": "frey_osborne"}).drop(columns="year")
    i1 = p.merge(e[["onet", "eloundou"]], on="onet", how="inner").groupby("isco4")["eloundou"].mean()
    i2 = p.drop_duplicates(["isco4", "soc6"]).merge(a, on="soc6", how="inner").groupby("isco4")[
        ["webb_robot", "webb_software", "webb_ia", "frey_osborne"]].mean()
    d = pd.concat([i1, i2], axis=1)
    d["fo_alto"] = (d.frey_osborne > 0.7).astype(float).where(d.frey_osborne.notna())
    d["robot_alto"] = (d.webb_robot >= 75).astype(float).where(d.webb_robot.notna())
    return d


def pesos_isco2() -> pd.Series:
    x = pd.read_csv(RAW_A2 / "lfsa_egai2d.csv.gz", dtype=str)
    x = x[(x.geo == "ES") & (x.sex == "T") & (x.age == "Y_GE15") & (x.TIME_PERIOD == str(ULT)) & x.isco08.str.fullmatch(r"OC\d\d")]
    return pd.to_numeric(x.set_index(x.isco08.str[2:]).OBS_VALUE, errors="coerce").dropna()


def correspondencia() -> pd.DataFrame:
    c = pd.read_excel(RAW_A2 / "ine_corr_cno11_ciuo08.xls", header=None, dtype=str, skiprows=3).iloc[:, [0, 3]]
    c.columns = ["cno4", "isco4"]
    c = c.dropna()
    c = c[c.cno4.str.strip().str.fullmatch(r"\d{1,4}") & c.isco4.str.strip().str.fullmatch(r"\d{1,4}")]
    c = c.assign(cno4=c.cno4.str.strip().str.zfill(4), isco4=c.isco4.str.strip().str.zfill(4)).drop_duplicates()
    s = pd.read_excel(RAW_A2 / "ine_cno11_estructura.xls", header=None, dtype=str).iloc[:, 0].dropna().str.strip()
    letra, mapa = None, {}
    for v in s:
        if re.fullmatch(r"[A-Q]", v):
            letra = v
        elif re.fullmatch(r"\d\d", v) and letra:
            mapa[v] = letra + "0"
    c["cno1"] = c.cno4.str[0]
    c["ees17"] = c.cno4.str[:2].map(mapa)
    return c


def tabla_indices() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Índices por ISCO-08 de 4 dígitos con su peso y pares CNO-11 × ISCO-08 con peso."""
    idx = oit().join(externos(), how="outer")
    w2 = pesos_isco2()
    idx["isco2"] = idx.index.str[:2]
    c = correspondencia()
    pares = c.merge(idx.reset_index().rename(columns={"index": "isco4"}), on="isco4", how="left")
    pares["isco2"] = pares.isco4.str[:2]
    n_isco = pares.drop_duplicates("isco4").groupby("isco2")["isco4"].count()
    n_cno = pares.groupby("isco4")["cno4"].transform("count")
    pares["peso"] = pares.isco2.map(w2).fillna(0) / pares.isco2.map(n_isco) / n_cno
    return idx, pares


def agregar(pares: pd.DataFrame, nivel: str) -> pd.DataFrame:
    out = {}
    for k in INDICES:
        z = pares.dropna(subset=[k, nivel])
        z = z[z.peso > 0]
        out[k] = z.groupby(nivel).apply(lambda g: np.average(g[k], weights=g.peso), include_groups=False)
    r = pd.DataFrame(out)
    r["cobertura_peso"] = pares.dropna(subset=["oit"]).groupby(nivel)["peso"].sum() / pares.groupby(nivel)["peso"].sum()
    return r


# ── aplicación a la EPA y a la EES ─────────────────────────────────────────────────────────────────────────────────────
def epa(por_cno1: pd.DataFrame, cf: Cifras) -> pd.DataFrame:
    d = ocupados()
    d = d[d.ocup.isin([k for k in OCUPACIONES if k != "0"]) & d.sector.isin(RAMAS)]
    filas, tn = [], []
    serie = []
    for anio in range(2011, ULT + 1):
        a = anual(d[d.anio == anio], ["grupo", "ocup"])
        a["fuera"] = np.where(a.grupo == "España", "España", "nacidos fuera")
        for f, x in a.groupby("fuera"):
            fila = {"anio": anio, "grupo": f, "n_muestral": int(x.n_obs.sum())}
            for k in INDICES:
                fila[k] = np.average(x.ocup.map(por_cno1[k]), weights=x.ocu)
            serie.append(fila)
    pd.DataFrame(serie).to_csv(O / "automatizacion_serie_epa.csv", index=False)
    x = d[d.anio == ULT]
    dims = ["prov", "grupo", "sexo", "edad6", "educ", "resid", "ocup"]
    cel = x.groupby(dims)[["ocu", "n_obs"]].sum().reset_index()
    for k in INDICES:
        cel[k] = cel.ocup.map(por_cno1[k])
    for agr, lab in ((True, "nacidos fuera"), (False, "grupo de origen")):
        c2 = cel.copy()
        if agr:
            c2["grupo"] = np.where(c2.grupo == "España", "España", "Nacidos fuera")
        for k in INDICES:
            r = tres_niveles(c2, k, "ocu", n_col="n_obs")
            r["indice"], r["definicion"] = k, lab
            tn.append(r)
        for g, z in c2.groupby("grupo"):
            fila = {"definicion": lab, "grupo": g, "n_muestral": int(z.n_obs.sum())}
            for k in INDICES:
                fila[k] = np.average(z[k], weights=z.ocu)
            filas.append(fila)
    t = pd.concat(tn, ignore_index=True)
    t.to_csv(O / "automatizacion_tres_niveles_epa.csv", index=False)
    m = pd.DataFrame(filas)
    m.loc[m.n_muestral < UMBRAL_CELDA, list(INDICES)] = np.nan
    m.to_csv(O / "automatizacion_medias_epa.csv", index=False)
    # por rama: media del índice de nacidos fuera y de nacidos en España dentro de cada rama
    rr = []
    for (s, f), z in x.assign(fuera=np.where(x.grupo == "España", "España", "nacidos fuera")).groupby(["sector", "fuera"]):
        z = z.groupby("ocup")[["ocu", "n_obs"]].sum()
        fila = {"sector": s, "etiqueta": RAMAS[s], "grupo": f, "n_muestral": int(z.n_obs.sum())}
        for k in INDICES:
            fila[k] = np.average(z.index.map(por_cno1[k]), weights=z.ocu)
        rr.append(fila)
    rr = pd.DataFrame(rr)
    rr.loc[rr.n_muestral < UMBRAL_CELDA, list(INDICES)] = np.nan
    rr.to_csv(O / "automatizacion_ramas_epa.csv", index=False)
    mm = m[m.definicion == "nacidos fuera"].set_index("grupo")
    for k in INDICES:
        es_cuota = k in ("oit_expuesta", "oit_alta", "fo_alto", "robot_alto")
        esc, uni = (100, "% de ocupados") if es_cuota else (1, "índice" if not k.startswith("webb") else "percentil")
        for g, etq in (("España", "ESP"), ("Nacidos fuera", "FUERA")):
            cf.add(f"A2_AUT_{k.upper()}_{etq}_{ULT}", round(esc * mm.loc[g, k], 3 if not es_cuota else 1), uni,
                   f"{'Ocupados ' + INDICES[k] if es_cuota else 'Media de ' + INDICES[k]}, {'nacidos en España' if etq == 'ESP' else 'nacidos fuera'}; "
                   f"asignada por gran grupo CNO-11 de la EPA ({A2})", "C4", f"{EPA}; {FUENTE_IDX[k]}", str(ULT), "España",
                   "España" if etq == "ESP" else "nacidos fuera")
        for _, r in t[(t.indice == k) & (t.definicion == "nacidos fuera")].iterrows():
            if pd.isna(r.brecha):
                continue
            cf.add(f"A2_AUT_DIF_{k.upper()}_{r.nivel_ajuste.replace(' ', '_')}_{ULT}", round(esc * r.brecha, 3 if not es_cuota else 1),
                   "pp" if es_cuota else uni,
                   f"Diferencia nacidos fuera menos nacidos en España en {INDICES[k]} ({r.nivel_ajuste}; gran grupo CNO-11; {A2})", "C4",
                   f"{EPA}; {FUENTE_IDX[k]}", str(ULT), "España", "nacidos fuera", nivel_ajuste=r.nivel_ajuste,
                   ic_inf=round(esc * (r.brecha - 1.96 * r.ee), 3), ic_sup=round(esc * (r.brecha + 1.96 * r.ee), 3))
    return m


def ees_contraste(por17: pd.DataFrame, cf: Cifras) -> pd.DataFrame:
    e = ees(2022)
    e = e[e.cno17.isin(por17.index)]
    out = []
    base = e
    for k in ("oit", "eloundou", "webb_robot", "frey_osborne", "oit_expuesta", "fo_alto"):
        e = base.assign(**{k: base.cno17.map(por17[k])})
        e = e[e[k].notna()]  # grupos sin índice (p. ej., militares en la OIT) quedan fuera para ese índice
        g = e.extranjero.to_numpy(float)
        cl = e.establecimiento.astype(str).to_numpy()
        c = np.ones((len(e), 1))
        z = e.assign(es=e.edad.astype(str) + "|" + e.sexo.astype(str))
        for nivel, X in (("bruto", np.column_stack([c, g])), ("edad y sexo", np.column_stack([c, g, _dummies(z, ["es"])])),
                         ("completo", np.column_stack([c, g, _dummies(z, ["es", "estudios", "nuts1"])]))):
            r = econ.ols(e[k].to_numpy(float), X, cl, e.factor.to_numpy(float))
            out.append({"indice": k, "nivel_ajuste": nivel, "brecha": r["b"][1], "ee": r["se"][1],
                        "media_espanoles": np.average(e.loc[~e.extranjero, k], weights=e.loc[~e.extranjero, "factor"]),
                        "media_extranjeros": np.average(e.loc[e.extranjero, k], weights=e.loc[e.extranjero, "factor"]),
                        "n_muestral": int(e.extranjero.sum())})
    t = pd.DataFrame(out)
    t.to_csv(O / "automatizacion_ees_2022.csv", index=False)
    for _, r in t[t.nivel_ajuste.isin(["bruto", "completo"])].iterrows():
        es_cuota = r.indice in ("oit_expuesta", "fo_alto")
        esc = 100 if es_cuota else 1
        cf.add(f"A2_AUT_EES_DIF_{r.indice.upper()}_{r.nivel_ajuste}_2022", round(esc * r.brecha, 3), "pp" if es_cuota else "índice",
               f"Asalariados (EES): diferencia extranjeros menos españoles en {INDICES[r.indice]} con 17 grupos de ocupación "
               f"({r.nivel_ajuste}; sin años de residencia; {A2})", "C4", f"{EES}; {FUENTE_IDX[r.indice]}", "2022", "España",
               "extranjeros (nacionalidad)", nivel_ajuste=r.nivel_ajuste, ic_inf=round(esc * (r.brecha - 1.96 * r.ee), 3),
               ic_sup=round(esc * (r.brecha + 1.96 * r.ee), 3))
    return t


# ── robots e IA por sector ─────────────────────────────────────────────────────────────────────────────────────────────
def sectores(cf: Cifras) -> pd.DataFrame:
    def eu(f, ind, anio):
        x = pd.read_csv(RAW_A2 / f, dtype=str)
        x = x[(x.geo == "ES") & (x.indic_is == ind) & (x.unit == "PC_ENT") & (x.TIME_PERIOD == anio)]
        return pd.to_numeric(x.set_index("nace_r2").OBS_VALUE, errors="coerce")
    rob, ia = eu("isoc_eb_p3dn2.csv.gz", "E_RBT", "2022"), eu("isoc_eb_ain2.csv.gz", "E_AI_TANY", "2025")
    a = pd.read_csv(PROC_A2 / "afiliacion_seccion.csv.gz", dtype={"prov": str})
    a = a[(a.prov == "00") & (a.anio == ULT) & (a.cnae == "CNAE-09") & a.seccion.isin(list(SECCIONES))].set_index("seccion")
    a["no_ext"] = a.total - a.extranjeros
    t = pd.DataFrame({"robots_pct_empresas_2022": {s: rob.get(s, rob.get("D_E") if s in "DE" else np.nan) for s in a.index},
                      "ia_pct_empresas_2025": {s: ia.get(s, ia.get("D_E") if s in "DE" else np.nan) for s in a.index}})
    t = t.join(a[["extranjeros", "no_ext"]])
    t["etiqueta"] = t.index.map(SECCIONES)
    t.to_csv(O / "automatizacion_sectores_robots_ia.csv")
    for col, anio, nom in (("robots_pct_empresas_2022", "2022", "ROBOTS"), ("ia_pct_empresas_2025", "2025", "IA")):
        z = t.dropna(subset=[col])
        for g, etq in (("extranjeros", "EXT"), ("no_ext", "NOEXT")):
            cf.add(f"A2_SECT_{nom}_{etq}", round(np.average(z[col], weights=z[g]), 1), "% de empresas",
                   f"Uso de {'robots industriales o de servicio' if nom == 'ROBOTS' else 'alguna tecnología de IA'} en las empresas del "
                   f"sector, media ponderada por la distribución por sección de los afiliados {'extranjeros' if etq == 'EXT' else 'no extranjeros'} "
                   f"({len(z)} secciones cubiertas por la encuesta, que cubren el {100 * z[g].sum() / t[g].sum():.0f} % de esos afiliados; {A2})",
                   "C4", f"Eurostat ({'isoc_eb_p3dn2' if nom == 'ROBOTS' else 'isoc_eb_ain2'}); {AFI}", f"{anio} (uso); {ULT} (afiliación)",
                   "España", "extranjeros" if etq == "EXT" else "no extranjeros")
    f = pd.read_csv(RAW_A2 / "ef_mp_digi.csv.gz", dtype=str)
    f = f[(f.geo == "ES") & (f.farmtype == "TOTAL") & (f.so_eur == "TOTAL") & (f.unit == "HLD")].set_index("agr_inp")
    v = pd.to_numeric(f.OBS_VALUE)
    cf.add("A2_AGRO_ROBOTICA_2023", round(100 * v["MAC_ROB"] / v["TOTAL"], 1), "% de explotaciones",
           f"Explotaciones agrarias que usan robótica (indicador MAC_ROB de la Encuesta de Estructura de las Explotaciones; {A2})", "C1",
           "Eurostat (ef_mp_digi)", "2023", "España", "todos")
    return t


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("a2_4_automatizacion", "src/m1/a2_4_automatizacion.py")
    idx, pares = tabla_indices()
    idx.to_csv(O / "automatizacion_indices_isco4.csv")
    por_cno1, por17 = agregar(pares, "cno1"), agregar(pares, "ees17")
    por_cno1.to_csv(O / "automatizacion_indices_cno1.csv")
    por17.to_csv(O / "automatizacion_indices_ees17.csv")
    cob = {k: float(idx[k].notna().mean()) for k in ("oit", "eloundou", "webb_robot", "frey_osborne")}
    pd.Series(cob, name="cobertura_isco4").to_csv(O / "automatizacion_cobertura.csv")
    epa(por_cno1, cf)
    ees_contraste(por17, cf)
    sectores(cf)
    cf.escribir()
    print("a2_4_automatizacion: hecho;", len(cf.filas), "cifras; cobertura ISCO-08 de 4 dígitos:", {k: round(v, 2) for k, v in cob.items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
