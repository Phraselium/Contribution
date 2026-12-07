"""M1-A4 · Bloque 11 (a posteriori): delincuencia (docs/ampliacion_a4.md, 11). Añadido por el autor el 07-12-2026.

Se evalúan afirmaciones con agregados oficiales; no se atribuyen rasgos a ningún grupo: las tasas son de condenas registradas por cada
1.000 residentes y su variación interna (edad, sexo, tipo de delito, provincia, año). Sin lenguaje causal; el efecto causal de la
inmigración sobre la delincuencia es NO ESTIMABLE con un diseño propio (no está en el pre-registro) y se resume la literatura.
Fuentes (familia «a4»): INE, Estadística de la Población Condenada Adulta (tablas 25645, 49050, 26024) y Menor de Edad (25721), por
nacionalidad; ECP por provincia, edad, nacionalidad y sexo (tabla 56947, ya registrada; media del 1 de enero de t y t+1); Eurostat
crim_pris_ctz (reclusos por nacionalidad) y migr_pop1ctz (población por nacionalidad).
Medidas:
- condenados adultos por 1.000 residentes de 18 y más años, por nacionalidad (española; extranjera; UE-27 sin España; resto de Europa;
  África; América; Asia), 2013-2025, en tres niveles: bruto; estandarizado por edad y sexo con la estructura de los españoles (población
  por edad simple aproximada repartiendo cada quinquenio por igual); y, como tercer nivel aproximado, además por provincia: el cociente
  extranjeros/españoles de delitos por lugar de condena con las tasas de los españoles reponderadas a la distribución provincial de los
  extranjeros, aplicado como factor al cociente estandarizado (supuesto explícito: el ajuste provincial y el de edad y sexo son
  separables). Renta o educación: NO ESTIMABLE (no hay cruce público);
- delitos por tipo (nivel 2 del Código Penal) por 1.000 residentes y su peso en cada nacionalidad (2024);
- menores condenados (14-17 años) por 1.000 residentes de esa edad, bruto y por sexo;
- reclusos por 100.000 residentes de su nacionalidad (Eurostat), España y otros países europeos;
- cotas (C2) del cociente estandarizado con dos problemas de medida: numerador con condenados no residentes (turistas, estancias
  cortas) del 10 % y del 20 % de los extranjeros, y denominador con residentes no empadronados del 10 % y del 20 %;
- serie 2013-2025 frente al peso de la población extranjera (descriptiva, C4).
Problemas que no se pueden cuantificar con datos públicos y se dicen: nacionalidad y no país de nacimiento (los nacionalizados cuentan
como españoles); condena frente a delito cometido (filtros de denuncia, detención y enjuiciamiento, con posibles sesgos en las dos
direcciones); lugar de condena frente a residencia; los delitos contra los derechos de los ciudadanos extranjeros (Título XV bis) no
son delitos por la condición de extranjero, que en España es una infracción administrativa y no entra en esta estadística.
Victimización y detenidos por nacionalidad (Ministerio del Interior): su portal estadístico es una aplicación interactiva sin descarga
tabulable directa; NO ESTIMABLE en esta ampliación.
Supresión: no se publican celdas con menos de 50 condenados.
Salidas: output/a4/delincuencia_*.csv y cifras A4_B11_*.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a4_comun as C  # noqa: E402
from a4_9_familias import slug  # noqa: E402
from comun import RAW, UMBRAL_CELDA, Cifras  # noqa: E402

A = RAW / "a4"
FUENTE = "INE, Estadística de la Población Condenada (adulta y menor) y ECP (tabla 56947)"
EDADES = {"De 18 a 20 años": (18, 20), "De 21 a 25 años": (21, 25), "De 26 a 30 años": (26, 30), "De 31 a 35 años": (31, 35),
          "De 36 a 40 años": (36, 40), "De 41 a 50 años": (41, 50), "De 51 a 60 años": (51, 60), "De 61 a 70 años": (61, 70),
          "71 y más años": (71, 200)}
NAC_COND = {"Española": "española", "País de la UE27_2020 sin España": "UE-27 sin España", "País de Europa menos UE27_2020": "resto de Europa",
            "De Africa": "África", "De América": "América", "De Asia": "Asia"}
NAC_POB = {"Española": "española", "Extranjera": "extranjera", "País de la UE27_2020 sin España": "UE-27 sin España",
           "País de Europa menos UE27_2020": "resto de Europa", "De Africa": "África", "De América del Norte": "América",
           "De Centro América y Caribe": "América", "De Sudamérica": "América", "De Asia": "Asia"}
SEXO = {"Hombres": "hombre", "Mujeres": "mujer"}


def num(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.astype(str).str.replace(".", "", regex=False).str.replace(",", ".", regex=False), errors="coerce")


def poblacion() -> pd.DataFrame:
    """Población del 1 de enero por provincia, edad simple aproximada (0-89 y 90+), nacionalidad (grupos de M1-A4) y sexo."""
    r = []
    for ch in pd.read_csv(RAW / "ine_tablas" / "grandes" / "t56947.csv", sep=";", dtype=str, chunksize=2_000_000):
        ch = ch[ch.Periodo.str.startswith("1 de enero") & ch.Sexo.isin(SEXO) & ch.Nacionalidad.isin(NAC_POB) &
                (ch["Grupo quinquenal de edad"] != "Todas las edades")]
        r.append(ch)
    p = pd.concat(r)
    p["anio"] = p.Periodo.str[-4:].astype(int)
    p["nac"] = p.Nacionalidad.map(NAC_POB)
    p["sexo"] = p.Sexo.map(SEXO)
    p["e5"] = p["Grupo quinquenal de edad"].str.extract(r"(\d+)")[0].astype(int)
    p["v"] = num(p.Total)
    p["prov"] = p.Provincias
    return p.groupby(["prov", "anio", "nac", "sexo", "e5"]).v.sum().reset_index()


def pob_grupos(p: pd.DataFrame, anio: int, grupos: dict[str, tuple[int, int]], prov="Total Nacional") -> pd.DataFrame:
    """Población media del año (1 de enero de t y t+1) en los grupos de edad de la estadística de condenados."""
    y = p[(p.prov == prov) & p.anio.isin([anio, anio + 1])]
    completos = [n for n, t in y.groupby(["nac", "anio"]).v.sum().unstack().iterrows() if (t.reindex([anio, anio + 1]) > 0).all()]
    x = y[y.nac.isin(completos)].groupby(["nac", "sexo", "e5"]).v.sum() / 2    # grupos sin población publicada en t o t+1 fuera
    filas = []
    for (nac, sexo, e5), v in x.items():
        edades = range(e5, e5 + 5) if e5 < 90 else range(90, 100)
        for e in edades:
            filas.append((nac, sexo, e, v / len(edades)))
    s = pd.DataFrame(filas, columns=["nac", "sexo", "e", "v"])
    s["grupo_edad"] = None
    for k, (lo, hi) in grupos.items():
        s.loc[s.e.between(lo, hi), "grupo_edad"] = k
    return s.dropna(subset=["grupo_edad"]).groupby(["nac", "sexo", "grupo_edad"]).v.sum()


def condenados_adultos() -> pd.DataFrame:
    t = pd.read_csv(A / "ine_t25645.csv", sep=";", dtype=str)
    t.columns = ["sexo", "nac", "edad", "anio", "v"]
    t["edad"] = t.edad.str.strip()
    t["v"], t["anio"] = num(t.v), t.anio.astype(int)
    t = t[t.sexo.isin(SEXO) & t.edad.isin(EDADES)]
    tot = t[t.nac == "Total"].set_index(["sexo", "edad", "anio"]).v
    esp = t[t.nac == "Española"].set_index(["sexo", "edad", "anio"]).v
    ext = (tot - esp).rename("v").reset_index().assign(nac="extranjera")
    g = t[t.nac.isin(NAC_COND)].assign(nac=lambda x: x.nac.map(NAC_COND))
    out = pd.concat([g, ext])
    out["sexo"] = out.sexo.map(SEXO)
    return out.groupby(["anio", "nac", "sexo", "edad"]).v.sum().reset_index()


def tasas(cond: pd.DataFrame, p: pd.DataFrame) -> pd.DataFrame:
    filas = []
    for a in sorted(cond.anio.unique()):
        if a + 1 not in set(p.anio):
            continue
        pob = pob_grupos(p, a, EDADES)
        wn = pob.loc["española"] / pob.loc["española"].sum()
        c = cond[cond.anio == a].set_index(["nac", "sexo", "edad"]).v
        for nac in sorted(set(c.index.get_level_values(0)) & set(pob.index.get_level_values(0))):
            cn, pn = c.loc[nac], pob.loc[nac]
            if cn.sum() < UMBRAL_CELDA:    # grupos que la estadística de condenados aún no distinguía (UE-27 y resto de Europa)
                continue
            r = (cn / pn.reindex(cn.index)).reindex(wn.index)
            filas.append({"anio": a, "nac": nac, "condenados": float(cn.sum()), "poblacion_18": float(pn.sum()),
                          "tasa_bruta": 1000 * cn.sum() / pn.sum(), "tasa_edad_sexo": 1000 * float((r * wn).sum()),
                          "tasa_hombres": 1000 * cn.xs("hombre").sum() / pn.xs("hombre").sum(),
                          "tasa_mujeres": 1000 * cn.xs("mujer").sum() / pn.xs("mujer").sum()})
    return pd.DataFrame(filas)


def provincias(p: pd.DataFrame, anio: int) -> tuple[pd.DataFrame, float]:
    t = pd.read_csv(A / "ine_t26024.csv", sep=";", dtype=str)
    t.columns = ["prov", "nac", "anio", "v"]
    t = t[(t.anio == str(anio)) & t.nac.isin(["Total", "Española"])].assign(v=lambda x: num(x.v))
    d = t.pivot_table(index="prov", columns="nac", values="v")
    d["extranjera"] = d.Total - d["Española"]
    adultos = p[p.anio.isin([anio, anio + 1]) & (p.e5 >= 20)].groupby(["prov", "nac"]).v.sum().unstack() / 2
    adultos = adultos.add(p[p.anio.isin([anio, anio + 1]) & (p.e5 == 15)].groupby(["prov", "nac"]).v.sum().unstack() / 2 * 0.4,
                          fill_value=0)    # 18-19 años: dos quintos del quinquenio 15-19
    d = d.join(adultos[["española", "extranjera"]].rename(columns={"española": "pob_esp", "extranjera": "pob_ext"}), how="inner")
    d = d[d.index != "Total Nacional"]
    d["tasa_esp"] = 1000 * d["Española"] / d.pob_esp
    d["tasa_ext"] = 1000 * d.extranjera / d.pob_ext
    d["cociente"] = d.tasa_ext / d.tasa_esp
    d.loc[d.extranjera < UMBRAL_CELDA, ["tasa_ext", "cociente"]] = np.nan
    w = d.pob_ext / d.pob_ext.sum()
    bruto = d.extranjera.sum() / d.pob_ext.sum() / (d["Española"].sum() / d.pob_esp.sum())
    ajustado = float((w * d.tasa_ext).sum() / (w * d.tasa_esp).sum())
    return d.reset_index(), ajustado / bruto


def tipos(p: pd.DataFrame, anio: int) -> pd.DataFrame:
    t = pd.read_csv(A / "ine_t49050.csv", sep=";", dtype=str)
    t.columns = ["n1", "n2", "n3", "n4", "nac", "anio", "v"]
    t = t[(t.anio == str(anio)) & t.n3.isna() & t.nac.isin(["Total", "Española"])].assign(v=lambda x: num(x.v))
    t["tipo"] = t.n2.fillna("Total de delitos")
    d = t.pivot_table(index="tipo", columns="nac", values="v")
    d["extranjera"] = d.Total - d["Española"]
    pob = pob_grupos(p, anio, {"18+": (18, 200)}).groupby(level=0).sum()
    d["tasa_esp"] = 1000 * d["Española"] / pob["española"]
    d["tasa_ext"] = 1000 * d.extranjera / pob["extranjera"]
    d["cociente"] = d.tasa_ext / d.tasa_esp
    d["peso_esp"] = 100 * d["Española"] / d.loc["Total de delitos", "Española"]
    d["peso_ext"] = 100 * d.extranjera / d.loc["Total de delitos", "extranjera"]
    d.loc[(d.extranjera < UMBRAL_CELDA) | (d["Española"] < UMBRAL_CELDA), ["tasa_ext", "tasa_esp", "cociente"]] = np.nan
    return d.reset_index()


def menores(p: pd.DataFrame, anio: int) -> pd.DataFrame:
    t = pd.read_csv(A / "ine_t25721.csv", sep=";", dtype=str)
    t.columns = ["sexo", "nac", "edad", "anio", "v"]
    t = t[(t.anio == str(anio)) & (t.edad == "Total") & t.nac.isin(["Total", "Española"])].assign(v=lambda x: num(x.v))
    d = t.pivot_table(index="sexo", columns="nac", values="v")
    d["extranjera"] = d.Total - d["Española"]
    pob = pob_grupos(p, anio, {"14-17": (14, 17)})
    filas = []
    for s in ("Total", "Hombres", "Mujeres"):
        pe = pob.xs("española").sum() if s == "Total" else pob.loc[("española", SEXO[s])].sum()
        px = pob.xs("extranjera").sum() if s == "Total" else pob.loc[("extranjera", SEXO[s])].sum()
        filas.append({"sexo": s, "tasa_esp": 1000 * d.loc[s, "Española"] / pe, "tasa_ext": 1000 * d.loc[s, "extranjera"] / px,
                      "n_ext": d.loc[s, "extranjera"]})
    m = pd.DataFrame(filas)
    m["cociente"] = m.tasa_ext / m.tasa_esp
    # nivel «sexo»: tasas por sexo de los extranjeros con la estructura por sexo de los españoles
    we = pob.xs("española").groupby(level=0).sum()
    we = we / we.sum()
    r = m.set_index("sexo")
    est_ext = we["hombre"] * r.loc["Hombres", "tasa_ext"] + we["mujer"] * r.loc["Mujeres", "tasa_ext"]
    m["cociente_sexo"] = est_ext / r.loc["Total", "tasa_esp"]
    return m


def prisiones() -> pd.DataFrame:
    pr = pd.read_csv(A / "crim_pris_ctz.csv.gz")
    pr = pr[(pr.unit == "NR") & pr.citizen.isin(["FOR", "NAT"])].pivot_table(index=["geo", "TIME_PERIOD"], columns="citizen",
                                                                             values="OBS_VALUE")
    po = pd.read_csv(RAW / "eurostat" / "migr_pop1ctz.csv.gz", low_memory=False)
    po = po[(po.age == "TOTAL") & (po.sex == "T") & (po.unit == "NR") & po.citizen.isin(["TOTAL", "NAT"])]
    po = po.pivot_table(index=["geo", "TIME_PERIOD"], columns="citizen", values="OBS_VALUE")
    po = pd.DataFrame({"NAT_pob": po.NAT, "FOR_pob": po.TOTAL - po.NAT})    # migr_pop1ctz no publica el agregado FOR
    d = pr.join(po, how="inner").dropna()
    d = d[(d.FOR_pob > 0) & (d.NAT_pob > 0) & (d.FOR >= UMBRAL_CELDA)]
    d["tasa_nac"] = 1e5 * d.NAT / d.NAT_pob
    d["tasa_ext"] = 1e5 * d.FOR / d.FOR_pob
    d["cociente"] = d.tasa_ext / d.tasa_nac
    d["peso_ext_reclusos"] = 100 * d.FOR / (d.FOR + d.NAT)
    d["peso_ext_poblacion"] = 100 * d.FOR_pob / (d.FOR_pob + d.NAT_pob)
    return d.reset_index()


def main() -> int:
    C.O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("a4_11_delincuencia", "src/m1/a4_11_delincuencia.py")
    p = poblacion()
    cond = condenados_adultos()
    t = tasas(cond, p)
    t.to_csv(C.O / "delincuencia_tasas_adultos.csv", index=False, float_format="%.4f")
    ult = int(t.anio.max())
    prov, fac_prov = provincias(p, ult)
    prov.to_csv(C.O / "delincuencia_provincias.csv", index=False, float_format="%.4f")
    tp = tipos(p, ult)
    tp.to_csv(C.O / "delincuencia_tipos.csv", index=False, float_format="%.4f")
    me = menores(p, ult)
    me.to_csv(C.O / "delincuencia_menores.csv", index=False, float_format="%.4f")
    pr = prisiones()
    pr.to_csv(C.O / "delincuencia_prisiones_europa.csv", index=False, float_format="%.4f")
    x = t[t.anio == ult].set_index("nac")
    esp = x.loc["española"]
    for nac, r in x.iterrows():
        if r.condenados < UMBRAL_CELDA:
            continue
        k = slug(nac)
        cf.add(f"A4_B11_TASA_BRUTA_{k}_{ult}", round(r.tasa_bruta, 2), "condenados por 1.000 residentes de 18 y más",
               f"Personas condenadas (adultos) por 1.000 residentes de 18 y más años de nacionalidad {nac}, {ult}, bruto ({C.A4})", "C1",
               FUENTE, str(ult), "España", f"nacionalidad {nac}")
        cf.add(f"A4_B11_TASA_EST_{k}_{ult}", round(r.tasa_edad_sexo, 2), "condenados por 1.000 residentes de 18 y más",
               f"Personas condenadas por 1.000 residentes de nacionalidad {nac}, {ult}, con la estructura por edad y sexo de los españoles "
               f"(población por edad simple aproximada) ({C.A4})", "C4", FUENTE, str(ult), "España", f"nacionalidad {nac}",
               nivel_ajuste="edad y sexo")
        if nac != "española":
            cf.add(f"A4_B11_COCIENTE_BRUTO_{k}_{ult}", round(r.tasa_bruta / esp.tasa_bruta, 2), "razón",
                   f"Cociente entre la tasa de condenados de nacionalidad {nac} y la de nacionalidad española, {ult}, bruto ({C.A4})", "C1",
                   FUENTE, str(ult), "España", f"nacionalidad {nac}")
            cf.add(f"A4_B11_COCIENTE_EST_{k}_{ult}", round(r.tasa_edad_sexo / esp.tasa_edad_sexo, 2), "razón",
                   f"Cociente entre la tasa de condenados de nacionalidad {nac} y la de nacionalidad española a igual edad y sexo, {ult} "
                   f"({C.A4})", "C4", FUENTE, str(ult), "España", f"nacionalidad {nac}", nivel_ajuste="edad y sexo")
    ce = x.loc["extranjera"].tasa_edad_sexo / esp.tasa_edad_sexo
    cf.add(f"A4_B11_COCIENTE_COMPLETO_EXTRANJERA_{ult}", round(ce * fac_prov, 2), "razón",
           f"Cociente extranjeros/españoles a igual edad y sexo y, aproximadamente, provincia (factor provincial de los delitos por lugar de "
           f"condena = {fac_prov:.2f}, supuesto de separabilidad; renta y educación no estimables) ({C.A4})", "C4", FUENTE, str(ult), "España",
           "nacionalidad extranjera", nivel_ajuste="edad, sexo y provincia")
    cot = []
    for nr in (0.0, 0.1, 0.2):
        for dn in (0.0, 0.1, 0.2):
            cot.append({"no_residentes": nr, "no_empadronados": dn, "cociente": ce * (1 - nr) / (1 + dn)})
    cot = pd.DataFrame(cot)
    cot.to_csv(C.O / "delincuencia_cotas.csv", index=False, float_format="%.4f")
    cf.add(f"A4_B11_COCIENTE_EST_COTAS_{ult}", round(ce, 2), "razón", "Cociente extranjeros/españoles a igual edad y sexo e intervalo con "
           "dos supuestos de medida: 0-20 % de condenados extranjeros no residentes y 0-20 % de residentes extranjeros no empadronados "
           f"({C.A4})", "C2", FUENTE, str(ult), "España", "nacionalidad extranjera", nivel_ajuste="edad y sexo",
           ic_inf=round(cot.cociente.min(), 2), ic_sup=round(cot.cociente.max(), 2))
    pv = prov.cociente.dropna()
    cf.add(f"A4_B11_COCIENTE_PROV_MEDIANA_{ult}", round(float(pv.median()), 2), "razón", "Cociente extranjeros/españoles de delitos "
           f"condenados por 1.000 residentes de 18 y más, por provincia de condena: mediana (intervalo: percentiles 10 y 90 de {len(pv)} "
           f"provincias), bruto ({C.A4})", "C4", "INE, Población Condenada Adulta (tabla 26024) y ECP", str(ult), "provincias",
           "nacionalidad extranjera", ic_inf=round(float(pv.quantile(0.1)), 2), ic_sup=round(float(pv.quantile(0.9)), 2))
    for _, r in t[t.nac.isin(["española", "extranjera"]) & t.anio.isin([t.anio.min(), ult])].iterrows():
        k = slug(r.nac)
        cf.add(f"A4_B11_SERIE_TASA_EST_{k}_{r.anio}", round(r.tasa_edad_sexo, 2), "condenados por 1.000 residentes de 18 y más",
               f"Personas condenadas por 1.000 residentes de nacionalidad {r.nac}, {r.anio}, a igual edad y sexo ({C.A4})", "C4", FUENTE,
               str(r.anio), "España", f"nacionalidad {r.nac}", nivel_ajuste="edad y sexo")
    ce = t[t.nac.isin(["española", "extranjera"])].pivot_table(index="anio", columns="nac", values="tasa_edad_sexo")
    for a in (int(t.anio.min()), ult):
        cf.add(f"A4_B11_SERIE_COCIENTE_EST_{a}", round(float(ce.extranjera[a] / ce["española"][a]), 2), "cociente",
               f"Cociente extranjeros/españoles de personas condenadas por 1.000 residentes de 18 y más, {a}, a igual edad y sexo "
               f"(mínimo y máximo de 2013-{ult} en el intervalo) ({C.A4})", "C4", FUENTE, str(a), "España", "nacionalidad extranjera",
               nivel_ajuste="edad y sexo", ic_inf=round(float((ce.extranjera / ce["española"]).min()), 2),
               ic_sup=round(float((ce.extranjera / ce["española"]).max()), 2))
    pe = t[t.nac.isin(["española", "extranjera"])].pivot_table(index="anio", columns="nac", values="poblacion_18")
    peso = 100 * pe.extranjera / (pe.extranjera + pe["española"])
    tot = t[t.nac.isin(["española", "extranjera"])].groupby("anio").apply(lambda z: 1000 * z.condenados.sum() / z.poblacion_18.sum(),
                                                                         include_groups=False)
    for a in (int(t.anio.min()), ult):
        cf.add(f"A4_B11_PESO_EXT_ADULTOS_{a}", round(float(peso[a]), 1), "% de los residentes de 18 y más",
               f"Peso de la nacionalidad extranjera entre los residentes de 18 y más años, {a} ({C.A4})", "C1", "ECP (INE, tabla 56947)", str(a),
               "España", "nacionalidad extranjera")
        cf.add(f"A4_B11_TASA_TOTAL_{a}", round(float(tot[a]), 2), "condenados por 1.000 residentes de 18 y más",
               f"Personas condenadas (adultos) por 1.000 residentes de 18 y más años, todas las nacionalidades, {a} ({C.A4})", "C1", FUENTE,
               str(a), "España")
    cf.add("A4_B11_CORR_PESO_TASA_TOTAL", round(float(np.corrcoef(peso.loc[tot.index], tot)[0, 1]), 2), "correlación",
           f"Correlación entre años ({int(t.anio.min())}-{ult}) del peso de la nacionalidad extranjera entre los adultos y la tasa total de "
           f"condenados; serie corta y con tendencias comunes: descriptiva, no causal ({C.A4})", "C4", FUENTE,
           f"{int(t.anio.min())}-{ult}", "España")
    for _, r in tp.dropna(subset=["cociente"]).iterrows():
        k = r.tipo.split(" ")[0] if r.tipo[0].isdigit() or r.tipo[0] == "R" else "TOTAL"
        cf.add(f"A4_B11_TIPO_{k}_COCIENTE_{ult}", round(r.cociente, 2), "razón",
               f"Cociente extranjeros/españoles de delitos condenados por 1.000 residentes de 18 y más, tipo «{r.tipo}», {ult}, bruto (peso en "
               f"los delitos de los españoles {r.peso_esp:.1f} %, de los extranjeros {r.peso_ext:.1f} %) ({C.A4})", "C1",
               "INE, Población Condenada Adulta (tabla 49050) y ECP", str(ult), "España", "nacionalidad extranjera")
    mt = me.set_index("sexo")
    cf.add(f"A4_B11_MENORES_COCIENTE_BRUTO_{ult}", round(mt.loc["Total", "cociente"], 2), "razón",
           f"Cociente extranjeros/españoles de menores condenados (14-17 años) por 1.000 residentes de esa edad, {ult}, bruto ({C.A4})", "C1",
           "INE, Población Condenada Menor de Edad (tabla 25721) y ECP", str(ult), "España", "nacionalidad extranjera")
    cf.add(f"A4_B11_MENORES_COCIENTE_SEXO_{ult}", round(mt.loc["Total", "cociente_sexo"], 2), "razón",
           f"Cociente extranjeros/españoles de menores condenados con la estructura por sexo de los españoles, {ult} ({C.A4})", "C4",
           "INE, Población Condenada Menor de Edad (tabla 25721) y ECP", str(ult), "España", "nacionalidad extranjera", nivel_ajuste="sexo")
    ap = int(pr[pr.geo == "ES"].TIME_PERIOD.max())
    es = pr[(pr.geo == "ES") & (pr.TIME_PERIOD == ap)].iloc[0]
    otros = pr[(pr.TIME_PERIOD == ap) & (pr.geo != "ES") & (pr.FOR >= UMBRAL_CELDA)]
    cf.add(f"A4_B11_PRISION_COCIENTE_ES_{ap}", round(es.cociente, 2), "razón",
           f"Reclusos extranjeros por 100.000 residentes extranjeros entre reclusos españoles por 100.000 españoles, España, {ap} (los "
           f"reclusos incluyen preventivos y no residentes); mediana de {len(otros)} países europeos con dato: {otros.cociente.median():.2f} "
           f"(intervalo: percentiles 25 y 75) ({C.A4})", "C1", "Eurostat (crim_pris_ctz y migr_pop1ctz)", str(ap), "España y Europa",
           "nacionalidad extranjera", ic_inf=round(float(otros.cociente.quantile(0.25)), 2), ic_sup=round(float(otros.cociente.quantile(0.75)), 2))
    cf.add(f"A4_B11_PRISION_PESO_EXT_ES_{ap}", round(es.peso_ext_reclusos, 1), "% de los reclusos",
           f"Peso de los extranjeros entre los reclusos, España, {ap} (su peso en la población: {es.peso_ext_poblacion:.1f} %) ({C.A4})", "C1",
           "Eurostat (crim_pris_ctz y migr_pop1ctz)", str(ap), "España", "nacionalidad extranjera")
    cf.escribir()
    pd.set_option("display.width", 250)
    print(t[t.anio.isin([2013, 2019, ult])].round(2).to_string())
    print("factor provincial", round(fac_prov, 3))
    print(tp[["tipo", "tasa_esp", "tasa_ext", "cociente", "peso_esp", "peso_ext"]].round(2).to_string())
    print(me.round(2).to_string())
    print(pr[pr.TIME_PERIOD == ap][["geo", "cociente", "peso_ext_reclusos", "peso_ext_poblacion"]].round(2).sort_values("cociente").to_string())
    print(cot.round(2).to_string())
    print(peso.round(1).to_dict(), tot.round(2).to_dict())
    return 0


if __name__ == "__main__":
    sys.exit(main())
