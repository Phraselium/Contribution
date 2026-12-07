"""M1-A4 · Bloque 3 (a posteriori): mejora 8, bootstrap con recalibración dentro de cada una de las 64 combinaciones fiscales de F4
(docs/ampliacion_a4.md, 3).

ECV 2025 (cuentas de 2024), como F4. Réplicas bootstrap de hogares (remuestreo con reemplazo de los hogares de la ECV; la ECV no publica
estratos ni secciones, así que no se reproduce el diseño, y se dice). En cada réplica y cada combinación se vuelve a ejecutar
f4_fiscal.contribuciones con los pesos de la réplica, de modo que la calibración a las cuentas, los quintiles y los repartos se rehacen
(«con recalibración»). Las mismas réplicas para las 64 combinaciones (números aleatorios comunes, SEED=20261019). Medidas por grupo:
contribución neta por persona, diferencia con los nacidos en España (bruta) y diferencia a igual edad y sexo (f4_fiscal.estandarizar);
además, el conjunto de nacidos fuera. Intervalo de percentiles del 95 %. No sustituye ninguna cifra de F4.
Salidas: output/a4/bootstrap_combinaciones.csv y cifras A4_B3_*.
"""
from __future__ import annotations

import itertools
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a4_comun as C  # noqa: E402
import f4_fiscal as F  # noqa: E402
from comun import SEED, Cifras  # noqa: E402

B = int(os.environ.get("M1_A4_B3_REPLICAS", "200"))
SUP = ["calibrar", "sanidad", "bienes", "educ_hijos", "indirectos", "capital"]
COMB = list(itertools.product([True, False], ["edad_sexo", "observado"], ["medio", "marginal"], ["hijo", "padres"], ["epf", "uniforme"],
                              ["rentas", "persona"]))
FUENTE = "ECV 2025, EPF, ENSE (INE) y cuentas de las AAPP (Eurostat); bootstrap de hogares"
_G: dict = {}


def _init() -> None:
    _G["perf"], _G["rat"] = F.perfil_sanitario(), F.ratios_epf()
    _G["ctas"], _G["d"] = F.cuentas(2024), F.personas(2025)
    hog = np.sort(_G["d"].hid.unique())
    rng = np.random.default_rng(SEED)
    pos = pd.Series(np.arange(len(hog)), index=hog)
    idx = _G["d"].hid.map(pos).to_numpy()
    _G["mult"] = [np.bincount(rng.integers(0, len(hog), len(hog)), minlength=len(hog))[idx] for _ in range(B)]


def medidas(c: pd.DataFrame) -> dict:
    x = c[c.w > 0]
    m = x.groupby("grupo").apply(lambda g: pd.Series({"neta": np.average(g.neta, weights=g.w), "pob": g.w.sum()}), include_groups=False)
    e = F.estandarizar(c)
    out = {}
    for g in ("Resto UE", "Resto del mundo"):
        out[(g, "neta_pc")] = m.loc[g, "neta"]
        out[(g, "dif_nat")] = m.loc[g, "neta"] - m.loc["España", "neta"]
        out[(g, "dif_nat_est")] = e.loc[g, "neta_est"] - e.loc[g, "nat_neta_mismas"]
    fu = m.drop("España")
    nf = np.average(fu.neta, weights=fu.pob)
    out[("nacidos fuera", "neta_pc")] = nf
    out[("nacidos fuera", "dif_nat")] = nf - m.loc["España", "neta"]
    return out


def _comb(i: int) -> list[dict]:
    s = dict(zip(SUP, COMB[i]))
    d = _G["d"]
    punto = medidas(F.contribuciones(d, _G["ctas"], _G["perf"], _G["rat"], s))
    reps = [medidas(F.contribuciones(d.assign(w=d.w * m), _G["ctas"], _G["perf"], _G["rat"], s)) for m in _G["mult"]]
    filas = []
    for k, v in punto.items():
        r = np.array([x[k] for x in reps])
        filas.append({**s, "comb": i, "grupo": k[0], "medida": k[1], "punto": v, "p025": np.percentile(r, 2.5),
                      "p975": np.percentile(r, 97.5), "ee": r.std(ddof=1), "replicas": len(r)})
    return filas


