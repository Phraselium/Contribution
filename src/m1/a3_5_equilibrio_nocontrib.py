"""M1-A3 · Bloque 5 (a posteriori): mejoras 16 y 18 (docs/ampliacion_a3.md, 5). Sensibilidades C2 junto a las cifras de F4 y A1.

Mejora 16 · Presupuesto equilibrado con ajuste proporcional a los impuestos. En F4 el saldo de las AAPP de 2024 se reparte por igual
por persona (criterio de la OCDE), lo que no cambia las diferencias entre grupos. Aquí, además, se reparte en proporción a los
impuestos y cotizaciones que paga cada persona: neta_i − S · impuestos_i / Σ impuestos (S = saldo total; con déficit, S < 0 y el
ajuste suma más a quien más paga). Se calcula en las 64 combinaciones de supuestos de F4 (contribuciones sin cambios, pesos de la ECV)
y en el ciclo vital, donde equivale a multiplicar los impuestos y cotizaciones de todos los perfiles por (1 − S / T) del escenario
principal (T = impuestos totales).

Mejora 18 · Definición amplia de las prestaciones no contributivas. Estricta (la de A1, F6_PREST_NO_CONTRIB_CUOTA): rentas mínimas e
IMV, y ayudas a la vivienda. Amplia: además, prestaciones familiares y toda la prestación por desempleo (la ECV no separa el subsidio
asistencial de la prestación contributiva, así que es una cota superior). Las pensiones no contributivas no se separan en la ECV de las
contributivas (NO ESTIMABLE con la ECV); el contraste con el registro del IMSERSO por nacionalidad no se incorpora: su servidor
devolvió una página de comprobación de navegador a la descarga automática y no se insiste.
Salidas: output/a3/equilibrio_proporcional.csv, equilibrio_proporcional_ciclo_vital.csv, nocontributivas_amplia.csv y cifras A3_B5_*.
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a3_comun as C  # noqa: E402
import f4_ciclo_vital as cv  # noqa: E402
import f4_fiscal as f4  # noqa: E402
from comun import Cifras  # noqa: E402

A3 = C.A3
GR = f4.GR
SUP = ["calibrar", "sanidad", "bienes", "educ_hijos", "indirectos", "capital"]
TAX = cv.TAX
FUENTE = "ECV, EPF, ENSE (INE) y cuentas de las AAPP (Eurostat)"
ESTRICTA = ["gas_exclusion_social", "gas_vivienda"]
AMPLIA = ESTRICTA + ["gas_familia", "gas_desempleo"]


def estatica(cf: Cifras) -> tuple[pd.DataFrame, pd.DataFrame, float]:
    ctas, perf, rat = f4.cuentas(2024), f4.perfil_sanitario(), f4.ratios_epf()
    d = f4.personas(2025)
    filas, principal, s_t = [], None, None
    for comb in itertools.product([True, False], ["edad_sexo", "observado"], ["medio", "marginal"], ["hijo", "padres"],
                                  ["epf", "uniforme"], ["rentas", "persona"]):
        s = dict(zip(SUP, comb))
        c = f4.contribuciones(d, ctas, perf, rat, s)
        c["impuestos"] = c[TAX].sum(axis=1)
        S, T = float((c.neta * c.w).sum()), float((c.impuestos * c.w).sum())
        N = float(c.w.sum())
        c["neta_igual"] = c.neta - S / N
        c["neta_prop"] = c.neta - S * c.impuestos / T
        for g, x in list(c.groupby("grupo")) + [("nacidos fuera", c[c.grupo != "España"])]:
            filas.append({**s, "grupo": g, "neta_igual": np.average(x.neta_igual, weights=x.w),
                          "neta_prop": np.average(x.neta_prop, weights=x.w), "impuestos_pc": np.average(x.impuestos, weights=x.w)})
        if all(s[k] == v for k, v in f4.PRINCIPAL.items()):
            principal, s_t = c, S / T
    r = pd.DataFrame(filas)
    nat = r[r.grupo == "España"].set_index(SUP)
    for v in ("neta_igual", "neta_prop"):
        r[f"dif_{v}"] = r[v] - r.set_index(SUP).index.map(nat[v]).values
    r.to_csv(C.O / "equilibrio_proporcional.csv", index=False, float_format="%.2f")
    es_p = np.logical_and.reduce([r[k] == v for k, v in f4.PRINCIPAL.items()])
    for g in ["España", "Resto UE", "Resto del mundo", "nacidos fuera"]:
        x = r[r.grupo == g]
        p = x[es_p[x.index]].iloc[0]
        gk = g.replace(" ", "_")
        cf.add(f"A3_B5_NETA_EQUIL_PROP_{gk}", round(p.neta_prop, 0), "€ por persona y año",
               f"Contribución neta por persona con presupuesto equilibrado y el saldo de 2024 repartido en proporción a los impuestos y "
               f"cotizaciones pagados, {g} (por igual por persona, criterio de F4: {p.neta_igual:,.0f} €): principal e intervalo de las 64 "
               f"combinaciones ({A3})".replace(",", "."), "C2", FUENTE, "2024", "España", g,
               ic_inf=round(x.neta_prop.min(), 0), ic_sup=round(x.neta_prop.max(), 0))
        if g != "España":
            cf.add(f"A3_B5_DIF_NAT_EQUIL_PROP_{gk}", round(p.dif_neta_prop, 0), "€ por persona y año",
                   f"Diferencia con los nacidos en España con presupuesto equilibrado proporcional a los impuestos, {g} (con el reparto "
                   f"igual por persona la diferencia no cambia: {p.dif_neta_igual:,.0f} €); positiva en {int((x.dif_neta_prop > 0).sum())} "
                   f"de 64 combinaciones ({A3})".replace(",", "."), "C2", FUENTE, "2024", "España", g,
                   ic_inf=round(x.dif_neta_prop.min(), 0), ic_sup=round(x.dif_neta_prop.max(), 0))
    cf.add("A3_B5_SALDO_SOBRE_IMPUESTOS", round(100 * s_t, 2), "% de los impuestos y cotizaciones",
           f"Saldo de las AAPP de 2024 imputado en la ECV sobre los impuestos y cotizaciones imputados (escenario principal; el ajuste "
           f"proporcional multiplica los impuestos de cada persona por 1 menos esta proporción) ({A3})", "C2", FUENTE, "2024", "España", "todos")
    return r, principal, s_t


def ciclo_vital(cf: Cifras, s_t: float) -> pd.DataFrame:
    P, q = cv.perfiles(), cv.supervivencia()
    r_obs = cv.tasa_retorno()
    h0 = cv.riesgo_inicial(r_obs)
    cv.TRASLADO_BP["valor"] = cv.traslado_bienes()
    Pp = {g: p.assign(**{c: p[c] * (1 - s_t) for c in TAX}) for g, p in P.items()}
    filas = []
    for a0, dto, bienes in itertools.product([0, 20, 30, 40, 50], [0.02, 0.03, 0.04], ["medio", "marginal"]):
        nat = cv.vida(a0, "España", Pp, q, "ninguno", 0.0, dto, bienes, r_obs, h0)["va_total"]
        for g, modo in itertools.product(["Resto UE", "Resto del mundo"], cv.MODOS):
            v = cv.vida(a0, g, Pp, q, modo, 0.0, dto, bienes, r_obs, h0)["va_total"]
            filas.append({"grupo": g, "edad_llegada": a0, "retorno": modo, "descuento": dto, "bienes": bienes, "va": v, "va_nativo": nat,
                          "dif_nat": v - nat})
    v = pd.DataFrame(filas)
    v.to_csv(C.O / "equilibrio_proporcional_ciclo_vital.csv", index=False, float_format="%.0f")
    pr = (v.retorno == "decreciente") & (v.descuento == 0.03) & (v.bienes == "medio")
    for (g, a0), x in v.groupby(["grupo", "edad_llegada"]):
        p = x[pr[x.index]].iloc[0]
        gk = g.replace(" ", "_")
        cf.add(f"A3_B5_VA_EQUIL_PROP_{gk}_LLEGADA_{a0}", round(p.va / 1e3, 0), "miles de € (VA en 2024)",
               f"Valor actual de por vida de quien llega a los {a0} años, nacidos en {g}, con presupuesto equilibrado proporcional a los "
               f"impuestos (sin convergencia adicional); intervalo: 24 combinaciones de salida, descuento y bienes públicos ({A3})", "C2",
               "Perfiles M1", "2024", "España", g, ic_inf=round(x.va.min() / 1e3, 0), ic_sup=round(x.va.max() / 1e3, 0))
        if a0 > 0:
            cf.add(f"A3_B5_VA_EQUIL_PROP_DIF_NAT_{gk}_LLEGADA_{a0}", round(p.dif_nat / 1e3, 0), "miles de € (VA)",
                   f"Diferencia con un nacido en España de la misma edad con presupuesto equilibrado proporcional a los impuestos, "
                   f"llegada a los {a0}, nacidos en {g}; intervalo: 24 combinaciones ({A3})", "C2", "Perfiles M1", "2024", "España", g,
                   ic_inf=round(x.dif_nat.min() / 1e3, 0), ic_sup=round(x.dif_nat.max() / 1e3, 0))
    return v


def nocontributivas(cf: Cifras, c: pd.DataFrame) -> pd.DataFrame:
    filas = []
    x = c[c.w > 0].assign(estricta=c[ESTRICTA].sum(axis=1), amplia=c[AMPLIA].sum(axis=1), monet=c[f4.MONET].sum(axis=1),
                          e5=(c.edad.clip(upper=85) // 5) * 5)
    tot = {k: float((x[k] * x.w).sum()) for k in ("estricta", "amplia", "monet")}
    wn = x[x.grupo == "España"].groupby(["e5", "sexo_"]).w.sum()
    wn = wn / wn.sum()
    for g, y in x.groupby("grupo"):
        fila = {"grupo": g, "poblacion_pct": 100 * y.w.sum() / x.w.sum()}
        for k in ("estricta", "amplia"):
            fila[f"{k}_pc"] = np.average(y[k], weights=y.w)
            fila[f"{k}_cuota_gasto"] = 100 * float((y[k] * y.w).sum()) / tot[k]
            m = y.groupby(["e5", "sexo_"]).apply(lambda z: pd.Series({"v": np.average(z[k], weights=z.w), "n": len(z)}), include_groups=False)
            m1 = y.groupby("e5").apply(lambda z: np.average(z[k], weights=z.w), include_groups=False)
            fila[f"{k}_pc_est"] = float(sum(w_ * (m.loc[i, "v"] if i in m.index and m.loc[i, "n"] >= 10 else m1.get(i[0], 0.0))
                                            for i, w_ in wn.items()))
        filas.append(fila)
    r = pd.DataFrame(filas)
    r.to_csv(C.O / "nocontributivas_amplia.csv", index=False, float_format="%.3f")
    cf.add("A3_B5_NOCONTRIB_AMPLIA_CUOTA", round(100 * tot["amplia"] / tot["monet"], 1), "% de las prestaciones monetarias",
           f"Prestaciones no contributivas en sentido amplio (rentas mínimas, IMV, vivienda, familia y toda la prestación por desempleo, "
           f"cota superior) sobre el total de prestaciones monetarias (estricta, la de A1: {100 * tot['estricta'] / tot['monet']:.1f} %) "
           f"({A3})", "C2", "ECV (INE) y Eurostat COFOG", "2024", "España", "todos")
    k = r.set_index("grupo")
    for g in GR:
        gk = g.replace(" ", "_")
        cf.add(f"A3_B5_NOCONTRIB_AMPLIA_PC_{gk}", round(k.loc[g, "amplia_pc"], 0), "€ por persona y año",
               f"Prestaciones no contributivas en sentido amplio por persona, nacidos en {g} (estricta: {k.loc[g, 'estricta_pc']:.0f} €; "
               f"escenario principal de F4) ({A3})", "C2", "ECV (INE) y Eurostat COFOG", "2024", "España", g)
        if g != "España":
            for v, nom in (("estricta", "ESTRICTA"), ("amplia", "AMPLIA")):
                cf.add(f"A3_B5_NOCONTRIB_{nom}_EST_DIF_{gk}", round(k.loc[g, f"{v}_pc_est"] - k.loc["España", f"{v}_pc_est"], 0),
                       "€ por persona y año", f"Prestaciones no contributivas ({v}) por persona de los nacidos en {g} menos las de los "
                       f"nacidos en España a igual edad y sexo ({A3})", "C2", "ECV (INE) y Eurostat COFOG", "2024", "España", g,
                       nivel_ajuste="edad y sexo")
        cf.add(f"A3_B5_NOCONTRIB_AMPLIA_CUOTA_GASTO_{gk}", round(k.loc[g, "amplia_cuota_gasto"], 1), "% del gasto",
               f"Cuota de los nacidos en {g} en el gasto no contributivo amplio (estricto: {k.loc[g, 'estricta_cuota_gasto']:.1f} %; "
               f"población de la ECV: {k.loc[g, 'poblacion_pct']:.1f} %) ({A3})", "C2", "ECV (INE) y Eurostat COFOG", "2024", "España", g)
    return r


def main() -> int:
    C.O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("a3_5_equilibrio_nocontrib", "src/m1/a3_5_equilibrio_nocontrib.py")
    _, principal, s_t = estatica(cf)
    ciclo_vital(cf, s_t)
    nocontributivas(cf, principal)
    cf.escribir()
    print(f"a3_5_equilibrio_nocontrib: {len(cf.filas)} cifras")
    return 0


if __name__ == "__main__":
    sys.exit(main())
