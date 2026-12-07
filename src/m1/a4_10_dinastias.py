"""M1-A4 · Bloque 10 (a posteriori): ciclo de vida y dinastías (docs/ampliacion_a4.md, 10). Capa C4, supuestos declarados.

Contabilidad dinástica al estilo de Storesletten (2000) y NASEM (2017): valor actual en el año de llegada (euros de 2024, crecimiento real
de la productividad del 1 %, como F4) de quien llega a los 20 o a los 30 años más el de sus descendientes esperados nacidos en España
(hijos y nietos). Supuestos:
- el inmigrante con el ciclo vital del escenario principal de F4 (salida con riesgo decreciente por duración; sin convergencia);
- hijos: la mitad de las tasas de fecundidad por edad de las madres nacidas fuera de 2024 (bloque 9) por persona (cada hijo tiene dos
  progenitores; con el otro progenitor nativo se le atribuye también la mitad), solo mientras el progenitor vive y sigue en España y solo
  desde la llegada (los hijos que llegan con él son inmigrantes, no descendientes); escala de nivel según el ICF del grupo (resto de la
  UE ≈ Europa sin España, 1,00; resto del mundo ≈ conjunto de nacidas fuera, 1,22) y variante con el ICF de las nativas;
- nietos: la mitad de las tasas por edad de las nativas por hijo (en el perfil desfavorable, las de las nacidas fuera);
- descendientes sin salidas (nacidos en España) y con la tabla de mortalidad de F4;
- perfil fiscal de los descendientes: (i) el de los nacidos en España; (ii) el observado de la segunda generación (bloque 1, ECV 2011 y
  2019, contribución directa bruta en % de la referencia, −0,6 %, e intervalo; y la variante con un progenitor extranjero, −11,8 %),
  aplicado a los impuestos y cotizaciones netos de prestaciones monetarias de 25 a 59 años; (iii) desfavorable explícito: el del grupo
  de los padres durante toda la vida;
- con déficit (perfiles de 2024 tal cual: el recién nacido nativo tiene valor negativo y ese signo pasa a la dinastía) y con presupuesto
  equilibrado (se suma a todos, cada año, menos el saldo medio por persona, como F4_VA_EQUILIBRADO);
- descuento del 3 % (principal) y del 2 %; bienes públicos a coste medio.
Salidas: output/a4/dinastias.csv y cifras A4_B10_*.
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a4_comun as C  # noqa: E402
import f4_ciclo_vital as CV  # noqa: E402
from comun import OUT, Cifras  # noqa: E402

CREC = 0.01
FUENTE = "Perfiles M1 (ECV, cuentas de las AAPP), MNP, ECP y ECV 2011 y 2019"


def tasas_fecundidad() -> dict[str, pd.Series]:
    f = pd.read_csv(C.O / "fecundidad_icf_espana_extranjero.csv")
    out = {}
    for g in ("España", "Extranjero"):
        r = f[(f.madre == g) & (f.anio == 2024)].iloc[0]
        out[g] = pd.Series({x: r[f"tasa_{x // 5 * 5}"] for x in range(15, 50)})
    return out


def presencia(a0: int, g: str, q: pd.Series, modo: str, r_obs: float, h0: float) -> pd.Series:
    """Probabilidad de estar vivo y en España a cada edad x ≥ a0 (al principio del año), como en f4_ciclo_vital.vida."""
    s, out = 1.0, {}
    for x in range(a0, 101):
        out[x] = s
        h = 0.0 if g == "España" else CV.riesgo(x - a0, modo, r_obs, h0)
        s *= (1 - q.loc[x]) * (1 - h)
    return pd.Series(out)


def va_desc(perfil: str, g: str, P, q, dto: float, ajuste: float, gap: float) -> float:
    """Valor actual al nacer de un descendiente nacido en España."""
    if perfil == "desfavorable":
        return CV.vida(0, g, P, q, "ninguno", 0.0, dto, "medio", 0.0, 0.0, crec=CREC, ajuste_pc=ajuste)["va_total"]
    base = CV.vida(0, "España", P, q, "ninguno", 0.0, dto, "medio", 0.0, 0.0, crec=CREC, ajuste_pc=ajuste)["va_total"]
    if perfil == "nativo":
        return base
    nat = P["España"]
    s, extra = 1.0, 0.0
    for x in range(0, 101):
        if 25 <= x <= 59:
            directa = sum(nat.loc[x, v] for v in CV.TAX) - sum(nat.loc[x, v] for v in CV.CONV)
            extra += ((1 + CREC) / (1 + dto)) ** x * s * gap / 100 * directa
        s *= 1 - q.loc[x]
    return base + extra


def main() -> int:
    C.O.mkdir(parents=True, exist_ok=True)
    P, q = CV.perfiles(), CV.supervivencia()
    r_obs = CV.tasa_retorno()
    h0 = CV.riesgo_inicial(r_obs)
    CV.TRASLADO_BP["valor"] = CV.traslado_bienes()
    r = pd.read_csv(CV.O / "neta_por_grupo_2024.csv")
    saldo = float(np.average(r.neta, weights=r.poblacion))
    f = tasas_fecundidad()
    icf = pd.read_csv(C.O / "fecundidad_icf_espana_extranjero.csv").query("anio == 2024").set_index("madre").icf
    gr = pd.read_csv(C.O / "fecundidad_icf_grupos.csv").query("anio == 2024").set_index("grupo").icf
    icf_g = {"Resto UE": float(gr["Europa sin España"]), "Resto del mundo": float(icf["Extranjero"])}
    c1 = pd.read_csv(OUT / "cifras" / "a4_1_segunda_generacion.csv").set_index("id")
    gaps = {"segunda generación observada": float(c1.loc["A4_B1_CONTRIB_SEGGEN_BRUTO", "valor"]),
            "segunda generación observada (cota inferior)": float(c1.loc["A4_B1_CONTRIB_SEGGEN_BRUTO", "ic_inf"]),
            "segunda generación con progenitor extranjero": float(c1.loc["A4_B1_CONTRIB_SEGGEN_EXT_BRUTO", "valor"])}
    perfiles = {"nativo": 0.0, **gaps, "desfavorable": 0.0}
    filas = []
    for g, a0, dto, equil, fec in itertools.product(["Resto UE", "Resto del mundo"], [20, 30], [0.03, 0.02], [False, True],
                                                    ["grupo", "nativas"]):
        aj = -saldo if equil else 0.0
        G = (1 + CREC) / (1 + dto)
        ind = CV.vida(a0, g, P, q, "decreciente", 0.0, dto, "medio", r_obs, h0, crec=CREC, ajuste_pc=aj)["va_total"]
        pres = presencia(a0, g, q, "decreciente", r_obs, h0)
        esc = (icf_g[g] if fec == "grupo" else float(icf["España"])) / float(icf["Extranjero"])
        hijos = {x: 0.5 * esc * f["Extranjero"][x] * pres[x] for x in range(max(a0, 15), 50)}
        n_hijos = sum(hijos.values())
        fac_hijos = sum(h * G ** (x - a0) for x, h in hijos.items())
        sh = presencia(0, "España", q, "ninguno", r_obs, h0)
        for perfil, gap in perfiles.items():
            f2 = f["Extranjero"] if perfil == "desfavorable" else f["España"]
            nietos_por_hijo = sum(0.5 * f2[z] * sh[z] * G ** z for z in range(15, 50))
            n_nietos_por_hijo = sum(0.5 * f2[z] * sh[z] for z in range(15, 50))
            vh = va_desc(perfil, g, P, q, dto, aj, gap)
            vn = va_desc(perfil if perfil == "desfavorable" else "nativo", g, P, q, dto, aj, 0.0)
            desc = fac_hijos * (vh + nietos_por_hijo * vn)
            filas.append({"grupo": g, "edad_llegada": a0, "descuento": dto, "presupuesto": "equilibrado" if equil else "con déficit",
                          "fecundidad": fec, "perfil_descendientes": perfil, "va_individual": ind, "va_hijo_al_nacer": vh,
                          "va_nieto_al_nacer": vn, "hijos_esperados": n_hijos, "nietos_esperados": n_hijos * n_nietos_por_hijo,
                          "va_descendientes": desc, "va_dinastico": ind + desc})
    v = pd.DataFrame(filas)
    v.to_csv(C.O / "dinastias.csv", index=False, float_format="%.2f")
    cf = Cifras("a4_10_dinastias", "src/m1/a4_10_dinastias.py")
    pid = {"nativo": "NATIVO", "segunda generación observada": "SEGGEN", "segunda generación observada (cota inferior)": "SEGGEN_INF",
           "segunda generación con progenitor extranjero": "SEGGEN_EXT", "desfavorable": "DESFAV"}
    for (g, a0, pres_), x in v.groupby(["grupo", "edad_llegada", "presupuesto"]):
        gid = g.replace(" ", "_")
        eq = "EQ" if pres_ == "equilibrado" else "DEF"
        p = x[(x.descuento == 0.03) & (x.fecundidad == "grupo")]
        base = p.iloc[0]
        cf.add(f"A4_B10_VA_IND_{gid}_{a0}_{eq}", round(base.va_individual / 1e3, 0), "miles de € (VA)",
               f"Valor actual de por vida del inmigrante, nacidos en {g}, llegada a los {a0}, {pres_} (principal de F4, descuento 3 %) ({C.A4})",
               "C4", FUENTE, "2024", "España", g)
        cf.add(f"A4_B10_HIJOS_{gid}_{a0}_{eq}", round(base.hijos_esperados, 2), "hijos por inmigrante",
               f"Hijos esperados nacidos en España por inmigrante (mitad de la fecundidad del grupo; solo tras la llegada y mientras sigue en "
               f"España), nacidos en {g}, llegada a los {a0} ({C.A4})", "C4", "MNP, ECP y supuestos de salida de F4", "2024", "España", g)
        for _, r in p.iterrows():
            todos = x[x.perfil_descendientes == r.perfil_descendientes]
            cf.add(f"A4_B10_VA_DIN_{gid}_{a0}_{eq}_{pid[r.perfil_descendientes]}", round(r.va_dinastico / 1e3, 0), "miles de € (VA)",
                   f"Valor dinástico (inmigrante más hijos y nietos nacidos en España), nacidos en {g}, llegada a los {a0}, {pres_}, "
                   f"descendientes con perfil «{r.perfil_descendientes}»; descendientes: {r.va_descendientes / 1e3:.0f} mil €; intervalo: "
                   f"descuento 2-3 % y fecundidad del grupo o de las nativas ({C.A4})", "C4", FUENTE, "2024", "España", g,
                   ic_inf=round(todos.va_dinastico.min() / 1e3, 0), ic_sup=round(todos.va_dinastico.max() / 1e3, 0))
    nat0 = v.drop_duplicates(["descuento", "presupuesto"])
    for _, r in nat0[nat0.descuento == 0.03].iterrows():
        vh = va_desc("nativo", "España", P, q, 0.03, -saldo if r.presupuesto == "equilibrado" else 0.0, 0.0)
        cf.add(f"A4_B10_VA_RECIEN_NACIDO_NATIVO_{'EQ' if r.presupuesto == 'equilibrado' else 'DEF'}", round(vh / 1e3, 0), "miles de € (VA)",
               f"Valor actual de por vida de un recién nacido en España con los perfiles de 2024, {r.presupuesto}, descuento 3 % ({C.A4})",
               "C4", "Perfiles M1 (ECV y cuentas de las AAPP)", "2024", "España", "España")
    cf.escribir()
    pd.set_option("display.width", 250)
    print(v[(v.descuento == 0.03) & (v.fecundidad == "grupo")][["grupo", "edad_llegada", "presupuesto", "perfil_descendientes",
                                                                 "va_individual", "va_hijo_al_nacer", "hijos_esperados",
                                                                 "nietos_esperados", "va_descendientes", "va_dinastico"]]
          .assign(**{c: lambda d, c=c: (d[c] / 1e3).round(0) for c in ["va_individual", "va_hijo_al_nacer", "va_descendientes",
                                                                         "va_dinastico"]}).round(2).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
