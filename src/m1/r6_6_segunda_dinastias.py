"""M1 · Ronda 6, R6-M6, R6-M9 (dinastía nativa) y R6-M13 (IMV y elasticidades) (a posteriori, D23). Sin red.

R6-M6. La «segunda generación» de A4.1 es «nacido en España con al menos un progenitor nacido fuera» (no «los dos»). De las 381
observaciones, 150 tienen además un progenitor de nacionalidad extranjera; las otras 231 pueden ser hijos de emigrantes españoles
retornados. Se toma como principal el subgrupo con progenitor extranjero (A4_B1_*_SEGGEN_EXT, con intervalos) y se publican aquí las
brechas brutas de empleo de la segunda generación con capa C4 (en A4 figuraban como C1 con n = 381 y 150).

R6-M9. Dinastía nativa de comparación con la misma construcción que a4_10_dinastias: un nacido en España de 20 o 30 años, más sus
hijos (la mitad de la fecundidad por edad de las nativas de 2024, solo desde esa edad y mientras vive) y nietos, con el perfil de los
nacidos en España. La diferencia inmigrante − nativo de la dinastía no depende del signo mecánico del recién nacido (r > g) en la
misma medida que el nivel.

R6-M13. (a) IMV por cada 100 hogares con el denominador de hogares extranjeros escalado por el cociente entre los adultos extranjeros
de la ECP (18 y más, 2025) y los de la ECV 2025 ponderada (la ECV no cubre a toda la población extranjera empadronada); (b) subidas
salariales de A2.6 con elasticidades ε = 1 y 2 (en A2 solo 0,1-0,5).
Salidas: output/r6/dinastia_nativa.csv, imv_denominador.csv, elasticidades_altas.csv y cifras R6_M6_*, R6_M9_*, R6_M13_*.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a3_3_prestaciones as P3  # noqa: E402
import a4_10_dinastias as D10  # noqa: E402
import f4_ciclo_vital as CV  # noqa: E402
from comun import OUT, Cifras  # noqa: E402

O = OUT / "r6"
R6 = "a posteriori (ronda 6)"


def segunda_generacion(cf: Cifras) -> None:
    c = pd.read_csv(OUT / "cifras" / "a4_1_segunda_generacion.csv").set_index("id")
    n, n_ext = int(c.loc["A4_B1_N_SEGGEN", "valor"]), int(c.loc["A4_B1_N_SEGGEN_EXT", "valor"])
    cf.add("R6_M6_N_SEGGEN_SIN_EXT", n - n_ext, "observaciones",
           f"Nacidos en España con al menos un progenitor nacido fuera y ningún progenitor de nacionalidad extranjera (pueden ser hijos de "
           f"emigrantes españoles retornados), ECV 2011 y 2019 ({R6})", "C1", "ECV 2011 y 2019 (módulos de transmisión intergeneracional)",
           "2011 y 2019", "España", "segunda generación")
    for k, g in (("SEGGEN", "segunda generación (al menos un progenitor nacido fuera)"),
                 ("SEGGEN_EXT", "segunda generación con progenitor de nacionalidad extranjera")):
        r = c.loc[f"A4_B1_EMPLEO_{k}_BRUTO"]
        cf.add(f"R6_M6_EMPLEO_{k}_BRUTO", float(r.valor), "pp",
               f"Diferencia bruta de tasa de empleo con los nacidos en España de padres nacidos en España, {g}; capa C4 (muestra pequeña, "
               f"definición de A4.1) en lugar de C1 ({R6})", "C4", "ECV 2011 y 2019", "2011 y 2019", "España", g,
               ic_inf=float(r.ic_inf), ic_sup=float(r.ic_sup))


def dinastia_nativa(cf: Cifras) -> pd.DataFrame:
    P, q = CV.perfiles(), CV.supervivencia()
    r_obs = CV.tasa_retorno()
    h0 = CV.riesgo_inicial(r_obs)
    CV.TRASLADO_BP["valor"] = CV.traslado_bienes()
    r = pd.read_csv(CV.O / "neta_por_grupo_2024.csv")
    saldo = float(np.average(r.neta, weights=r.poblacion))
    f = D10.tasas_fecundidad()
    d10 = pd.read_csv(OUT / "a4" / "dinastias.csv")
    filas = []
    for a0 in (20, 30):
        for dto in (0.03, 0.02):
            for equil in (False, True):
                aj = -saldo if equil else 0.0
                G = (1 + D10.CREC) / (1 + dto)
                ind = CV.vida(a0, "España", P, q, "ninguno", 0.0, dto, "medio", 0.0, 0.0, crec=D10.CREC, ajuste_pc=aj)["va_total"]
                pres = D10.presencia(a0, "España", q, "ninguno", r_obs, h0)
                hijos = {x: 0.5 * f["España"][x] * pres[x] for x in range(max(a0, 15), 50)}
                fac = sum(h * G ** (x - a0) for x, h in hijos.items())
                sh = D10.presencia(0, "España", q, "ninguno", r_obs, h0)
                nietos = sum(0.5 * f["España"][z] * sh[z] * G ** z for z in range(15, 50))
                vh = D10.va_desc("nativo", "España", P, q, dto, aj, 0.0)
                nat = ind + fac * (vh + nietos * vh)
                pres_ = "equilibrado" if equil else "con déficit"
                for _, x in d10[(d10.edad_llegada == a0) & (d10.descuento == dto) & (d10.presupuesto == pres_)].iterrows():
                    filas.append({"grupo": x.grupo, "edad": a0, "descuento": dto, "presupuesto": pres_, "fecundidad": x.fecundidad,
                                  "perfil_descendientes": x.perfil_descendientes, "va_ind_nativo": ind,
                                  "hijos_nativo": sum(hijos.values()), "va_din_nativo": nat, "va_din_inmigrante": x.va_dinastico,
                                  "dif_din": x.va_dinastico - nat, "dif_ind": x.va_individual - ind})
    v = pd.DataFrame(filas)
    v.to_csv(O / "dinastia_nativa.csv", index=False, float_format="%.2f")
    pid = {"nativo": "NATIVO", "segunda generación con progenitor extranjero": "SEGGEN_EXT", "desfavorable": "DESFAV"}
    fu = "Perfiles M1 (ECV, cuentas de las AAPP), MNP y ECP; supuestos de A4.10"
    for (a0, pres_), x in v.groupby(["edad", "presupuesto"]):
        eq = "EQ" if pres_ == "equilibrado" else "DEF"
        b = x[(x.descuento == 0.03)].iloc[0]
        todos_n = x.drop_duplicates(["descuento"])
        cf.add(f"R6_M9_VA_DIN_NATIVO_{a0}_{eq}", round(b.va_din_nativo / 1e3, 0), "miles de € (VA)",
               f"Valor dinástico de un nacido en España de {a0} años (él, hijos y nietos con el perfil nativo y la fecundidad de las "
               f"nativas), {pres_}, descuento 3 %; intervalo: descuento 2-3 % ({R6})", "C4", fu, "2024", "España", "España",
               ic_inf=round(todos_n.va_din_nativo.min() / 1e3, 0), ic_sup=round(todos_n.va_din_nativo.max() / 1e3, 0))
        for g, y in x.groupby("grupo"):
            gid = g.replace(" ", "_")
            for perfil, k in pid.items():
                z = y[y.perfil_descendientes == perfil]
                p = z[(z.descuento == 0.03) & (z.fecundidad == "grupo")].iloc[0]
                cf.add(f"R6_M9_DIF_DIN_{gid}_{a0}_{eq}_{k}", round(p.dif_din / 1e3, 0), "miles de € (VA)",
                       f"Diferencia entre el valor dinástico de quien llega a los {a0} años nacido en {g} (descendientes con perfil "
                       f"«{perfil}») y el de un nacido en España de la misma edad, {pres_}; intervalo: descuento 2-3 % y fecundidad del "
                       f"grupo o de las nativas ({R6})", "C4", fu, "2024", "España", g,
                       ic_inf=round(z.dif_din.min() / 1e3, 0), ic_sup=round(z.dif_din.max() / 1e3, 0))
    return v


def imv_denominador(cf: Cifras) -> pd.DataFrame:
    d = P3.cargar_ecv()
    ad = d[d.edad >= 18]
    ecv_ext = float(ad.loc[(ad.nacionalidad3 != "España") & ad.nacionalidad3.notna(), "DB090"].sum())
    t = pd.read_csv(OUT / "a4" / "delincuencia_tasas_adultos.csv")
    ecp_ext = float(t[(t.anio == 2025) & (t.nac == "extranjera")].poblacion_18.iloc[0])
    k = ecp_ext / ecv_ext
    h = pd.read_csv(OUT / "a3" / "imv_hogares.csv")
    h["factor"] = k
    h["por100_ext_escalado"] = 100 * h.titulares_ext / (h.hogares_ext * k)
    h["por100_esp"] = 100 * h.titulares_esp / h.hogares_esp
    h.to_csv(O / "imv_denominador.csv", index=False, float_format="%.3f")
    lo, hi = sorted(h.por100_ext_escalado)
    cf.add("R6_M13_IMV_FACTOR_ECP_ECV", round(k, 3), "razón",
           f"Adultos de 18 y más de nacionalidad extranjera en la ECP 2025 ({ecp_ext / 1e6:.2f} M) sobre los de la ECV 2025 ponderada "
           f"({ecv_ext / 1e6:.2f} M) ({R6})", "C2", "INE, ECP (tabla 56947) y ECV 2025", "2025", "España", "extranjeros")
    cf.add("R6_M13_IMV_POR100_HOGARES_EXT_ESCALADO", round((lo + hi) / 2, 1), "por cada 100 hogares",
           f"Titulares del IMV de nacionalidad extranjera por cada 100 hogares extranjeros, con los hogares de la ECV escalados por el "
           f"cociente ECP/ECV de adultos extranjeros; intervalo: las dos definiciones del hogar (supuesto: el tamaño medio de los hogares "
           f"no cubiertos es el de los cubiertos) ({R6})", "C2", "INSS, dosier del IMV (octubre de 2026); ECV 2025; ECP",
           "2026-10 y 2025", "España", "extranjeros", ic_inf=round(lo, 1), ic_sup=round(hi, 1))
    return h


def elasticidades(cf: Cifras) -> pd.DataFrame:
    e = pd.read_csv(OUT / "a2" / "escenarios_salariales.csv").drop_duplicates(["sector", "theta"])
    filas = []
    for _, r in e.iterrows():
        for eps in (1.0, 2.0):
            filas.append({"sector": r.sector, "etiqueta": r.etiqueta, "theta": r.theta, "epsilon": eps,
                          "aumento_oferta_nativa": r.aumento_oferta_nativa,
                          "subida_salario_relativo_pct": 100 * ((1 + r.aumento_oferta_nativa) ** (1 / eps) - 1),
                          "extrapolacion": r.aumento_oferta_nativa > 0.25})
    v = pd.DataFrame(filas)
    v.to_csv(O / "elasticidades_altas.csv", index=False, float_format="%.3f")
    for eps in (1.0, 2.0):
        x = v[(v.epsilon == eps) & (v.theta == 1.0)]
        cf.add(f"R6_M13_A2_SUBIDA_T100_E{int(eps * 100)}_MAX", round(float(x.subida_salario_relativo_pct.max()), 0), "%",
               f"Mayor subida del salario relativo, entre las 5 ramas de A2.6, para que la oferta nativa cubra el 100 % de los ocupados nacidos "
               f"fuera con elasticidad ε = {eps:g} (supuesto; en A2 solo 0,1-0,5); mínimo: {x.subida_salario_relativo_pct.min():.0f} % ({R6})",
               "C4", "EPA; supuestos de docs/ampliacion_a2.md", "2025", "España", "todos",
               ic_inf=round(float(x.subida_salario_relativo_pct.min()), 0), ic_sup=round(float(x.subida_salario_relativo_pct.max()), 0))
        y = v[(v.epsilon == eps) & (v.theta == 0.25)]
        cf.add(f"R6_M13_A2_SUBIDA_T25_E{int(eps * 100)}_MAX", round(float(y.subida_salario_relativo_pct.max()), 0), "%",
               f"Mayor subida del salario relativo, entre las 5 ramas de A2.6, para cubrir el 25 % de los ocupados nacidos fuera con ε = {eps:g} "
               f"({R6})", "C4", "EPA; supuestos de docs/ampliacion_a2.md", "2025", "España", "todos",
               ic_inf=round(float(y.subida_salario_relativo_pct.min()), 0), ic_sup=round(float(y.subida_salario_relativo_pct.max()), 0))
    return v


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("r6_6_segunda_dinastias", "src/m1/r6_6_segunda_dinastias.py")
    segunda_generacion(cf)
    v = dinastia_nativa(cf)
    h = imv_denominador(cf)
    e = elasticidades(cf)
    cf.escribir()
    pd.set_option("display.width", 250)
    b = v[(v.descuento == 0.03) & (v.fecundidad == "grupo")]
    print(b.assign(**{c: (b[c] / 1e3).round(0) for c in ["va_ind_nativo", "va_din_nativo", "va_din_inmigrante", "dif_din", "dif_ind"]})
          .drop(columns=["descuento", "fecundidad"]).to_string())
    print(h.to_string())
    print(e.pivot_table(index=["etiqueta", "theta"], columns="epsilon", values="subida_salario_relativo_pct").round(0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
