"""M1 · Ronda 6 (a posteriori, decisión del autor D23): correcciones de mensaje de la contabilidad fiscal. Sin red; SEED=20261019.

R6-M1  Dos estimandos «a igual edad y sexo» con signos opuestos. Parte I: estandarización directa (estructura de los nacidos en España,
       tramos de 5 años y sexo). Parte IV (A4.6): MCO con efectos fijos de edad × sexo, que pondera cada celda por W_c·p_c·(1 − p_c)
       (p_c = peso del grupo en la celda), es decir, sobre todo las edades donde conviven los dos grupos. Se calculan las dos, más una
       tercera (estructura del propio grupo), en el principal y en las 64 combinaciones, con una fila de cuadre.
R6-M2  Signo condicionado a la convención de bienes públicos: recuento por convención (medio; marginal cero para los nacidos fuera,
       favorable; congestión de los servicios congestionables con coste marginal doble para los nacidos fuera, su simétrica
       desfavorable), con los intervalos de muestreo de A4.3 y de r6_2_bootstrap_congestion.py.
R6-M3  Valor fiscal futuro de un nativo de 50 años (lleva dentro las pensiones de cotizaciones pasadas no contadas).
R6-M4  Recuento de los 8 escenarios de infradeclaración con dos correcciones: (i) la ECV toma la renta de registros de la AEAT y la
       Seguridad Social desde 2013 (metodología del INE), así que la infradeclaración de renta gravada (escenarios 2 y 3) y, en menor
       medida, la de prestaciones registradas (6 y 7) son poco plausibles; se cuentan aparte los escenarios plausibles; (ii) el
       escenario de remesas (8) se aplica solo con tasa uniforme de indirectos (con las razones IVA/renta de la EPF, que ya son menores
       para los nacidos fuera, restar las remesas las contaría dos veces).
R6-M13 Variantes de sensibilidad: (a) hijos de parejas mixtas asignados por mitades (como en las dinastías); (b) cota de pensiones
       pagadas por otro Estado también para los nacidos fuera de la UE (británicos, suizos y otros); (c) sanidad con las razones de uso
       de la EESE 2020 en lugar de la ENSE 2017.
Salidas: output/r6/*.csv y cifras R6_*.
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import econ  # noqa: E402
import f4_fiscal as F  # noqa: E402
from comun import OUT, Cifras  # noqa: E402

O = OUT / "r6"
R6 = "a posteriori (ronda 6)"
FUENTE = "ECV 2025, EPF, ENSE (INE) y cuentas de las AAPP (Eurostat)"
SUP = ["calibrar", "sanidad", "bienes", "educ_hijos", "indirectos", "capital"]
COMB = list(itertools.product([True, False], ["edad_sexo", "observado"], ["medio", "marginal"], ["hijo", "padres"], ["epf", "uniforme"],
                              ["rentas", "persona"]))
FUERA = ["Resto UE", "Resto del mundo"]


def gid(g: str) -> str:
    return g.replace(" ", "_")


# ── R6-M1 ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def tres_estimandos(c: pd.DataFrame) -> dict:
    """Diferencia de la contribución neta con los nativos a igual edad y sexo con tres ponderaciones de las celdas."""
    x = c[c.w > 0].assign(e5=lambda d: (d.edad.clip(upper=85) // 5) * 5)
    out = {}
    e = F.estandarizar(c)
    for g in FUERA:
        out[(g, "directa")] = float(e.loc[g, "neta_est"] - e.loc[g, "nat_neta_mismas"])
    # MCO con efectos fijos de edad × sexo, solo nacidos en España y el grupo (como A4.6, que estima los dos grupos a la vez)
    cel = x.e5.astype(int).astype(str) + "|" + x.sexo_
    G = np.column_stack([(x.grupo == g).astype(float) for g in FUERA])
    D = pd.get_dummies(cel, drop_first=True).to_numpy(float)
    r = econ.ols(x.neta.to_numpy(float), np.hstack([np.ones((len(x), 1)), G, D]), x.hid.to_numpy(), x.w.to_numpy(float))
    for i, g in enumerate(FUERA):
        out[(g, "mco")] = float(r["b"][1 + i])
    m = x.groupby(["grupo", "e5", "sexo_"]).apply(lambda d: np.average(d.neta, weights=d.w), include_groups=False)
    for g in FUERA:
        wg = x[x.grupo == g].groupby(["e5", "sexo_"]).w.sum()
        wg = wg / wg.sum()
        nat = m.loc["España"].reindex(wg.index)
        out[(g, "estructura_grupo")] = float((wg * (m.loc[g].reindex(wg.index) - nat)).sum())
    return out


def pesos_mco(c: pd.DataFrame, g: str) -> pd.DataFrame:
    """Peso implícito de cada tramo de edad en el MCO de un solo grupo (W_c·p_c·(1 − p_c), normalizado) frente al de la estandarización
    directa (estructura nativa) y al de la estructura del grupo, por tramos de 10 años."""
    x = c[(c.w > 0) & c.grupo.isin(["España", g])].assign(e10=lambda d: (d.edad.clip(upper=80) // 10) * 10)
    t = x.groupby(["e10", "sexo_"]).apply(lambda d: pd.Series({"W": d.w.sum(), "p": d.w[d.grupo == g].sum() / d.w.sum(),
                                                                "wn": d.w[d.grupo == "España"].sum(), "wg": d.w[d.grupo == g].sum()}),
                                          include_groups=False)
    t["mco"] = t.W * t.p * (1 - t.p)
    r = t.groupby(level="e10")[["mco", "wn", "wg"]].sum()
    return (r / r.sum()).rename(columns={"wn": "directa", "wg": "estructura_grupo"}).assign(grupo=g).reset_index()


# ── R6-M13 (a) ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
def mixtos_mitad(c: pd.DataFrame, d: pd.DataFrame) -> pd.DataFrame:
    """Con la educación asignada a los padres: los hijos nacidos en España de una pareja mixta (algún adulto nacido en España en el
    hogar) cuentan la mitad para el grupo de los padres nacidos fuera y la mitad para los nativos."""
    nat_ad = d[(d.edad >= 18) & (d.nacimiento3 == "España")].hid.unique()
    mixto = d.grupo_padres.notna() & d.hid.isin(nat_ad)
    a = c[~mixto]
    b = c[mixto].assign(w=c.w[mixto] / 2)
    return pd.concat([a, b, b.assign(grupo="España")])


def medidas(c: pd.DataFrame) -> dict:
    x = c[c.w > 0]
    m = x.groupby("grupo").apply(lambda g: pd.Series({"neta": np.average(g.neta, weights=g.w), "pob": g.w.sum()}), include_groups=False)
    e = F.estandarizar(c)
    out = {}
    for g in FUERA:
        out[(g, "dif_nat")] = m.loc[g, "neta"] - m.loc["España", "neta"]
        out[(g, "dif_nat_est")] = e.loc[g, "neta_est"] - e.loc[g, "nat_neta_mismas"]
    fu = m.drop("España")
    out[("nacidos fuera", "dif_nat")] = float(np.average(fu.neta, weights=fu.pob) - m.loc["España", "neta"])
    return out


def razones_eese() -> pd.DataFrame:
    """Razones de uso sanitario por tramo amplio (nacidos fuera / nativos, bruto) de la EESE 2020 (A3, bloque 6); 0-14 con la ENSE 2017
    (la EESE no trae menores)."""
    r = pd.read_csv(OUT / "a3" / "salud_razones.csv")
    r = r[(r.encuesta == "EESE") & (r.nivel_ajuste == "bruto")]
    mapa = {"15_34": "15-34", "35_54": "35-54", "55_74": "55-74", "75mas": "75+"}
    ense = pd.read_csv(F.O / "razones_uso_sanitario_ense.csv").set_index("amplio")
    filas = [ense.loc["0-14"].to_dict() | {"amplio": "0-14"}]
    for t, a in mapa.items():
        f = {"amplio": a}
        for v in ("consultas", "hosp", "urg", "far"):
            f[f"razon_{v}"] = float(r[(r.tramo == t) & (r.servicio == v)].razon.iloc[0])
        filas.append(f)
    return pd.DataFrame(filas)


def signo(lo: float, hi: float) -> int:
    return 1 if lo > 0 else (-1 if hi < 0 else 0)


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("r6_1_fiscal", "src/m1/r6_1_fiscal.py")
    perf, rat, ctas, d = F.perfil_sanitario(), F.ratios_epf(), F.cuentas(2024), F.personas(2025)
    perf_eese = perf.copy()
    perf_eese.attrs["razones"] = razones_eese()
    filas, mit, ees, cong = [], [], [], []
    for comb in COMB:
        s = dict(zip(SUP, comb))
        c = F.contribuciones(d, ctas, perf, rat, s)
        filas += [{**s, "grupo": g, "estimando": k, "dif": v} for (g, k), v in tres_estimandos(c).items()]
        if s["educ_hijos"] == "padres":
            mit += [{**s, "grupo": g, "medida": k, "valor": v} for (g, k), v in medidas(mixtos_mitad(c, d)).items()]
        if s["sanidad"] == "observado":
            ce = F.contribuciones(d, ctas, perf_eese, rat, s)
            ees += [{**s, "grupo": g, "medida": k, "valor": v, "encuesta": "EESE 2020"} for (g, k), v in medidas(ce).items()]
            ees += [{**s, "grupo": g, "medida": k, "valor": v, "encuesta": "ENSE 2017"} for (g, k), v in medidas(c).items()]
        if s["bienes"] == "medio":
            cc = F.contribuciones(d, ctas, perf, rat, {**s, "resto": "congestion"})
            cong += [{**s, "grupo": g, "medida": k, "valor": v} for (g, k), v in medidas(cc).items()]
        if s == F.PRINCIPAL:
            pm = pd.concat([pesos_mco(c, g) for g in FUERA])
            principal = c
    est = pd.DataFrame(filas)
    est.to_csv(O / "conciliacion_estandarizacion.csv", index=False, float_format="%.2f")
    pm.to_csv(O / "conciliacion_pesos_mco.csv", index=False, float_format="%.4f")
    es_p = np.logical_and.reduce([est[k] == v for k, v in F.PRINCIPAL.items()])
    # cuadre con lo publicado: directa = Parte I; MCO = A4.6 (ingresos − gasto a igual edad y sexo, mismo MCO)
    cc_ = pd.read_csv(OUT / "cifras_clave.csv").set_index("id")
    nom = {"directa": ("DIRECTA", "estandarización directa con la estructura por edad y sexo de los nacidos en España (Parte I)"),
           "mco": ("MCO", "MCO con efectos fijos de edad × sexo (ponderación implícita W·p·(1 − p), como A4.6)"),
           "estructura_grupo": ("ESTR_GRUPO", "estandarización con la estructura por edad y sexo del propio grupo")}
    for g in FUERA:
        p = est[es_p & (est.grupo == g)].set_index("estimando").dif
        pub = cc_.loc[f"F4_NETA_EST_DIF_NAT_{gid(g)}_2024", "valor"]
        a46 = cc_.loc[f"A4_B8_ING_INGRESOS_{gid(g)}_EDADSEXO", "valor"] - cc_.loc[f"A4_B7_COSTE_GASTO_TOTAL_{gid(g)}_EDADSEXO", "valor"]
        assert abs(p["directa"] - pub) < 1, (g, p["directa"], pub)
        assert abs(p["mco"] - a46) < 2, (g, p["mco"], a46)
        for k, (kid, txt) in nom.items():
            x = est[(est.grupo == g) & (est.estimando == k)].dif
            cf.add(f"R6_M1_DIF_{kid}_{gid(g)}", round(float(p[k]), 0), "€ por persona y año",
                   f"Diferencia de la contribución neta de los nacidos en {g} con los nacidos en España a igual edad y sexo, {txt}: "
                   f"principal e intervalo de las 64 combinaciones; positiva en {int((x > 0).sum())} de 64 ({R6})", "C4", FUENTE, "2024",
                   "España", g, nivel_ajuste="edad y sexo", ic_inf=round(float(x.min()), 0), ic_sup=round(float(x.max()), 0))
            cf.add(f"R6_M1_DIF_{kid}_{gid(g)}_POSITIVAS", int((x > 0).sum()), "combinaciones",
                   f"Combinaciones (de 64) con diferencia positiva a igual edad y sexo, nacidos en {g}, {txt} ({R6})", "C4", FUENTE, "2024",
                   "España", g, nivel_ajuste="edad y sexo")
        w = pm[pm.grupo == g].set_index("e10")
        for tramo, ix in (("20_49", [20, 30, 40]), ("60MAS", [60, 70, 80])):
            for k in ("mco", "directa", "estructura_grupo"):
                cf.add(f"R6_M1_PESO_{k.upper()}_{gid(g)}_{tramo}", round(100 * float(w.loc[w.index.isin(ix), k].sum()), 1), "% del peso",
                       f"Peso de los {tramo.replace('_', '-').replace('60MAS', '60 y más')} años en la diferencia a igual edad y sexo de los "
                       f"nacidos en {g}, {nom[k][1]} ({R6})", "C4", "ECV 2025 (INE)", "2024", "España", g, nivel_ajuste="edad y sexo")
    # ── R6-M2 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
    b3 = pd.read_csv(OUT / "a4" / "bootstrap_combinaciones.csv")
    b3 = b3[b3.medida.isin(["dif_nat", "dif_nat_est"])].assign(convencion=lambda x: x.bienes)
    pcg = OUT / "r6" / "bootstrap_congestion.csv"
    bc = pd.read_csv(pcg) if pcg.exists() else None
    cong = pd.DataFrame(cong)
    cong.to_csv(O / "congestion_puntos.csv", index=False, float_format="%.2f")
    tab = []
    for (g, med), x in b3.groupby(["grupo", "medida"]):
        if g == "nacidos fuera":
            continue
        for conv, y in x.groupby("convencion"):
            tab.append({"grupo": g, "medida": med, "convencion": conv, "n": len(y), "punto_pos": int((y.punto > 0).sum()),
                        "ic_pos": int((y.p025 > 0).sum()), "ic_neg": int((y.p975 < 0).sum()), "min": y.punto.min(), "max": y.punto.max()})
        y = cong[(cong.grupo == g) & (cong.medida == med)]
        f = {"grupo": g, "medida": med, "convencion": "congestion", "n": len(y), "punto_pos": int((y.valor > 0).sum()),
             "min": y.valor.min(), "max": y.valor.max(), "ic_pos": np.nan, "ic_neg": np.nan}
        if bc is not None:
            z = bc[(bc.grupo == g) & (bc.medida == med)]
            f["ic_pos"], f["ic_neg"] = int((z.p025 > 0).sum()), int((z.p975 < 0).sum())
        tab.append(f)
    tab = pd.DataFrame(tab)
    tab.to_csv(O / "signo_por_convencion_bienes.csv", index=False, float_format="%.1f")
    medtxt = {"dif_nat": ("DIF_NAT", "diferencia bruta con los nacidos en España", "bruto", "C2"),
              "dif_nat_est": ("DIF_NAT_EST", "diferencia con los nacidos en España a igual edad y sexo", "edad y sexo", "C4")}
    convtxt = {"medio": "bienes públicos puros a coste medio (principal, OCDE)",
               "marginal": "bienes públicos puros a coste marginal cero para los nacidos fuera (favorable)",
               "congestion": "bienes públicos a coste medio y servicios congestionables con coste marginal doble para los nacidos fuera "
                             "(desfavorable, simétrica de la anterior)"}
    for r in tab.itertuples():
        k, txt, nivel, capa = medtxt[r.medida]
        base = f"R6_M2_{r.convencion.upper()}_{k}_{gid(r.grupo)}"
        cf.add(base, round(float((r.min + r.max) / 2), 0), "€ por persona y año (punto medio del rango)",
               f"{txt.capitalize()}, nacidos en {r.grupo}, con {convtxt[r.convencion]}: rango de las {r.n} combinaciones de los demás "
               f"supuestos; punto positivo en {r.punto_pos} ({R6})", capa, FUENTE, "2024", "España", r.grupo, nivel_ajuste=nivel,
               ic_inf=round(float(r.min), 0), ic_sup=round(float(r.max), 0))
        if not np.isnan(r.ic_pos):
            for suf, v, s_ in (("IC_POS", r.ic_pos, "por encima"), ("IC_NEG", r.ic_neg, "por debajo")):
                cf.add(f"{base}_{suf}", int(v), "combinaciones",
                       f"Combinaciones (de {r.n}) en que el intervalo de muestreo del 95 % (bootstrap de hogares recalibrado, 200 réplicas) de la "
                       f"{txt}, nacidos en {r.grupo}, queda entero {s_} de cero, con {convtxt[r.convencion]} ({R6})", capa, FUENTE, "2024",
                       "España", r.grupo, nivel_ajuste=nivel)
    # ── R6-M3 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
    cv = pd.read_csv(F.O / "ciclo_vital_principal.csv")
    n50 = cv[(cv.grupo == "España") & (cv.edad_llegada == 50)].iloc[0]
    cf.add("R6_M3_VA_NATIVO_50", round(n50.va_total / 1e3, 1), "miles de € (valor actual)",
           "Valor fiscal futuro para España de un nativo de 50 años (escenario principal del ciclo vital, descuento 3 %): incluye las "
           f"pensiones que cobrará por cotizaciones pagadas antes de los 50, que no se cuentan ({R6})", "C2", "M1, ciclo vital (F4)", "2024",
           "España", "España")
    cf.add("R6_M3_VA_NATIVO_50_65MAS", round(n50.va_65_mas / 1e3, 1), "miles de € (valor actual)",
           f"Parte del valor fiscal futuro de un nativo de 50 años que corresponde a los 65 y más años (pensiones sobre todo) ({R6})", "C2",
           "M1, ciclo vital (F4)", "2024", "España", "España")
    # ── R6-M4 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
    x = pd.read_csv(F.O / "infradeclaracion_rejilla.csv")
    x = x[(x.escenario != "remesas") | (x.indirectos == "uniforme")]
    plaus = {"base": "plausible", "gravada": "poco plausible (renta de registros)", "informal": "plausible",
             "prestaciones": "poco plausible (prestaciones de registros)", "remesas": "plausible"}
    x["plausibilidad"] = x.escenario.map(plaus)
    filas4 = []
    for var, g, et in (("dif_fuera", "Resto UE", "nacidos fuera"), ("dif_nat", "Resto UE", "Resto UE"),
                       ("dif_nat", "Resto del mundo", "Resto del mundo"), ("dif_nat_est", "Resto UE", "Resto UE"),
                       ("dif_nat_est", "Resto del mundo", "Resto del mundo")):
        y = x[x.grupo == g]
        sg = y.groupby(["escenario", "infra"])[var].agg(lambda s_: signo(s_.min(), s_.max()))
        pl = y[y.escenario.isin(["base", "informal", "remesas"])].groupby(["escenario", "infra"])[var].agg(lambda s_: signo(s_.min(), s_.max()))
        filas4.append({"medida": var, "grupo": et, "esc_pos": int((sg == 1).sum()), "esc_neg": int((sg == -1).sum()),
                       "esc_cero": int((sg == 0).sum()), "plaus_pos": int((pl == 1).sum()), "plaus_neg": int((pl == -1).sum()),
                       "plaus_cero": int((pl == 0).sum()), "n_plaus": len(pl), "min": y[var].min(), "max": y[var].max()})
    t4 = pd.DataFrame(filas4)
    t4.to_csv(O / "escenarios_recuento.csv", index=False, float_format="%.1f")
    for r in t4.itertuples():
        capa = "C4" if r.medida.endswith("_est") else "C2"
        nivel = "edad y sexo" if r.medida.endswith("_est") else "bruto"
        k = f"R6_M4_{r.medida.upper()}_{gid(r.grupo)}"
        cf.add(k, round(float((r.min + r.max) / 2), 0), "€ por persona y año (punto medio del rango)",
               f"{r.medida} de {r.grupo}: rango en los 8 escenarios con el de remesas solo con tasa uniforme de indirectos ({R6})", capa,
               FUENTE + " y balanza de pagos", "2024", "España", r.grupo, nivel_ajuste=nivel, ic_inf=round(float(r.min), 0),
               ic_sup=round(float(r.max), 0))
        for suf, v, s_ in (("ESCPOS", r.esc_pos, "positivo"), ("ESCNEG", r.esc_neg, "negativo"), ("ESC0", r.esc_cero, "que contiene el cero"),
                           ("PLAUS_POS", r.plaus_pos, "positivo (escenarios plausibles)"),
                           ("PLAUS_NEG", r.plaus_neg, "negativo (escenarios plausibles)"),
                           ("PLAUS_0", r.plaus_cero, "que contiene el cero (escenarios plausibles)")):
            cf.add(f"{k}_{suf}", int(v), "escenarios", f"{r.medida} de {r.grupo}: escenarios ({'de ' + str(r.n_plaus) if 'PLAUS' in suf else 'de 8'}) "
                   f"con intervalo de combinaciones {s_}; remesas solo con tasa uniforme ({R6})", capa, FUENTE, "2024", "España", r.grupo,
                   nivel_ajuste=nivel)
    cf.add("R6_M4_N_PLAUSIBLES", int(t4.n_plaus.iloc[0]), "escenarios", "Escenarios plausibles de infradeclaración y remesas con renta de "
           f"registros (base, renta informal 10 y 20 %, remesas) ({R6})", "C2", "INE, metodología de la ECV", "2024", "España", "nacidos fuera")
    # ── R6-M13 ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
    mit, ees = pd.DataFrame(mit), pd.DataFrame(ees)
    mit.to_csv(O / "hijos_mixtos_mitad.csv", index=False, float_format="%.2f")
    ees.to_csv(O / "sanidad_eese.csv", index=False, float_format="%.2f")
    rej = pd.read_csv(F.O / "rejilla.csv")
    for g in FUERA + ["nacidos fuera"]:
        for med in ("dif_nat", "dif_nat_est"):
            if g == "nacidos fuera" and med == "dif_nat_est":
                continue
            capa, nivel = ("C4", "edad y sexo") if med.endswith("est") else ("C2", "bruto")
            y = mit[(mit.grupo == g) & (mit.medida == med)].valor
            cf.add(f"R6_M13_MIXTOS_MITAD_{med.upper()}_{gid(g)}", round(float((y.min() + y.max()) / 2), 0),
                   "€ por persona y año (punto medio del rango)", f"{med} de {g} con la educación asignada a los padres y los hijos de "
                   f"parejas mixtas repartidos por mitades: rango de las 32 combinaciones; positiva en {int((y > 0).sum())} ({R6})", capa,
                   FUENTE, "2024", "España", g, nivel_ajuste=nivel, ic_inf=round(float(y.min()), 0), ic_sup=round(float(y.max()), 0))
            for enc in ("EESE 2020", "ENSE 2017"):
                y = ees[(ees.grupo == g) & (ees.medida == med) & (ees.encuesta == enc)].valor
                cf.add(f"R6_M13_SANIDAD_{enc[:4]}_{med.upper()}_{gid(g)}", round(float((y.min() + y.max()) / 2), 0),
                       "€ por persona y año (punto medio del rango)", f"{med} de {g} con la sanidad repartida según el uso observado por "
                       f"origen de la {enc}: rango de las 32 combinaciones con uso observado; positiva en {int((y > 0).sum())} ({R6})", capa,
                       FUENTE + " y EESE 2020", "2024", "España", g, nivel_ajuste=nivel, ic_inf=round(float(y.min()), 0),
                       ic_sup=round(float(y.max()), 0))
    del rej
    n = pd.read_csv(F.O / "neta_por_grupo_2024.csv").set_index("grupo")
    pens = (n.gas_vejez + n.gas_supervivencia) * n.poblacion
    for cota in (["Resto del mundo"], ["Resto UE", "Resto del mundo"]):
        t_ = pens[cota].sum()
        otros = pens.drop(cota)
        alt = {g: n.loc[g, "neta"] + pens[g] / n.loc[g, "poblacion"] for g in cota}
        for g in otros.index:
            alt[g] = n.loc[g, "neta"] - t_ * otros[g] / otros.sum() / n.loc[g, "poblacion"]
        nom_c = "RDM" if len(cota) == 1 else "TODOS"
        for g in FUERA:
            cf.add(f"R6_M13_PENS_{nom_c}_DIF_{gid(g)}", round(float(alt[g] - alt["España"]), 0), "€ por persona y año",
                   f"Diferencia bruta de la contribución neta de los nacidos en {g} con los nacidos en España si todas las pensiones de vejez y "
                   f"supervivencia de los nacidos {'fuera de la UE' if nom_c == 'RDM' else 'fuera de España'} las pagara otro Estado (cota "
                   f"extrema, como la del resto de la UE en la Parte I) ({R6})", "C2", "ECV y cuentas de las AAPP", "2024", "España", g)
    cf.escribir()
    print(est[es_p].pivot_table(index="grupo", columns="estimando", values="dif").round(0))
    print(est.groupby(["grupo", "estimando"]).dif.agg(lambda s_: f"[{s_.min():.0f}, {s_.max():.0f}] pos {(s_ > 0).sum()}"))
    print(pm.round(3).to_string())
    print(tab.round(0).to_string())
    print(t4.round(0).to_string())
    print(mit.groupby(["grupo", "medida"]).valor.agg(["min", "max", lambda s_: (s_ > 0).sum()]).round(0))
    print(ees.groupby(["encuesta", "grupo", "medida"]).valor.agg(["min", "max", lambda s_: (s_ > 0).sum()]).round(0))
    del principal
    return 0


if __name__ == "__main__":
    sys.exit(main())