def main() -> int:
    C.O.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=min(14, os.cpu_count() or 1), initializer=_init) as ex:
        filas = [f for res in ex.map(_comb, range(len(COMB))) for f in res]
    r = pd.DataFrame(filas)
    r.to_csv(C.O / "bootstrap_combinaciones.csv", index=False, float_format="%.2f")
    print(f"{len(COMB)} combinaciones × {B} réplicas en {time.time() - t0:.0f} s")
    # comprobación: el punto de cada combinación reproduce la rejilla de F4
    rej = pd.read_csv(F.O / "rejilla.csv")
    chk = r[r.medida == "dif_nat"].merge(rej, on=SUP + ["grupo"])
    assert np.allclose(chk.punto, chk.dif_nativos, atol=0.5), "el punto no reproduce la rejilla de F4"
    cf = Cifras("a4_3_bootstrap_combinaciones", "src/m1/a4_3_bootstrap_combinaciones.py")
    nombre = {"neta_pc": ("NETA", "contribución neta por persona", "bruto", "C2"),
              "dif_nat": ("DIF_NAT", "diferencia con los nacidos en España", "bruto", "C2"),
              "dif_nat_est": ("DIF_NAT_EST", "diferencia con los nacidos en España a igual edad y sexo", "edad y sexo", "C4")}
    for (g, med), x in r.groupby(["grupo", "medida"]):
        k, txt, nivel, capa = nombre[med]
        gid = g.replace(" ", "_")
        pos, neg = int((x.p025 > 0).sum()), int((x.p975 < 0).sum())
        cf.add(f"A4_B3_{k}_{gid}_IC_POSITIVAS", pos, "combinaciones",
               f"Combinaciones (de 64) en que el intervalo de muestreo del 95 % de la {txt}, nacidos en {g}, queda entero por encima de cero "
               f"(bootstrap de hogares con recalibración, {B} réplicas por combinación; en {int((x.punto > 0).sum())} de 64 el punto es "
               f"positivo) ({C.A4})", capa, FUENTE, "2024", "España", g, nivel_ajuste=nivel)
        cf.add(f"A4_B3_{k}_{gid}_IC_NEGATIVAS", neg, "combinaciones",
               f"Combinaciones (de 64) en que el intervalo de muestreo del 95 % de la {txt}, nacidos en {g}, queda entero por debajo de "
               f"cero ({B} réplicas por combinación) ({C.A4})", capa, FUENTE, "2024", "España", g, nivel_ajuste=nivel)
        p = x[np.logical_and.reduce([x[c] == v for c, v in F.PRINCIPAL.items()])].iloc[0]
        cf.add(f"A4_B3_{k}_{gid}_ENVOLVENTE", round(p.punto, 0), "€ por persona y año",
               f"{txt.capitalize()}, nacidos en {g}: principal de F4 e intervalo que envuelve los intervalos de muestreo del 95 % de las 64 "
               f"combinaciones (supuestos más muestreo, con recalibración) ({C.A4})", capa, FUENTE, "2024", "España", g,
               nivel_ajuste=nivel, ic_inf=round(x.p025.min(), 0), ic_sup=round(x.p975.max(), 0))
        cf.add(f"A4_B3_{k}_{gid}_PRINCIPAL_IC", round(p.punto, 0), "€ por persona y año",
               f"{txt.capitalize()}, nacidos en {g}, escenario principal: IC 95 % de percentiles del bootstrap de hogares con recalibración "
               f"({B} réplicas) ({C.A4})", capa, FUENTE, "2024", "España", g, nivel_ajuste=nivel,
               ic_inf=round(p.p025, 0), ic_sup=round(p.p975, 0))
    cf.add("A4_B3_REPLICAS", B, "réplicas", f"Réplicas bootstrap por combinación fiscal (SEED=20261019, las mismas en las 64) ({C.A4})", "C2",
           FUENTE, "2024", "España")
    cf.escribir()
    print(r.groupby(["grupo", "medida"]).apply(lambda x: pd.Series({"punto>0": (x.punto > 0).sum(), "ic>0": (x.p025 > 0).sum(),
                                                                     "ic<0": (x.p975 < 0).sum(), "min_inf": x.p025.min(),
                                                                     "max_sup": x.p975.max()}), include_groups=False).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
