"""M1-A4 · Bloque 5 (a posteriori): mejora 11, IBI trasladado a los inquilinos e IVA del consumo financiado con renta informal
(docs/ampliacion_a4.md, 5). Sensibilidades C2 (bruto) y C4 (edad y sexo) sobre las 64 combinaciones de F4 (ECV 2025, cuentas de 2024).

(a) IBI. En F4 el IBI y los impuestos sobre el patrimonio inmobiliario de los hogares (D29A + D59) se reparten solo entre los hogares
propietarios de su vivienda (HH021 = 1, 2), por persona. Aquí cada vivienda cuenta lo mismo: las de los hogares que viven de alquiler
(HH021 = 3, 4) se cargan en una fracción θ al hogar inquilino y en 1 − θ a los arrendadores, en proporción a su renta por alquiler de
propiedades (HY040G, por persona del hogar). θ ∈ {0,5; 1}. Las cesiones gratuitas (HH021 = 5) no pagan, como en F4.
(b) IVA e impuestos especiales del consumo financiado con renta no declarada: consumo de los nacidos fuera elevado por 1/(1 − d), con
d = 5 % y 10 % (modo «informal» de F4: no toca IRPF, cotizaciones ni rentas del capital). Escenario simétrico publicado a la vez: la
misma renta no declarada para todos (nativos incluidos); como los impuestos se reparten al total de las cuentas, una elevación
proporcional común no cambia nada y lo que importa es solo la diferencia entre grupos (se comprueba y se dice).
(c) (a) con θ = 1 y (b) con d = 10 % a la vez.
Por construcción (a) y (b) solo pueden mover la diferencia de los nacidos fuera con los nativos hacia arriba o dejarla igual si los
nacidos fuera viven más de alquiler y declaran menos renta; se dice. No sustituye ninguna cifra de F4.
Salidas: output/a4/ibi_iva_sensibilidad.csv y cifras A4_B5_*.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a4_3_bootstrap_combinaciones as B3  # noqa: E402
import a4_comun as C  # noqa: E402
import f4_fiscal as F  # noqa: E402
from comun import Cifras  # noqa: E402

FUENTE = "ECV 2025, EPF, ENSE (INE) y cuentas de las AAPP (Eurostat)"
IVA = {"base": {}, "informal_5": {"infra": 0.05, "infra_modo": "informal"}, "informal_10": {"infra": 0.10, "infra_modo": "informal"},
       "simetrico_10": None}
IBI = {"F4": None, "theta_50": 0.5, "theta_100": 1.0}


def ibi(c: pd.DataFrame, d: pd.DataFrame, theta: float) -> pd.DataFrame:
    w = d.w.to_numpy()
    total = float((c.ing_vivienda_ibi * w).sum())
    prop = d.HH021.isin([1, 2]).astype(float) / d.n_hogar
    inq = d.HH021.isin([3, 4]).astype(float) / d.n_hogar
    alq = d.HY040G.clip(lower=0) / d.n_hogar
    n_alq = float((inq * w).sum())
    arr = (1 - theta) * n_alq * alq / float((alq * w).sum())
    idx = prop + theta * inq + arr
    nuevo = idx * total / float((idx * w).sum())
    c = c.copy()
    c["ingresos"] += nuevo - c.ing_vivienda_ibi
    c["neta"] = c.ingresos - c.gastos
    c["ing_vivienda_ibi"] = nuevo
    return c


def main() -> int:
    C.O.mkdir(parents=True, exist_ok=True)
    perf, rat, ctas, d = F.perfil_sanitario(), F.ratios_epf(), F.cuentas(2024), F.personas(2025)
    filas = []
    for i, comb in enumerate(B3.COMB):
        s0 = dict(zip(B3.SUP, comb))
        for iva, extra in IVA.items():
            if extra is None:       # simétrico: todos con la misma renta no declarada = elevar la renta de todos por 1/(1 − d)
                dd = d.assign(HY020=d.HY020 / 0.9)
                c = F.contribuciones(dd, ctas, perf, rat, s0)
            else:
                c = F.contribuciones(d, ctas, perf, rat, {**s0, **extra})
            for nib, th in IBI.items():
                cc = c if th is None else ibi(c, d, th)
                for (g, med), v in B3.medidas(cc).items():
                    filas.append({**s0, "comb": i, "iva": iva, "ibi": nib, "grupo": g, "medida": med, "valor": v})
    r = pd.DataFrame(filas)
    r.to_csv(C.O / "ibi_iva_sensibilidad.csv", index=False, float_format="%.2f")
    rej = pd.read_csv(F.O / "rejilla.csv")
    chk = r[(r.iva == "base") & (r.ibi == "F4") & (r.medida == "dif_nat")].merge(rej, on=B3.SUP + ["grupo"])
    assert np.allclose(chk.valor, chk.dif_nativos, atol=0.5), "la base no reproduce la rejilla de F4"
    b = r[(r.iva == "base") & (r.ibi == "F4")].set_index(["comb", "grupo", "medida"]).valor
    sim = r[(r.iva == "simetrico_10") & (r.ibi == "F4")].set_index(["comb", "grupo", "medida"]).valor
    dif_sim = float((sim - b).abs().max())
    cf = Cifras("a4_5_ibi_iva", "src/m1/a4_5_ibi_iva.py")
    esc = [("IBI50", "base", "theta_50", "IBI de las viviendas alquiladas trasladado a los inquilinos en un 50 %"),
           ("IBI100", "base", "theta_100", "IBI de las viviendas alquiladas trasladado entero a los inquilinos"),
           ("IVA5", "informal_5", "F4", "consumo de los nacidos fuera financiado en un 5 % con renta no declarada"),
           ("IVA10", "informal_10", "F4", "consumo de los nacidos fuera financiado en un 10 % con renta no declarada"),
           ("JUNTAS", "informal_10", "theta_100", "IBI entero a los inquilinos y 10 % de renta no declarada a la vez")]
    nombre = {"dif_nat": ("DIF_NAT", "diferencia con los nacidos en España", "bruto", "C2"),
              "dif_nat_est": ("DIF_NAT_EST", "diferencia con los nacidos en España a igual edad y sexo", "edad y sexo", "C4")}
    for k, iva, nib, txt in esc:
        x = r[(r.iva == iva) & (r.ibi == nib) & r.medida.isin(nombre)]
        for (g, med), y in x.groupby(["grupo", "medida"]):
            km, tm, nivel, capa = nombre[med]
            p = y[np.logical_and.reduce([y[c] == v for c, v in F.PRINCIPAL.items()])].valor.iloc[0]
            base = b.xs((g, med), level=["grupo", "medida"])
            cambio = float((y.set_index("comb").valor - base).mean())
            cf.add(f"A4_B5_{k}_{km}_{g.replace(' ', '_')}", round(p, 0), "€ por persona y año",
                   f"{tm.capitalize()}, nacidos en {g}, con {txt}: principal e intervalo de las 64 combinaciones (positiva en "
                   f"{int((y.valor > 0).sum())} de 64; cambio medio frente a F4: {cambio:+.0f} €) ({C.A4})", capa, FUENTE, "2024", "España", g,
                   nivel_ajuste=nivel, ic_inf=round(y.valor.min(), 0), ic_sup=round(y.valor.max(), 0))
            cf.add(f"A4_B5_{k}_{km}_{g.replace(' ', '_')}_POSITIVAS", int((y.valor > 0).sum()), "combinaciones",
                   f"Combinaciones (de 64) con {tm} positiva, nacidos en {g}, con {txt} (F4: {int((base > 0).sum())}) ({C.A4})", capa,
                   FUENTE, "2024", "España", g, nivel_ajuste=nivel)
    cf.add("A4_B5_SIMETRICO_CAMBIO_MAX", round(dif_sim, 0), "€ por persona y año", "Escenario simétrico (10 % de renta no declarada para "
           "todos, nativos incluidos): cambio máximo, en las 64 combinaciones, de cualquier cifra frente a F4 (los impuestos se reparten al "
           f"total de las cuentas, así que solo cuenta la diferencia entre grupos) ({C.A4})", "C2", FUENTE, "2024", "España")
    inq = d.HH021.isin([3, 4])
    for g in ("España", "Resto UE", "Resto del mundo"):
        m = d.nacimiento3 == g
        cf.add(f"A4_B5_ALQUILER_{g.replace(' ', '_')}", round(100 * float(np.average(inq[m], weights=d.w[m])), 1), "% de personas",
               f"Personas que viven en hogares de alquiler (a precio de mercado o inferior), nacidos en {g} ({C.A4})", "C1", "ECV 2025 (INE)",
               "2025", "España", g)
    cf.escribir()
    t = r[r.medida.isin(["dif_nat", "dif_nat_est"])].groupby(["iva", "ibi", "grupo", "medida"]).valor.agg(
        lambda s: f"{(s > 0).sum()}/64 [{s.min():.0f}, {s.max():.0f}]")
    print(t.unstack("medida").to_string())
    print("simétrico, cambio máximo:", dif_sim)
    return 0


if __name__ == "__main__":
    sys.exit(main())
