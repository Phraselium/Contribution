"""M1-A4 · Bloque 9 (a posteriori): familias y fecundidad (docs/ampliacion_a4.md, 9).

(a) Indicador coyuntural de fecundidad (ICF) por país de nacimiento de la madre (España / extranjero), 2009-2024 (C1): nacimientos
por edad simple de la madre (MNP, tabla 77169) agrupados en quinquenios 15-49 (menos de 15 con 15-19; 50 y más con 45-49) sobre las
mujeres de la ECP (tabla 56937, media del 1 de enero de t y t+1), ICF = 5 Σ tasas. Se contrasta con el ICF del INE por nacionalidad
(tabla 1407), que es otra definición (los nacionalizados cuentan como españolas).
(b) ICF por grupo de nacimiento de la madre (C4, estandarización indirecta): nacimientos del grupo (MNP, tabla 58930, sin edad) sobre
los esperados con las tasas por edad del conjunto de nacidas fuera aplicadas a las mujeres del grupo (ECP), por el ICF de las nacidas
fuera. Grupos comunes a las dos tablas (más gruesos que los de M1, se dice): Europa sin España; Marruecos; resto de África; América
salvo Estados Unidos (Canadá queda dentro en el MNP y fuera en la ECP: diferencia despreciable); Asia.
(c) Nacimientos con el otro progenitor nacido en España, por país de nacimiento de la madre (C1; MNP 77169).
(d) EPA 2025 (cuatro trimestres; viviendas como conglomerados; pesos /4): hijos de 0-4 años que conviven con su madre (NMADRE) por mujer
de 15-49 años, método de hijos propios, como índice comparable de fecundidad reciente (suma de las razones por quinquenio de la madre ≈
ICF de los cinco años anteriores, C4). Por grupo de M1 y, para las nacidas fuera, por años de residencia (convergencia). Tres
niveles (MCO ponderado): bruto; edad de la madre (quinquenios); además estudios y provincia. Sesgos que se dicen: no cuenta a los
hijos que no conviven con la madre (en el país de origen, sobre todo entre las llegadas recientes, lo que baja su índice) ni a los
fallecidos; los años de residencia son los de la madre en la EPA (ANORE1).
(e) Hogares (EPA 2025, C1 bruto y C4 ajustado): tamaño medio del hogar en que vive cada persona y parejas mixtas (cónyuge o pareja
conviviente, NCONY, nacido en el otro lado España/fuera) por grupo de M1.
Reagrupación familiar: el anuario del Observatorio Permanente de la Inmigración no ofrece una serie tabulable descargable sin teclear
cifras de PDF en esta ampliación; NO ESTIMABLE aquí (se dice). Fecundidad de la segunda generación: NO ESTIMABLE con el MNP (no trae el
origen de los abuelos).
Salidas: output/a4/fecundidad_*.csv, hogares_epa.csv y cifras A4_B9_*.
"""
from __future__ import annotations

import io
import re
import unicodedata
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a4_comun as C  # noqa: E402
import econ  # noqa: E402
import f2_epa  # noqa: E402
from comun import RAW, UMBRAL_CELDA, Cifras  # noqa: E402

A = RAW / "a4"
QUINQ = [15, 20, 25, 30, 35, 40, 45]
MNP = "MNP (INE, tablas 77169 y 58930) y ECP (INE, tabla 56937)"


def slug(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "_", s.upper()).strip("_")


def num(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.str.replace(".", "", regex=False).str.replace(",", ".", regex=False), errors="coerce")


def ecp_mujeres() -> pd.DataFrame:
    t = pd.read_csv(RAW / "ine_tablas" / "t56937.csv", sep=";", dtype=str)
    t = t[(t.Sexo == "Mujeres") & t.Periodo.str.startswith("1 de enero de")]
    t["anio"] = t.Periodo.str[-4:].astype(int)
    t["e5"] = t["Grupo quinquenal de edad"].str.extract(r"(\d+)")[0].astype(float)
    t = t[t.e5.between(15, 45)]
    t["v"] = num(t.Total)
    return t.rename(columns={t.columns[0]: "pais"})[["pais", "anio", "e5", "v"]]


