"""M1-A4 · Bloque 8 (a posteriori): servicios públicos, aporte (docs/ampliacion_a4.md, 8).

(a) Financiación: ingresos públicos imputados por persona y figura (IRPF y cotizaciones del trabajador, cotizaciones del empleador, IVA,
especiales, IBI, sociedades y capital, resto), del principal de F4, en tres niveles (bruto; edad y sexo; además estudios y región),
nacidos fuera menos nacidos en España (C2 bruto, C4 ajustado).
(b) Trabajo en los servicios: peso de los nacidos fuera entre los ocupados de la rama 8 de la EPA (Administración pública, educación,
sanidad y servicios sociales: la EPA pública da la rama a un dígito y no separa sanidad de educación; se dice) y de la rama 9 (otros
servicios, que incluye el empleo doméstico sin poder aislarlo), 2005-2025, desde los agregados de F2 (data/processed/epa_sectores);
peso de los extranjeros (nacionalidad: la EES no trae país de nacimiento) entre los asalariados de las secciones P (educación) y Q
(sanidad y servicios sociales) de la Encuesta de Estructura Salarial 2010-2022 y su diferencia salarial en esas secciones en tres
niveles (bruto; edad y sexo; además estudios y gran región NUTS1), con pesos y EE agrupados por establecimiento.
(c) Razón entre el peso de los nacidos fuera como trabajadores de la rama 8 (EPA 2024) y como usuarios: su peso en la población (ECP) y
su peso en el coste imputado de sanidad, educación y protección social en especie (F4, 2024). Contabilidad, no contrafactual: no dice
qué pasaría con la oferta sin ellos.
NO ESTIMABLE: afiliados extranjeros al Sistema Especial de Empleados de Hogar y afiliación por división CNAE 86-88 (los ficheros de la
Seguridad Social respondieron «acceso denegado» a la descarga automática el 07-12-2026; no se intenta sortear).
Salidas: output/a4/aporte_*.csv y cifras A4_B8_*.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a4_7_servicios_consumo as B7  # noqa: E402
import a4_comun as C  # noqa: E402
import econ  # noqa: E402
import f4_fiscal as F  # noqa: E402
from comun import OUT, PROC, UMBRAL_CELDA, Cifras  # noqa: E402

ING = {"irpf_cotiz_trab": "IRPF y cotizaciones del trabajador", "cotiz_empresa": "cotizaciones del empleador", "iva": "IVA",
       "especiales": "impuestos especiales", "vivienda_ibi": "IBI e impuestos sobre la vivienda",
       "sociedades_capital": "impuestos sobre sociedades y el capital", "otros_ingresos": "resto de ingresos públicos",
       "ingresos": "ingresos públicos imputados totales"}
FUENTE_F4 = "ECV 2025, EPF, ENSE (INE) y cuentas de las AAPP (Eurostat)"
NID = {"bruto": "BRUTO", "edad y sexo": "EDADSEXO", "completo": "COMPLETO"}


def epa_ramas() -> pd.DataFrame:
    s = pd.read_csv(PROC / "epa_sectores.csv.gz", dtype={"sector": str})
    s = s[s.anio <= 2025]
    s["fuera"] = s.grupo != "España"
    g = s.groupby(["anio", "sector", "fuera"]).agg(ocu=("ocu", "sum"), n=("n_obs", "sum")).unstack("fuera")
    t = pd.DataFrame({"ocu_fuera": g[("ocu", True)], "ocu_total": g[("ocu", True)] + g[("ocu", False)], "n_fuera": g[("n", True)]})
    t["peso_fuera"] = 100 * t.ocu_fuera / t.ocu_total
    tot = s.groupby(["anio", "fuera"]).ocu.sum().unstack()
    t = t.reset_index()
    t["peso_fuera_economia"] = t.anio.map(100 * tot[True] / (tot[True] + tot[False]))
    t.loc[t.n_fuera < UMBRAL_CELDA, "peso_fuera"] = np.nan
    return t


def ees() -> tuple[pd.DataFrame, pd.DataFrame]:
    e = pd.read_csv(PROC / "ees.csv.gz")
    pq = e[e.cnace.isin(["P", "Q"])]
    peso = pq.groupby(["anio", "cnace"]).apply(lambda x: pd.Series({"peso_extranjeros": 100 * np.average(x.extranjero, weights=x.factor),
                                                                    "n_extranjeros": int(x.extranjero.sum())}), include_groups=False)
    tot = e.groupby("anio").apply(lambda x: 100 * np.average(x.extranjero, weights=x.factor), include_groups=False)
    peso = peso.reset_index()
    peso["peso_extranjeros_todas"] = peso.anio.map(tot)
    x = pq[pq.anio == 2022].dropna(subset=["salario_hora", "factor", "edad", "estudios", "nuts1"]).copy()
    x["ly"] = np.log(x.salario_hora.clip(lower=1))
    x["es"] = x.edad.astype(str) + "|" + x.sexo
    G = x.extranjero.astype(float).to_numpy()[:, None]
    dm = {k: pd.get_dummies(x[k].astype(str), drop_first=True).to_numpy(float) for k in ("es", "estudios", "nuts1", "cnace")}
    c = np.ones((len(x), 1))
    filas = []
    for nivel, X in (("bruto", np.hstack([c, G, dm["cnace"]])), ("edad y sexo", np.hstack([c, G, dm["cnace"], dm["es"]])),
                     ("completo", np.hstack([c, G, dm["cnace"], dm["es"], dm["estudios"], dm["nuts1"]]))):
        r = econ.ols(x.ly.to_numpy(), X, x.establecimiento.to_numpy(), x.factor.to_numpy(float))
        filas.append({"nivel_ajuste": nivel, "brecha_log": r["b"][1], "ee": r["se"][1], "n_extranjeros": int(G.sum()), "n": len(x)})
    return peso, pd.DataFrame(filas)


def main() -> int:
    C.O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("a4_8_servicios_aporte", "src/m1/a4_8_servicios_aporte.py")
    # (a) financiación
    perf, rat, ctas, d = F.perfil_sanitario(), F.ratios_epf(), F.cuentas(2024), F.personas(2025)
    c = F.contribuciones(d, ctas, perf, rat, F.PRINCIPAL)
    x = pd.DataFrame({"grupo": d.nacimiento3, "w": d.w, "hid": d.hid, "edad": d.edad, "DB040": d.DB040, "educ": B7.educ(d),
                      "es": (d.edad.clip(upper=85) // 5 * 5).astype(int).astype(str) + "|" + d.sexo})
    x = x[x.w > 0]
    for k in ING:
        x[k] = c.loc[x.index, k if k == "ingresos" else f"ing_{k}"]
    fin = pd.DataFrame([f for k in ING if k != "otros_ingresos" for f in B7.tres_niveles(x, k)])
    fin.to_csv(C.O / "aporte_financiacion_tres_niveles.csv", index=False, float_format="%.3f")
    for _, r in fin.iterrows():
        cf.add(f"A4_B8_ING_{r.variable.upper()}_{r.grupo.replace(' ', '_')}_{NID[r.nivel_ajuste]}", round(r.dif, 0), "€ por persona y año",
               f"{ING[r.variable].capitalize()} imputados por persona, nacidos en {r.grupo} menos nacidos en España, {r.nivel_ajuste} "
               f"(principal de F4; grupo {r.media_grupo:.0f} €, nativos {r.media_nativos:.0f} €; IC 95 % por hogares) ({C.A4})",
               "C2" if r.nivel_ajuste == "bruto" else "C4", FUENTE_F4, "2024", "España", r.grupo, nivel_ajuste=r.nivel_ajuste,
               ic_inf=round(r.dif - 1.96 * r.ee, 0), ic_sup=round(r.dif + 1.96 * r.ee, 0))
    # (b) trabajo en los servicios
    t = epa_ramas()
    t.to_csv(C.O / "aporte_epa_ramas.csv", index=False, float_format="%.3f")
    for rama, nom in (("8", "Administración pública, educación, sanidad y servicios sociales (rama 8 de la EPA)"),
                      ("9", "otros servicios, empleo doméstico incluido (rama 9 de la EPA)")):
        for a in (2005, 2015, 2025):
            v = t[(t.sector == rama) & (t.anio == a)].iloc[0]
            cf.add(f"A4_B8_EPA_RAMA{rama}_PESO_FUERA_{a}", round(v.peso_fuera, 1), "% de los ocupados",
                   f"Peso de los nacidos fuera entre los ocupados de {nom}, {a} (en el conjunto de la economía: {v.peso_fuera_economia:.1f} %) "
                   f"({C.A4})", "C1", "EPA (INE, microdatos; agregados de F2)", str(a), "España", "nacidos fuera")
    peso, br = ees()
    peso.to_csv(C.O / "aporte_ees_peso.csv", index=False, float_format="%.3f")
    br.to_csv(C.O / "aporte_ees_brecha_pq.csv", index=False, float_format="%.5f")
    for _, v in peso.iterrows():
        if v.anio not in (2010, 2022):
            continue
        cf.add(f"A4_B8_EES_{v.cnace}_PESO_EXTRANJEROS_{v.anio}", round(v.peso_extranjeros, 1), "% de los asalariados",
               f"Peso de los extranjeros entre los asalariados de la sección {v.cnace} ({'educación' if v.cnace == 'P' else 'sanidad y servicios sociales'}) "
               f"de la CNAE, {v.anio} (todas las secciones: {v.peso_extranjeros_todas:.1f} %; n muestral de extranjeros = {v.n_extranjeros}) ({C.A4})",
               "C1", "Encuesta de Estructura Salarial (INE, microdatos)", str(v.anio), "España", "extranjeros (nacionalidad)")
    for _, r in br.iterrows():
        cf.add(f"A4_B8_EES_PQ_BRECHA_{NID[r.nivel_ajuste]}", round(100 * (np.exp(r.brecha_log) - 1), 1), "%",
               f"Diferencia del salario por hora de los asalariados extranjeros frente a los españoles en educación y sanidad y servicios "
               f"sociales (secciones P y Q, con efecto fijo de sección), {r.nivel_ajuste} (n extranjeros = {r.n_extranjeros}; IC 95 % por "
               f"establecimiento) ({C.A4})", "C1" if r.nivel_ajuste == "bruto" else "C4", "Encuesta de Estructura Salarial 2022 (INE)",
               "2022", "España", "extranjeros (nacionalidad)", nivel_ajuste=r.nivel_ajuste,
               ic_inf=round(100 * (np.exp(r.brecha_log - 1.96 * r.ee) - 1), 1), ic_sup=round(100 * (np.exp(r.brecha_log + 1.96 * r.ee) - 1), 1))
    # (c) razón trabajadores / usuarios
    trab = float(t[(t.sector == "8") & (t.anio == 2024)].peso_fuera.iloc[0])
    ecp = pd.read_csv(OUT / "f3" / "poblacion_ecp_nacional.csv").set_index("anio")
    pob = float(100 * ecp.loc[2025, "Extranjero"] / ecp.loc[2025, "Total"]) if "Total" in ecp else np.nan
    x["coste_servicios"] = c.loc[x.index, ["gas_sanidad", "gas_educacion", "gas_prot_social_especie"]].sum(axis=1)
    fu = x.grupo != "España"
    uso = float(100 * (x.coste_servicios * x.w)[fu].sum() / (x.coste_servicios * x.w).sum())
    pob_ecv = float(100 * x.w[fu].sum() / x.w.sum())
    pd.DataFrame([{"peso_trabajadores_rama8_2024": trab, "peso_poblacion_ecp_2025": pob, "peso_poblacion_ecv": pob_ecv,
                   "peso_coste_servicios_especie": uso}]).to_csv(C.O / "aporte_razon_trabajo_uso.csv", index=False, float_format="%.3f")
    cf.add("A4_B8_PESO_COSTE_SERV_ESPECIE_FUERA", round(uso, 1), "% del coste", "Peso de los nacidos fuera en el coste imputado de sanidad, "
           f"educación y protección social en especie (principal de F4; su peso en la población de la ECV: {pob_ecv:.1f} %) ({C.A4})", "C2",
           FUENTE_F4, "2024", "España", "nacidos fuera")
    cf.add("A4_B8_RAZON_TRABAJO_USO", round(trab / uso, 2), "razón", "Razón entre el peso de los nacidos fuera entre los ocupados de la "
           f"rama 8 de la EPA en 2024 ({trab:.1f} %) y su peso en el coste imputado de sanidad, educación y protección social en especie "
           f"({uso:.1f} %): contabilidad, no contrafactual ({C.A4})", "C2", "EPA y " + FUENTE_F4, "2024", "España", "nacidos fuera")
    cf.escribir()
    print(fin.pivot_table(index=["variable", "grupo"], columns="nivel_ajuste", values="dif").round(0).to_string())
    print(t[t.sector.isin(["8", "9"]) & t.anio.isin([2005, 2015, 2024, 2025])].round(1).to_string())
    print(peso.round(1).to_string())
    print(br.round(4).to_string())
    print("trab", trab, "uso", uso, "pob_ecv", pob_ecv, "pob", pob)
    return 0


if __name__ == "__main__":
    sys.exit(main())
