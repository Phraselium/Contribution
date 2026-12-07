"""M1-A3 · Bloque 4 (a posteriori): mejoras 4 y 5, sensibilidades de la contabilidad estática y del ciclo vital
(docs/ampliacion_a3.md, 4). Se publican junto a las cifras de F4, nunca en su lugar (C2).

Mejora 4 · Recalibración de la ECV 2025 a la población oficial (ECP a 1-1-2025, INE tabla 56937, por país de nacimiento, edad y
sexo): la ECV representa a la población en hogares privados y queda corta respecto de la ECP (F4_ECV_DEFICIT_ECP_FUERA).
Dos variantes de pesos, cada una con las 64 combinaciones de supuestos de F4 (src/m1/f4_fiscal.contribuciones, sin cambios):
- «raking»: ajuste iterativo de los pesos a los márgenes grupo × edad (tramos de 10 años, 80 y más) y grupo × sexo de la ECP. La
  población no cubierta toma el perfil medio de su grupo, edad y sexo;
- «quintil inferior»: la diferencia positiva ECP − ECV de cada celda grupo × edad se reparte solo entre las personas de esa celda en el
  quintil inferior de renta equivalente del hogar (si no hay ninguna, entre todas las de la celda). Supuesto desfavorable explícito
  para los grupos con más población no cubierta: los no cubiertos se parecen a los más pobres de su grupo y edad.
La ECV no trae años de residencia, así que la recalibración no puede hacerse por residencia (NO ESTIMABLE con la ECV pública).

Mejora 5 · Perfil del ciclo vital por edad × años de residencia. Como la ECV no trae residencia, el perfil fiscal de los nacidos fuera
(f4_ciclo_vital.perfiles) se modifica solo en los impuestos y cotizaciones del trabajo (ing_irpf_cotiz_trab, ing_cotiz_empresa): en
cada edad x y año de residencia y = x − a0 se multiplica por R = tasa de empleo (EPA 2025, grupo, tramo de edad, tramo de residencia
0-4, 5-9, 10-19, 20+) / tasa de empleo del grupo y tramo de edad con todas las duraciones. Celdas con < 50 observaciones: R = 1.
Grupos de la EPA agrupados de forma aproximada (D6): resto de la UE ≈ UE-14 + UE-13 y otros de Europa; resto del mundo, los demás.
Solo recoge la diferencia de empleo por residencia, no la de salarios por hora (supuesto explícito; la EPA no da salarios por
residencia en las celdas de M1). Sin convergencia adicional (c = 0): el perfil por residencia sustituye a la convergencia.
Salidas: output/a3/recalibracion_rejilla.csv, recalibracion_resumen.csv, residencia_factores.csv, residencia_ciclo_vital.csv y
cifras A3_B4_*.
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
from comun import OUT, PROC, RAW, UMBRAL_CELDA, Cifras  # noqa: E402

A3 = C.A3
GR = f4.GR
SUP = ["calibrar", "sanidad", "bienes", "educ_hijos", "indirectos", "capital"]
FUENTE = "ECV, EPF, ENSE (INE), ECP (INE) y cuentas de las AAPP (Eurostat)"
LAB = ["ing_irpf_cotiz_trab", "ing_cotiz_empresa"]
E10 = list(range(0, 90, 10))


def ecp_2025() -> pd.DataFrame:
    t = pd.read_csv(RAW / "ine_tablas" / "t56937.csv", sep=";", encoding="utf-8-sig", dtype=str)
    t = t[(t.Periodo == "1 de enero de 2025") & (t.Sexo != "Total") & (t["Grupo quinquenal de edad"] != "Todas las edades")]
    t["v"] = t.Total.str.replace(".", "", regex=False).str.replace(",", ".", regex=False).astype(float)
    t["e"] = t["Grupo quinquenal de edad"].str.extract(r"(\d+)")[0].astype(int)
    t["e10"] = (t.e.clip(upper=80) // 10) * 10
    t["sexo"] = t.Sexo.map({"Hombres": "hombre", "Mujeres": "mujer"})
    p = t.pivot_table(index=["e10", "sexo"], columns="País de nacimiento", values="v", aggfunc="sum")
    out = pd.DataFrame({"España": p["España"], "Resto UE": p["UE27_2020 sin España"],
                        "Resto del mundo": p["Extranjero"] - p["UE27_2020 sin España"]})
    return out.stack().rename("ecp").rename_axis(["e10", "sexo", "grupo"]).reset_index()


def raking(d: pd.DataFrame, obj: pd.DataFrame, it: int = 100) -> pd.Series:
    w = d.w.copy()
    m1 = obj.groupby(["grupo", "e10"]).ecp.sum()
    m2 = obj.groupby(["grupo", "sexo"]).ecp.sum()
    k1 = pd.MultiIndex.from_arrays([d.nacimiento3, d.e10])
    k2 = pd.MultiIndex.from_arrays([d.nacimiento3, d.sexo])
    for _ in range(it):
        f1 = (m1 / w.groupby([d.nacimiento3, d.e10]).sum()).reindex(k1).to_numpy()
        w = w * f1
        f2 = (m2 / w.groupby([d.nacimiento3, d.sexo]).sum()).reindex(k2).to_numpy()
        w = w * f2
        if np.nanmax(np.abs(f2 - 1)) < 1e-9:
            break
    return w


def quintil_inferior(d: pd.DataFrame, obj: pd.DataFrame) -> pd.Series:
    eq = d.HY020 / d.uc
    o = eq.sort_values(kind="mergesort").index
    acum = d.w.loc[o].cumsum() / d.w.sum()
    q1 = pd.Series(acum <= 0.2, index=o).reindex(d.index)
    w = d.w.copy()
    m = obj.groupby(["grupo", "e10"]).ecp.sum()
    for (g, e), ecp in m.items():
        cel = (d.nacimiento3 == g) & (d.e10 == e)
        gap = ecp - d.w[cel].sum()
        if gap <= 0:
            continue
        don = cel & q1 if (cel & q1).any() else cel
        w[don] = w[don] + gap * d.w[don] / d.w[don].sum()
    return w


def recalibracion(cf: Cifras) -> pd.DataFrame:
    ctas, perf, rat = f4.cuentas(2024), f4.perfil_sanitario(), f4.ratios_epf()
    d = f4.personas(2025)
    d["e10"] = (d.edad.clip(upper=80) // 10) * 10
    obj = ecp_2025()
    pesos = {"raking": raking(d, obj), "quintil inferior": quintil_inferior(d, obj)}
    filas = []
    for var, w in pesos.items():
        dv = d.assign(w=w)
        for comb in itertools.product([True, False], ["edad_sexo", "observado"], ["medio", "marginal"], ["hijo", "padres"],
                                      ["epf", "uniforme"], ["rentas", "persona"]):
            s = dict(zip(SUP, comb))
            rr = f4.resumen(f4.contribuciones(dv, ctas, perf, rat, s), ctas["pib"])
            for _, x in rr.iterrows():
                filas.append({"variante": var, **s, "grupo": x.grupo, "neta_pc": x.neta, "poblacion": x.poblacion})
    r = pd.DataFrame(filas)
    nat = r[r.grupo == "España"].set_index(["variante"] + SUP).neta_pc
    r["dif_nativos"] = r.neta_pc - r.set_index(["variante"] + SUP).index.map(nat).values
    # conjunto de nacidos fuera
    fu = r[r.grupo != "España"].groupby(["variante"] + SUP).apply(
        lambda x: pd.Series({"neta_pc": np.average(x.neta_pc, weights=x.poblacion), "poblacion": x.poblacion.sum()}),
        include_groups=False).reset_index().assign(grupo="nacidos fuera")
    fu["dif_nativos"] = fu.neta_pc - fu.set_index(["variante"] + SUP).index.map(nat).values
    r = pd.concat([r, fu], ignore_index=True)
    r.to_csv(C.O / "recalibracion_rejilla.csv", index=False, float_format="%.3f")
    base = pd.read_csv(OUT / "f4" / "rejilla.csv")
    es_p = np.logical_and.reduce([r[k] == v for k, v in f4.PRINCIPAL.items()])
    res = []
    for (var, g), x in r.groupby(["variante", "grupo"]):
        p = x[es_p[x.index]].iloc[0]
        fila = {"variante": var, "grupo": g, "neta_pc": p.neta_pc, "neta_min": x.neta_pc.min(), "neta_max": x.neta_pc.max(),
                "dif": p.dif_nativos, "dif_min": x.dif_nativos.min(), "dif_max": x.dif_nativos.max(),
                "dif_positivas": int((x.dif_nativos > 0).sum()), "poblacion": p.poblacion}
        if g in GR:
            b = base[base.grupo == g]
            pb = b[np.logical_and.reduce([b[k] == v for k, v in f4.PRINCIPAL.items()])].iloc[0]
            fila.update(neta_pc_f4=pb.neta_pc, dif_f4=pb.dif_nativos, poblacion_f4=pb.poblacion)
        res.append(fila)
    res = pd.DataFrame(res)
    res.to_csv(C.O / "recalibracion_resumen.csv", index=False, float_format="%.1f")
    k = {"raking": "RAKING", "quintil inferior": "Q1"}
    for _, x in res.iterrows():
        gk = x.grupo.replace(" ", "_")
        desc_v = ("pesos de la ECV ajustados a la ECP por grupo, edad y sexo (raking)" if x.variante == "raking" else
                  "población no cubierta por la ECV imputada con el perfil del quintil inferior de renta de su grupo y edad")
        cf.add(f"A3_B4_NETA_PC_{k[x.variante]}_{gk}", round(x.neta_pc, 0), "€ por persona y año",
               f"Contribución neta por persona, {x.grupo}, con {desc_v}: principal e intervalo de las 64 combinaciones; sensibilidad de "
               f"F4, que no la sustituye ({A3})", "C2", FUENTE, "2024", "España", x.grupo, ic_inf=round(x.neta_min, 0),
               ic_sup=round(x.neta_max, 0))
        if x.grupo != "España":
            cf.add(f"A3_B4_DIF_NAT_{k[x.variante]}_{gk}", round(x.dif, 0), "€ por persona y año",
                   f"Diferencia con los nacidos en España de la contribución neta por persona, {x.grupo}, con {desc_v}: principal e "
                   f"intervalo de las 64 combinaciones (positiva en {x.dif_positivas} de 64) ({A3})", "C2", FUENTE, "2024", "España",
                   x.grupo, ic_inf=round(x.dif_min, 0), ic_sup=round(x.dif_max, 0))
    pob = res[res.variante == "raking"].set_index("grupo")
    for g in ("Resto UE", "Resto del mundo"):
        cf.add(f"A3_B4_POB_ANADIDA_{g.replace(' ', '_')}", round((pob.loc[g, "poblacion"] - pob.loc[g, "poblacion_f4"]) / 1e6, 3),
               "millones de personas", f"Población que la recalibración a la ECP añade a la ECV 2025, nacidos en {g} ({A3})", "C1",
               "ECP y ECV (INE)", "2025", "España", g)
    return res


def factores_residencia() -> pd.DataFrame:
    c = pd.read_csv(PROC / "epa_celdas.csv.gz", dtype={"prov": str})
    c = c[(c.anio == 2025) & (c.origen_def == "nacimiento") & (c.grupo != "España") & (c.edad6 != "65+")]
    c["g3"] = np.where(c.grupo.isin(["UE-14", "UE-13 y otros de Europa"]), "Resto UE", "Resto del mundo")
    tot = c.groupby(["g3", "edad6"])[["ocu", "pob", "n_obs"]].sum()
    por = c[c.resid.isin(["0-4", "5-9", "10-19", "20+"])].groupby(["g3", "edad6", "resid"])[["ocu", "pob", "n_obs"]].sum()
    f = por.join(tot, rsuffix="_tot")
    f["tasa"], f["tasa_tot"] = f.ocu / f.pob, f.ocu_tot / f.pob_tot
    f["R"] = np.where(f.n_obs >= UMBRAL_CELDA, f.tasa / f.tasa_tot, 1.0)
    f.loc[f.n_obs < UMBRAL_CELDA, "tasa"] = np.nan
    f = f.reset_index()
    f.to_csv(C.O / "residencia_factores.csv", index=False, float_format="%.4f")
    return f


def _banda_edad(x: int) -> str | None:
    for lo, hi, k in ((16, 24, "16-24"), (25, 34, "25-34"), (35, 44, "35-44"), (45, 54, "45-54"), (55, 64, "55-64")):
        if lo <= x <= hi:
            return k
    return None


def _banda_res(y: int) -> str:
    return "0-4" if y < 5 else "5-9" if y < 10 else "10-19" if y < 20 else "20+"


def perfil_residencia(P: dict, g: str, a0: int, F: pd.DataFrame) -> dict:
    R = F[F.g3 == g].set_index(["edad6", "resid"]).R
    imm = P[g].copy()
    for x in range(a0, 101):
        b = _banda_edad(x)
        if b is None:
            continue
        r = R.get((b, _banda_res(x - a0)), 1.0)
        imm.loc[x, LAB] = imm.loc[x, LAB] * r
    return {**P, g: imm}


def ciclo_residencia(cf: Cifras) -> pd.DataFrame:
    F = factores_residencia()
    P, q = cv.perfiles(), cv.supervivencia()
    r_obs = cv.tasa_retorno()
    h0 = cv.riesgo_inicial(r_obs)
    cv.TRASLADO_BP["valor"] = cv.traslado_bienes()
    filas = []
    for a0, dto, bienes in itertools.product([0, 20, 30, 40, 50], [0.02, 0.03, 0.04], ["medio", "marginal"]):
        nat = cv.vida(a0, "España", P, q, "ninguno", 0.0, dto, bienes, r_obs, h0)["va_total"]
        for g, modo in itertools.product(["Resto UE", "Resto del mundo"], cv.MODOS):
            base = cv.vida(a0, g, P, q, modo, 0.0, dto, bienes, r_obs, h0)["va_total"]
            res = cv.vida(a0, g, perfil_residencia(P, g, a0, F), q, modo, 0.0, dto, bienes, r_obs, h0)["va_total"]
            filas.append({"grupo": g, "edad_llegada": a0, "retorno": modo, "descuento": dto, "bienes": bienes, "va_f4": base,
                          "va_residencia": res, "va_nativo": nat})
    v = pd.DataFrame(filas)
    v["dif_nat_f4"], v["dif_nat_residencia"] = v.va_f4 - v.va_nativo, v.va_residencia - v.va_nativo
    v.to_csv(C.O / "residencia_ciclo_vital.csv", index=False, float_format="%.0f")
    pr = (v.retorno == "decreciente") & (v.descuento == 0.03) & (v.bienes == "medio")
    for (g, a0), x in v.groupby(["grupo", "edad_llegada"]):
        p = x[pr[x.index]].iloc[0]
        gk = g.replace(" ", "_")
        cf.add(f"A3_B4_VA_RESID_{gk}_LLEGADA_{a0}", round(p.va_residencia / 1e3, 0), "miles de € (VA en 2024)",
               f"Valor actual de por vida de quien llega a los {a0} años, nacidos en {g}, con impuestos y cotizaciones del trabajo según "
               f"los años de residencia (tasa de empleo de la EPA por residencia; principal de F4 sin convergencia adicional; F4 da "
               f"{p.va_f4 / 1e3:.0f}); intervalo: 24 combinaciones de salida, descuento y bienes públicos ({A3})", "C2",
               "Perfiles M1 y EPA (INE)", "2024", "España", g, ic_inf=round(x.va_residencia.min() / 1e3, 0),
               ic_sup=round(x.va_residencia.max() / 1e3, 0))
        if a0 > 0:
            cf.add(f"A3_B4_VA_RESID_DIF_NAT_{gk}_LLEGADA_{a0}", round(p.dif_nat_residencia / 1e3, 0), "miles de € (VA)",
                   f"Diferencia con un nacido en España de la misma edad, llegada a los {a0}, nacidos en {g}, con el perfil por años de "
                   f"residencia (F4: {p.dif_nat_f4 / 1e3:.0f}); intervalo: 24 combinaciones ({A3})", "C2", "Perfiles M1 y EPA (INE)",
                   "2024", "España", g, ic_inf=round(x.dif_nat_residencia.min() / 1e3, 0),
                   ic_sup=round(x.dif_nat_residencia.max() / 1e3, 0))
    return v


def main() -> int:
    C.O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("a3_4_recalibracion_residencia", "src/m1/a3_4_recalibracion_residencia.py")
    recalibracion(cf)
    ciclo_residencia(cf)
    cf.escribir()
    print(f"a3_4_recalibracion_residencia: {len(cf.filas)} cifras")
    return 0


if __name__ == "__main__":
    sys.exit(main())