def icf_espana_extranjero(muj: pd.DataFrame) -> pd.DataFrame:
    filas = []
    for ch in pd.read_csv(A / "grandes" / "ine_t77169.csv", sep=";", dtype=str, chunksize=500_000):
        ch.columns = ["ambito", "madre", "edad", "edad_otro", "otro", "periodo", "total"]
        filas.append(ch[(ch.ambito == "Total Nacional") & (ch.edad_otro == "Todas las edades") & (ch.edad != "Todas las edades")])
    b = pd.concat(filas)
    b["n"] = num(b.total)
    b["anio"] = b.periodo.astype(int)
    e = b.edad.str.extract(r"(\d+)")[0].astype(float).fillna(15)
    b["e5"] = (e.clip(15, 49) // 5 * 5)
    nac = b[b.otro == "Total"].groupby(["madre", "anio", "e5"]).n.sum()
    mix = b[b.edad_otro == "Todas las edades"].groupby(["madre", "anio", "otro"]).n.sum().unstack()
    m = muj[muj.pais.isin(["Total", "España", "Extranjero"])].pivot_table(index=["pais", "e5"], columns="anio", values="v")
    out = []
    for g in ("España", "Extranjero", "Total"):
        for a in sorted(set(nac.loc[g].index.get_level_values(0))):
            if a + 1 not in m.columns:
                continue
            w = (m.loc[g][a] + m.loc[g][a + 1]) / 2
            tasas = nac.loc[(g, a)] / w.reindex(nac.loc[(g, a)].index)
            out.append({"madre": g, "anio": a, "icf": 5 * float(tasas.sum()), **{f"tasa_{int(k)}": v for k, v in tasas.items()},
                        "pct_otro_espana": 100 * mix.loc[(g, a), "España"] / mix.loc[(g, a), "Total"] if (g, a) in mix.index else np.nan,
                        "pct_otro_extranjero": 100 * mix.loc[(g, a), "Extranjero"] / mix.loc[(g, a), "Total"] if (g, a) in mix.index else np.nan})
    return pd.DataFrame(out)


GRUPOS_ECP = {"Europa sin España": ["Extranjero", "-África", "-América del Norte", "-Centro América y Caribe", "-Sudamérica", "-Asia",
                                    "-Oceanía"],   # por diferencia: la ECP no trae UE27_2020 antes de 2021
              "Marruecos": ["Marruecos"],
              "Resto de África": ["África", "-Marruecos"], "América salvo EE. UU.": ["América del Norte", "Centro América y Caribe",
                                                                                   "Sudamérica", "-Estados Unidos de América", "-Canadá"],
              "Asia": ["Asia"]}
GRUPOS_MNP = {"Europa sin España": ["Europa (sin España)"], "Marruecos": ["Marruecos"], "Resto de África": ["Resto de Africa"],
              "América salvo EE. UU.": ["América", "-Estados Unidos de América"], "Asia": ["Asia"]}


def combinar(tabla: pd.DataFrame, col: str, reglas: list[str]) -> pd.DataFrame:
    s = None
    for r in reglas:
        x = tabla[tabla[col] == r.lstrip("-")].drop(columns=col).set_index([c for c in tabla.columns if c not in (col, "v")]).v
        s = (x if r[0] != "-" else -x) if s is None else s.add(x if r[0] != "-" else -x, fill_value=0)
    return s


def icf_grupos(muj: pd.DataFrame, ext: pd.DataFrame) -> pd.DataFrame:
    t = pd.read_csv(A / "ine_t58930.csv", sep=";", dtype=str)
    t.columns = ["ambito", "pais", "anio", "total"]
    t = t[t.ambito == "Total Nacional"].assign(anio=lambda x: x.anio.astype(int), v=lambda x: num(x.total))[["pais", "anio", "v"]]
    out = []
    for g in GRUPOS_ECP:
        nac = combinar(t, "pais", GRUPOS_MNP[g])
        w = combinar(muj, "pais", GRUPOS_ECP[g]).unstack("anio")
        for a in nac.index:
            if a + 1 not in w.columns or a not in set(ext.anio):
                continue
            r = ext[(ext.madre == "Extranjero") & (ext.anio == a)].iloc[0]
            mujeres = (w[a] + w[a + 1]) / 2
            esperados = sum(mujeres.loc[k] * r[f"tasa_{k}"] for k in QUINQ)
            out.append({"grupo": g, "anio": a, "nacimientos": nac.loc[a], "esperados": esperados, "icf": r.icf * nac.loc[a] / esperados})
    return pd.DataFrame(out)


def epa(anio: int = 2025) -> pd.DataFrame:
    cols = ["NVIVI", "NPERS", "EDAD1", "SEXO1", "NCONY", "NMADRE", "PROV", "REGNA1", "ANORE1", "NFORMA", "FACTOREL"]
    filas = []
    for t in "1234":
        with zipfile.ZipFile(RAW / "epa" / "grandes" / f"datos_{t}t{anio % 100:02d}.zip") as z:
            n = [x for x in z.namelist() if re.match(r"(?i)^csv/.*\.(csv|txt|tab)$", x)][0]
            d = pd.read_csv(io.BytesIO(z.read(n)), sep="\t", dtype=str, usecols=lambda c: c in cols, keep_default_na=False)
        d = d.apply(lambda s: s.str.strip())
        d["trim"] = t
        filas.append(d)
    d = pd.concat(filas, ignore_index=True)
    d["edad"] = pd.to_numeric(d.EDAD1, errors="coerce")
    d["w"] = pd.to_numeric(d.FACTOREL, errors="coerce") / 4
    d["viv"] = d.trim + "_" + d.NVIVI
    d["grupo"] = np.where(d.REGNA1 == "", "España", d.REGNA1.map(f2_epa.REG).fillna("Resto"))
    d["fuera"] = d.grupo != "España"
    d["resid"] = f2_epa.resid(pd.to_numeric(d.ANORE1, errors="coerce"), ~d.fuera)
    d["educ"] = f2_epa.educ(d.NFORMA).fillna("nd")
    return d


def hijos_propios(d: pd.DataFrame) -> pd.DataFrame:
    hijos = d[(d.edad == 0) & ~d.NMADRE.isin(["", "00"])].groupby(["viv", "NMADRE"]).size()
    m = d[(d.SEXO1 == "6") & d.edad.between(15, 45)].copy()
    m["hijos04"] = pd.Series(list(zip(m.viv, m.NPERS))).map(hijos).fillna(0).to_numpy()
    m["clase"] = np.where(m.fuera, "nacidas fuera · " + m.resid, "nacidas en España")
    return m


def tres_niveles(m: pd.DataFrame, clases: list[str], ref: str) -> pd.DataFrame:
    x = m[m.clase.isin([ref] + clases)]
    G = np.column_stack([(x.clase == k).astype(float) for k in clases])
    dm = {k: pd.get_dummies(x[k].astype(str), drop_first=True).to_numpy(float) for k in ("edad", "educ", "PROV")}
    c = np.ones((len(x), 1))
    out = []
    for nivel, X in (("bruto", np.hstack([c, G])), ("edad", np.hstack([c, G, dm["edad"]])),
                     ("completo", np.hstack([c, G, dm["edad"], dm["educ"], dm["PROV"]]))):
        r = econ.ols(x.hijos04.to_numpy(float), X, x.viv.to_numpy(), x.w.to_numpy(float))
        for i, k in enumerate(clases):
            n = int((x.clase == k).sum())
            out.append({"clase": k, "nivel_ajuste": nivel, "dif_por_mujer": r["b"][1 + i] if n >= UMBRAL_CELDA else np.nan,
                        "ee": r["se"][1 + i], "n": n})
    return pd.DataFrame(out)


def indice_hijos_propios(m: pd.DataFrame, por: str) -> pd.DataFrame:
    g = m.groupby([por, "edad"]).apply(lambda x: pd.Series({"r": np.average(x.hijos04, weights=x.w), "n": len(x)}), include_groups=False)
    out = g.groupby(level=0).agg(indice=("r", "sum"), n=("n", "sum"), n_min=("n", "min")).reset_index()
    out.loc[out.n_min < UMBRAL_CELDA, "indice"] = np.nan
    return out


def main() -> int:
    C.O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("a4_9_familias", "src/m1/a4_9_familias.py")
    muj = ecp_mujeres()
    ext = icf_espana_extranjero(muj)
    ext.to_csv(C.O / "fecundidad_icf_espana_extranjero.csv", index=False, float_format="%.5f")
    gr = icf_grupos(muj, ext)
    gr.to_csv(C.O / "fecundidad_icf_grupos.csv", index=False, float_format="%.4f")
    ine = pd.read_csv(A / "ine_t1407.csv", sep=";", dtype=str)
    ine.columns = ["ambito", "nac", "orden", "anio", "v"]
    ine = ine[(ine.ambito == "Total Nacional") & (ine.orden == "Todos")].assign(v=lambda x: num(x.v), anio=lambda x: x.anio.astype(int))
    ine = ine.pivot_table(index="anio", columns="nac", values="v")
    ultimo = int(ext.anio.max())
    for g, k in (("España", "ESPANA"), ("Extranjero", "EXTRANJERO"), ("Total", "TOTAL")):
        for a in (2009, ultimo):
            r = ext[(ext.madre == g) & (ext.anio == a)].iloc[0]
            cf.add(f"A4_B9_ICF_{k}_{a}", round(r.icf, 2), "hijos por mujer", f"Indicador coyuntural de fecundidad de las madres nacidas "
                   f"{'en España' if g == 'España' else 'fuera de España' if g == 'Extranjero' else 'en cualquier país'}, {a} (MNP y ECP; "
                   f"el INE por nacionalidad da {ine.loc[a].get('Española' if g == 'España' else 'Extranjera' if g == 'Extranjero' else 'Ambas nacionalidades', np.nan):.2f}) "
                   f"({C.A4})", "C1", MNP, str(a), "España", "nacidas en España" if g == "España" else "nacidas fuera" if g == "Extranjero" else "todos")
            if g != "Total":
                cf.add(f"A4_B9_OTRO_ESPANA_{k}_{a}", round(r.pct_otro_espana, 1), "% de los nacimientos",
                       f"Nacimientos con el otro progenitor nacido en España, madres nacidas {'en España' if g == 'España' else 'fuera'}, {a} "
                       f"({C.A4})", "C1", "MNP (INE, tabla 77169)", str(a), "España", "nacidas en España" if g == "España" else "nacidas fuera")
    for _, r in gr[gr.anio == gr.anio.max()].iterrows():
        cf.add(f"A4_B9_ICF_GRUPO_{slug(r.grupo)}", round(r.icf, 2), "hijos por mujer",
               f"Indicador coyuntural de fecundidad aproximado de las madres nacidas en {r.grupo}, {r.anio} (estandarización indirecta con "
               f"las tasas por edad de las nacidas fuera) ({C.A4})", "C4", MNP, str(r.anio), "España", r.grupo)
    d = epa(2025)
    m = hijos_propios(d)
    idx_g = indice_hijos_propios(m.assign(g=np.where(m.fuera, m.grupo, "España")), "g")
    idx_r = indice_hijos_propios(m, "clase")
    idx = pd.concat([idx_g.rename(columns={"g": "clase"}), idx_r])
    idx.to_csv(C.O / "fecundidad_hijos_propios_epa.csv", index=False, float_format="%.4f")
    clases = [k for k in sorted(m.clase.unique()) if k.startswith("nacidas fuera") and "no consta" not in k]
    tn = tres_niveles(m, clases, "nacidas en España")
    tn.to_csv(C.O / "fecundidad_hijos_propios_tres_niveles.csv", index=False, float_format="%.5f")
    for _, r in idx.dropna(subset=["indice"]).iterrows():
        k = re.sub(r"[^A-Za-z0-9]", "_", r.clase.upper().replace("·", "")).strip("_")
        k = re.sub(r"_+", "_", k)
        cf.add(f"A4_B9_HIJOS_PROPIOS_{k}", round(r.indice, 2), "índice (≈ hijos por mujer)", f"Índice de hijos propios (suma por quinquenio "
               f"de edad de la madre de los hijos de 0-4 años que conviven con ella por mujer de 15-49), {r.clase}, EPA 2025 (no cuenta a los "
               f"hijos que no conviven con la madre) ({C.A4})", "C4", "EPA 2025 (INE, microdatos)", "2025", "España", r.clase)
    nid = {"bruto": "BRUTO", "edad": "EDAD", "completo": "COMPLETO"}
    for _, r in tn.dropna(subset=["dif_por_mujer"]).iterrows():
        k = re.sub(r"[^0-9A-Za-z]+", "_", r.clase.split("· ")[-1]).strip("_")
        cf.add(f"A4_B9_HIJOS04_DIF_RESID_{k}_{nid[r.nivel_ajuste]}", round(r.dif_por_mujer, 3), "hijos de 0-4 por mujer",
               f"Hijos de 0-4 años convivientes por mujer de 15-49, nacidas fuera con {r.clase.split('· ')[-1]} años de residencia menos "
               f"nacidas en España, {r.nivel_ajuste} (n = {r.n}; IC 95 % por vivienda) ({C.A4})", "C1" if r.nivel_ajuste == "bruto" else "C4",
               "EPA 2025 (INE, microdatos)", "2025", "España", "nacidas fuera", nivel_ajuste=r.nivel_ajuste,
               ic_inf=round(r.dif_por_mujer - 1.96 * r.ee, 3), ic_sup=round(r.dif_por_mujer + 1.96 * r.ee, 3))
    # hogares
    tam = d.groupby("viv").size()
    d["tam_hogar"] = d.viv.map(tam)
    cony = d[~d.NCONY.isin(["", "00"])].copy()
    lado = pd.Series(cony.fuera.to_numpy(), index=list(zip(cony.viv, cony.NPERS)))
    cony["mixta"] = (pd.Series(list(zip(cony.viv, cony.NCONY))).map(lado).to_numpy() != cony.fuera.to_numpy()).astype(float)
    h = []
    for g in ["España"] + sorted(set(d.grupo) - {"España"}):
        x, y = d[d.grupo == g], cony[cony.grupo == g]
        h.append({"grupo": g, "tam_hogar": np.average(x.tam_hogar, weights=x.w), "n": len(x),
                  "pct_pareja_mixta": 100 * np.average(y.mixta, weights=y.w) if len(y) >= UMBRAL_CELDA else np.nan, "n_parejas": len(y)})
    h = pd.DataFrame(h)
    h.to_csv(C.O / "hogares_epa.csv", index=False, float_format="%.3f")
    for _, r in h.iterrows():
        gk = slug(r.grupo)
        cf.add(f"A4_B9_TAM_HOGAR_{gk}", round(r.tam_hogar, 2), "personas", f"Tamaño medio del hogar en que viven las personas nacidas en "
               f"{r.grupo} (EPA 2025, todas las edades) ({C.A4})", "C1", "EPA 2025 (INE, microdatos)", "2025", "España", r.grupo)
        if pd.notna(r.pct_pareja_mixta):
            cf.add(f"A4_B9_PAREJA_MIXTA_{gk}", round(r.pct_pareja_mixta, 1), "% de quienes conviven en pareja",
                   f"Personas nacidas en {r.grupo} que conviven en pareja con alguien nacido {'fuera' if r.grupo == 'España' else 'en España'} "
                   f"(n = {r.n_parejas}) ({C.A4})", "C1", "EPA 2025 (INE, microdatos)", "2025", "España", r.grupo)
    cf.escribir()
    print(ext[["madre", "anio", "icf", "pct_otro_espana"]].pivot_table(index="anio", columns="madre", values="icf").round(2).to_string())
    print(ine.round(2).tail(4).to_string())
    print(gr.round(2).to_string())
    print(idx.round(2).to_string())
    print(tn.round(3).to_string())
    print(h.round(2).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
