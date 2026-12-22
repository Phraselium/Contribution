"""M1 · Ronda 10 (a posteriori, D28, 22-12-2026): cifras de las correcciones de mensaje aprobadas por el autor. Sin red y sin microdatos: solo
recuentos, extremos y aritmética sobre CSV versionados. Ninguna cifra existente cambia; las nuevas llevan ids R10_*.

M1  Variantes de P1-H1 con conjunto AKM0 acotado: número y envolvente (output/f5/multiverso_p1.csv, F5_P1_H1_NACIONALIDAD y F5X_CREC_H1).
M2  Combinaciones con contribución neta positiva por convención de bienes públicos: coste medio y marginal cero (output/f4/rejilla.csv) y
    congestión (output/r6/bootstrap_congestion.csv).
M3  Diferencia a igual edad y sexo por estimando y convención (output/r6/conciliacion_estandarizacion.csv).
M5  Descomposición de la tasa de condenados solo con la serie homogénea, 2016-2025 (el INE advierte de la ruptura de 2016).
M6  Cociente de condenados a igual edad y sexo si la población del denominador se toma uno o dos años antes: la condena se inscribe después
    del delito y una población que crece deprisa engorda antes el denominador que el numerador. El desfase se aplica al total de cada
    nacionalidad, no por edad.
M8  Umbral de signo φ*: cuánto gasto colectivo (bienes puros y servicios repartidos por persona) tendría que causar un nacido fuera, con el
    de un nativo = 1, para anular la diferencia. Con N_n nativos, N_f nacidos fuera, gasto G y peso x, la diferencia respecto a x = 1 cambia en
    a·G·(1 − x)/(N_n + x·N_f), con a despejado de la rejilla en cada combinación (a = 1 con los hijos como nativos). La fórmula tiene
    que reproducir los puntos publicados de la congestión (peso 2 en los servicios), y el script falla si no lo hace.
M9  Límite del estadístico AKM0 cuando el efecto crece sin límite (P1-E1): si es menor que el valor crítico, ningún tamaño de efecto se rechaza
    con seguridad y no hay efecto mínimo detectable con esa inferencia.
D-5 Peso de los delitos violentos en sentido amplio (homicidio, lesiones, libertad, torturas e integridad, libertad sexual y robo con
    violencia) entre los delitos de los condenados, por nacionalidad (INE, tabla 49050).
Salidas: output/r10/*.csv y output/cifras/r10_1_mensaje.csv.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import OUT, RAW, Cifras  # noqa: E402
from r8_1_saber import descomponer  # noqa: E402

O = OUT / "r10"
R10 = "a posteriori (ronda 10)"
FUENTE_F4 = "ECV 2025, EPF, ENSE (INE) y cuentas de las AAPP (Eurostat)"
CLAVE = ["calibrar", "sanidad", "educ_hijos", "indirectos", "capital"]
CONV = {"medio": "a coste medio", "marginal": "a coste marginal cero para los nacidos fuera", "congestion": "a coste medio y servicios "
        "congestionables con coste doble"}
CRIT = float(chi2.ppf(0.95, 1))


def m1_empleo(cf: Cifras, cc: pd.DataFrame) -> None:
    m = pd.read_csv(OUT / "f5" / "multiverso_p1.csv")
    m = m[(m.hipotesis == "P1-H1") & m.akm0_acotado]
    filas = [{"variante": r.variante, "b": r.b, "inf": r.akm0_inf, "sup": r.akm0_sup} for r in m.itertuples()]
    filas += [{"variante": n, "b": cc.valor[i], "inf": cc.ic_inf[i], "sup": cc.ic_sup[i]}
              for n, i in (("nacionalidad", "F5_P1_H1_NACIONALIDAD"), ("shocks en tasas de crecimiento", "F5X_CREC_H1"))]
    t = pd.DataFrame(filas)
    t.to_csv(O / "p1_h1_variantes_acotadas.csv", index=False, float_format="%.4f")
    com = ("padrón, ECP, EPA (INE)", "2005-2022", "50 provincias", "nacidos en España")
    ids = {'{"suelo": true}': "SUELO", '{"excluir_ue14": true}': "SIN_UE14", '{"tratamiento": "todas"}': "TODAS_EDADES",
           "nacionalidad": "NACIONALIDAD", "shocks en tasas de crecimiento": "CRECIMIENTO"}
    for x in t.itertuples():
        cf.add(f"R10_M1_H1_{ids[x.variante]}", round(x.b, 2), "pp por pp", f"P1-H1, variante con conjunto AKM0 acotado: {x.variante} ({R10})", "C4", *com,
               clasificacion="ASOCIACIÓN", ic_inf=round(x.inf, 2), ic_sup=round(x.sup, 2))
    cf.add("R10_M1_H1_N_ACOTADAS", len(t), "variantes", "P1-H1: variantes (nacionalidad, sensibilidad del multiverso y tasas de crecimiento) cuyo "
           f"conjunto AKM0 está acotado ({R10})", "C4", *com, clasificacion="ASOCIACIÓN")
    cf.add("R10_M1_H1_ENVOLVENTE", float(cc.valor["F5_P1_H1_beta"]), "pp por pp",
           f"P1-H1: estimación principal (conjunto no acotado) y, como intervalo, la envolvente de los conjuntos AKM0 de las {len(t)} variantes "
           f"acotadas ({R10})", "C4", *com, clasificacion="ASOCIACIÓN", ic_inf=round(t.inf.min(), 2), ic_sup=round(t["sup"].max(), 2))


def m2_convenciones(cf: Cifras) -> None:
    r = pd.read_csv(OUT / "f4" / "rejilla.csv")
    r["masa"] = r.neta_pc * r.poblacion
    f = r[r.grupo != "España"].groupby([*CLAVE, "bienes"])[["masa", "poblacion"]].sum().reset_index()
    f["punto"], f["grupo"] = f.masa / f.poblacion, "nacidos fuera"
    t = pd.concat([f, r[r.grupo != "España"].rename(columns={"neta_pc": "punto"})])[["grupo", "bienes", "punto"]].rename(columns={"bienes": "conv"})
    c = pd.read_csv(OUT / "r6" / "bootstrap_congestion.csv")
    t = pd.concat([t, c[c.medida == "neta_pc"][["grupo", "punto"]].assign(conv="congestion")])
    q = t.groupby(["grupo", "conv"]).punto.agg(positivas=lambda s: int((s > 0).sum()), n="size", minimo="min", maximo="max").reset_index()
    q.to_csv(O / "neta_positiva_por_convencion.csv", index=False, float_format="%.2f")
    for x in q.itertuples():
        cf.add(f"R10_M2_POS_{x.grupo.replace(' ', '_')}_{x.conv.upper()}", x.positivas, "combinaciones",
               f"Combinaciones (de {x.n}) con contribución neta positiva, {x.grupo}, con bienes públicos {CONV[x.conv]}; de {x.minimo:.0f} a "
               f"{x.maximo:.0f} € por persona ({R10})", "C2", FUENTE_F4, "2024", "España", x.grupo)


def m3_estimandos(cf: Cifras) -> None:
    d = pd.read_csv(OUT / "r6" / "conciliacion_estandarizacion.csv")
    nom = {"mco": "MCO con efectos de edad × sexo", "estr_grupo": "estructura por edad y sexo del propio grupo"}
    alias = {e: ("mco" if e == "mco" else "estr_grupo") for e in d.estimando.unique() if e != "directa"}
    q = d[d.estimando != "directa"].assign(e=lambda z: z.estimando.map(alias)).groupby(["grupo", "e", "bienes"]).dif.agg(
        ["min", "max", lambda s: int((s > 0).sum())]).reset_index()
    q.columns = ["grupo", "e", "bienes", "min", "max", "positivas"]
    q.to_csv(O / "estimandos_por_convencion.csv", index=False, float_format="%.1f")
    pr = d[d.calibrar & (d.sanidad == "edad_sexo") & (d.educ_hijos == "hijo") & (d.indirectos == "epf") & (d.capital == "rentas")]
    for x in q.itertuples():
        p = pr[(pr.grupo == x.grupo) & (pr.bienes == x.bienes) & (pr.estimando.map(alias) == x.e)].dif.iloc[0]
        cf.add(f"R10_M3_{x.e.upper()}_{x.bienes.upper()}_{x.grupo.replace(' ', '_')}", round(p, 0), "€ por persona y año",
               f"Diferencia con los nacidos en España a igual edad y sexo ({nom[x.e]}), nacidos en {x.grupo}, bienes públicos {CONV[x.bienes]}: "
               f"principal y rango de 32 combinaciones ({x.positivas} positivas) ({R10})", "C4", FUENTE_F4, "2024", "España", x.grupo,
               nivel_ajuste="edad y sexo", ic_inf=round(x.min, 0), ic_sup=round(x.max, 0))


def m5_m6_condenados(cf: Cifras) -> None:
    d = pd.read_csv(OUT / "a4" / "delincuencia_tasas_adultos.csv")
    fuente = "INE, Estadística de la Población Condenada Adulta y ECP"
    x = descomponer(d, 2016, 2025)
    for k, n in (("dtotal", "cambio de la tasa total"), ("comp", "parte por el mayor peso de los extranjeros en la población adulta"),
                 ("esp", "parte por la tasa de los españoles"), ("ext", "parte por la tasa de los extranjeros")):
        cf.add(f"R10_M5_{k.upper()}_2016_2025", round(x[k], 2), "por 1.000 adultos",
               f"Tasa total de condenados, 2016-2025 (serie homogénea según el INE): {n}; descomposición de Shapley ({R10})", "C2", fuente,
               "2016-2025", "España", "todos")
    s = pd.read_csv(OUT / "r6" / "delincuencia_serie.csv").set_index("anio").cociente_est
    p = d[d.nac.isin(["española", "extranjera"])].pivot(index="anio", columns="nac", values="poblacion_18")
    raz = p.extranjera / p["española"]
    t = pd.DataFrame({f"desfase_{k}": s * raz / raz.shift(k) for k in (0, 1, 2)})
    t.to_csv(O / "condenados_denominador_desfasado.csv", float_format="%.4f")
    for k in (0, 1, 2):
        for et, a, b in (("2015_2019", 2015, 2019), ("2023_2025", 2023, 2025)):
            cf.add(f"R10_M6_COCIENTE_DESF{k}_{et}", round(float(t.loc[a:b, f"desfase_{k}"].mean()), 2), "razón",
                   f"Cociente de condenados extranjeros/españoles a igual edad y sexo, media de {a}-{b}, con la población de cada nacionalidad "
                   f"de {k} años antes en el denominador ({R10})", "C2", fuente, f"{a}-{b}", "España", "nacionalidad extranjera",
                   nivel_ajuste="edad y sexo")


def m8_umbrales(cf: Cifras) -> None:
    n = pd.read_csv(OUT / "f4" / "neta_por_grupo_2024.csv").set_index("grupo")
    nn, nf = n.poblacion["España"], n.poblacion.drop("España").sum()
    puros, serv = ((n[c] * n.poblacion).sum() for c in ("gas_bienes_publicos_puros", "gas_resto_servicios"))
    b = pd.read_csv(OUT / "a4" / "bootstrap_combinaciones.csv")
    c = pd.read_csv(OUT / "r6" / "bootstrap_congestion.csv")
    filas = []
    for med in ("dif_nat", "dif_nat_est"):
        for g in ("Resto UE", "Resto del mundo"):
            u = b[(b.medida == med) & (b.grupo == g)].pivot_table(index=CLAVE, columns="bienes", values="punto")
            cong = c[(c.medida == med) & (c.grupo == g)].set_index(CLAVE).punto
            a = (u.marginal - u.medio) / (puros / nn)
            error = float((u.medio - a * serv / (nn + 2 * nf) - cong).abs().max())
            if error > 1:
                raise ValueError(f"la fórmula del umbral no reproduce la congestión publicada ({med}, {g}: {error:.1f} €)")
            # medio + a·G·(1 − φ)/(N_n + φ·N_f) = 0, con G = todo el gasto colectivo
            k = u.medio / (a * (puros + serv))
            fi = (1 + k * nn) / (1 - k * nf)
            filas += [dict(zip(CLAVE, i), medida=med, grupo=g, umbral=v) for i, v in fi.items()]
    t = pd.DataFrame(filas)
    t.to_csv(O / "umbrales_signo.csv", index=False, float_format="%.4f")
    for (med, g), x in t.groupby(["medida", "grupo"]):
        p = x[x.calibrar & (x.sanidad == "edad_sexo") & (x.educ_hijos == "hijo") & (x.indirectos == "epf") & (x.capital == "rentas")].umbral.iloc[0]
        niv = "edad y sexo" if med.endswith("est") else "bruto"
        cf.add(f"R10_M8_UMBRAL_{'EST' if niv != 'bruto' else 'BRUTA'}_{g.replace(' ', '_')}", round(p, 2), "veces el gasto colectivo de un nativo",
               f"Umbral de signo: gasto colectivo que tendría que suponer un nacido fuera, con el de un nativo = 1, para anular la diferencia "
               f"({niv}) de los nacidos en {g}; por debajo, positiva; por encima, negativa; principal y rango de {len(x)} combinaciones ({R10})",
               "C2" if niv == "bruto" else "C4", FUENTE_F4, "2024", "España", g, nivel_ajuste=niv, ic_inf=round(x.umbral.min(), 2),
               ic_sup=round(x.umbral.max(), 2))


def m9_limite(cf: Cifras) -> None:
    """t²(β₀) = (b − β₀)²/(q0 − 2·β₀·q1 + β₀²·q2) con las dos raíces del conjunto de P1-E1 y el p en cero: se despeja 1/q2, su límite."""
    j = json.loads((OUT / "f5" / "p1" / "P1-E1" / "resultado.json").read_text(encoding="utf-8"))["diagnosticos"]
    b, r1, r2 = j["b"], j["akm0_conjunto"][0][1], j["akm0_conjunto"][1][0]
    q0 = b * b / chi2.isf(j["akm0_p"], 1)
    lim = CRIT / (1 - (b * b - CRIT * q0) / (r1 * r2))
    cf.add("R10_M9_AKM0_LIMITE", round(float(lim), 2), "estadístico (χ² con 1 g. l.)", "Límite del estadístico AKM0 del contraste de efecto cero cuando "
           f"el efecto crece sin límite, primera etapa común de P1 (despejado de P1-E1) ({R10})", "C4", "padrón, ECP, EPA (INE)", "2005-2022",
           "50 provincias", "nacidos en España")
    cf.add("R10_M9_AKM0_CRITICO", round(CRIT, 2), "estadístico (χ² con 1 g. l.)", f"Valor crítico al 5 % del contraste AKM0 ({R10})", "C4",
           "distribución χ²", "2005-2022", "50 provincias", "nacidos en España")


def d5_violentos(cf: Cifras) -> None:
    t = pd.read_csv(RAW / "a4" / "ine_t49050.csv", sep=";", dtype=str)
    t.columns = ["n1", "n2", "n3", "n4", "nac", "anio", "v"]
    t["v"] = pd.to_numeric(t.v.str.replace(".", "", regex=False), errors="coerce")
    a = t.anio.max()
    d = t[t.anio == a]

    def suma(x: pd.DataFrame) -> np.ndarray:
        s = x.groupby("nac").v.sum()
        return np.array([s["Española"], s["Total"] - s["Española"]])
    total = suma(d[d.n2.isna() & d.n3.isna() & d.n4.isna()])
    tipos = ["1 Homicidio y sus formas", "3 Lesiones", "6 Contra la libertad", "7 Torturas e integridad moral",
             "8 Contra la libertad e indemnidad sexuales"]
    viol = sum(suma(d[(d.n2 == k) & d.n3.isna() & d.n4.isna()]) for k in tipos) + suma(d[d.n4 == "13.2.1 Robo con violencia"])
    for k, et, g in ((0, "ESP", "nacionalidad española"), (1, "EXT", "nacionalidad extranjera")):
        cf.add(f"R10_D5_VIOLENTOS_{et}_{a}", round(100 * viol[k] / total[k], 1), "% de los delitos",
               "Delitos violentos en sentido amplio (homicidio, lesiones, contra la libertad, torturas e integridad moral, libertad sexual y robo con "
               f"violencia) sobre los delitos de los condenados, {g} ({R10})", "C1", "INE, Población Condenada Adulta (tabla 49050)", a, "España", g)


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("r10_1_mensaje", "src/m1/r10_1_mensaje.py")
    cc = pd.read_csv(OUT / "cifras_clave.csv", keep_default_na=False, na_values=[""]).set_index("id")
    m1_empleo(cf, cc)
    m2_convenciones(cf)
    m3_estimandos(cf)
    m5_m6_condenados(cf)
    m8_umbrales(cf)
    m9_limite(cf)
    d5_violentos(cf)
    cf.escribir()
    print(f"r10: {len(cf.filas)} cifras")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
