"""M1 · Ronda 11 (a posteriori, exploratorio): el gasto en educación de los menores se asigna a sus progenitores, y nada más.

El estudio publica dos convenciones para los hijos nacidos en España de nacidos fuera: contarlos como nativos («hijo») o pasarlos al grupo de
los padres con todos sus ingresos y gastos («padres»). Falta la intermedia: solo el gasto en educación (partida gas_educacion de f4_fiscal).
Regla: el gasto en educación de cada menor de 18 años se reparte a partes iguales entre los progenitores que viven con él (RB220 y RB230 de la
ECV); el menor sigue en su grupo de nacimiento y sus demás ingresos y gastos no se mueven. Si no vive con ninguno, no se mueve.

Simetría. La regla principal se aplica a todos los menores, también a los de progenitores nacidos en España. Si solo se moviera a los hijos de
nacidos fuera, la comparación a igual edad y sexo contaría a los adultos nacidos fuera la educación de sus hijos y a los adultos nativos no. La
versión asimétrica se publica como contraste («solo_seggen»). En bruto las dos casi coinciden: la educación de los hijos de nativos no
cambia de grupo.
Tercera variante: menores de 25 años que estudian («hasta_24»), por la universidad.

48 combinaciones: 16 de los demás supuestos × 3 convenciones de bienes públicos (medio, marginal cero, congestión). Muestreo: las 200 réplicas
de hogares de A4.3 (SEED=20261019) en el escenario principal de cada convención, con la regla principal.
Salidas: output/r11/educacion_*.csv y output/cifras/r11_2_educacion_hijos.csv.
"""
from __future__ import annotations

import itertools
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a4_3_bootstrap_combinaciones as B3  # noqa: E402
import f2_ecv  # noqa: E402
import f4_fiscal as F  # noqa: E402
from comun import OUT, RAW, Cifras  # noqa: E402

O = OUT / "r11"
R11 = "a posteriori (ronda 11)"
FUENTE = "ECV 2025, EPF, ENSE (INE) y cuentas de las AAPP (Eurostat)"
REGLAS = ("todos", "solo_seggen", "hasta_24")
CONV = {"medio": ("medio", "persona"), "marginal": ("marginal", "persona"), "congestion": ("medio", "congestion")}
TXT = {"medio": "a coste medio", "marginal": "a coste marginal cero para los nacidos fuera", "congestion": "a coste medio y servicios congestionables "
       "con coste doble"}
SUP = ["calibrar", "sanidad", "indirectos", "capital"]
COMB = [(c, *s) for c in CONV for s in itertools.product([True, False], ["edad_sexo", "observado"], ["epf", "uniforme"], ["rentas", "persona"])]
_P: dict = {}


def progenitores(d: pd.DataFrame) -> pd.DataFrame:
    """Pares hijo-progenitor convivientes (posiciones en d), con el número de progenitores convivientes de cada hijo."""
    r = f2_ecv._csvs(RAW / "ecv" / "grandes" / "datos_2025.zip", "25")["r"][["RB030", "RB220", "RB230"]]
    r = r.apply(lambda s: pd.to_numeric(s.str.strip().replace("", np.nan), errors="coerce"))
    pos = pd.Series(np.arange(len(d)), index=pd.to_numeric(d.RB030).to_numpy())
    p = r.melt("RB030", value_vars=["RB220", "RB230"], value_name="prog").dropna()
    p["hijo"], p["prog"] = p.RB030.map(pos), p.prog.map(pos)
    p = p.dropna(subset=["hijo", "prog"]).astype({"hijo": int, "prog": int})[["hijo", "prog"]].drop_duplicates()
    hid = d.hid.to_numpy()
    assert (hid[p.hijo] == hid[p.prog]).all()
    p["k"] = p.groupby("hijo").prog.transform("size")
    return p.reset_index(drop=True)


def elegidos(d: pd.DataFrame, regla: str) -> np.ndarray:
    if regla == "solo_seggen":
        return d.grupo_padres.notna().to_numpy()
    return ((d.edad < 18) | ((regla == "hasta_24") & (d.edad < 25) & (d.PE010 == 1))).to_numpy()


def mover(c: pd.DataFrame, d: pd.DataFrame, p: pd.DataFrame, regla: str) -> pd.DataFrame:
    """Pasa el gasto en educación de los hijos elegidos a sus progenitores convivientes. El total ponderado no cambia."""
    q = p[elegidos(d, regla)[p.hijo.to_numpy()]]
    h, a, k = q.hijo.to_numpy(), q.prog.to_numpy(), q.k.to_numpy()
    w, ed = c.w.to_numpy(float), c.gas_educacion.to_numpy(float)
    delta = np.zeros(len(c))
    np.add.at(delta, a, np.divide(ed[h] * w[h] / k, w[a], out=np.zeros(len(h)), where=w[a] > 0))
    np.add.at(delta, h, -ed[h] / k)
    assert abs((delta * w).sum()) < 1e-6 * (ed * w).sum()
    return c.assign(gas_educacion=ed + delta, gastos=c.gastos + delta, neta=c.neta - delta)


def supuestos(comb: tuple) -> dict:
    bienes, resto = CONV[comb[0]]
    return {**dict(zip(SUP, comb[1:])), "bienes": bienes, "resto": resto, "educ_hijos": "hijo"}


def _init() -> None:
    B3._init()
    _P["p"] = progenitores(B3._G["d"])


def _punto(comb: tuple) -> list[dict]:
    G, s = B3._G, supuestos(comb)
    base = F.contribuciones(G["d"], G["ctas"], G["perf"], G["rat"], s)
    casos = {"hijo": base, **{r: mover(base, G["d"], _P["p"], r) for r in REGLAS}}
    casos["padres"] = F.contribuciones(G["d"], G["ctas"], G["perf"], G["rat"], {**s, "educ_hijos": "padres"})
    return [{"convencion": comb[0], **dict(zip(SUP, comb[1:])), "hijos": k, "grupo": g, "medida": m, "valor": v}
            for k, c in casos.items() for (g, m), v in B3.medidas(c).items()]


def _replica(a: tuple) -> list[dict]:
    comb, i = a
    G = B3._G
    d = G["d"].assign(w=G["d"].w * G["mult"][i])
    c = mover(F.contribuciones(d, G["ctas"], G["perf"], G["rat"], supuestos(comb)), d, _P["p"], "todos")
    return [{"convencion": comb[0], "grupo": g, "medida": m, "valor": v} for (g, m), v in B3.medidas(c).items()]


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("r11_2_educacion_hijos", "src/m1/r11_2_educacion_hijos.py")
    es_p = lambda c: all(v == F.PRINCIPAL[k] for k, v in zip(SUP, c[1:]))  # noqa: E731
    tareas = [(c, i) for c in COMB if es_p(c) for i in range(B3.B)]
    with ProcessPoolExecutor(max_workers=min(14, os.cpu_count() or 1), initializer=_init) as ex:
        t = pd.DataFrame([f for r in ex.map(_punto, COMB) for f in r])
        bs = pd.DataFrame([f for r in ex.map(_replica, tareas, chunksize=10) for f in r])
    t.to_csv(O / "educacion_combinaciones.csv", index=False, float_format="%.2f")
    pr = t[np.logical_and.reduce([t[k] == F.PRINCIPAL[k] for k in SUP])]
    # cuadre con lo publicado: «hijo» y «padres» son las filas de coste medio y marginal de la rejilla de la fase 4
    rej = pd.read_csv(OUT / "f4" / "rejilla.csv")
    x = t[(t.medida == "neta_pc") & t.hijos.isin(["hijo", "padres"]) & (t.convencion != "congestion") & (t.grupo != "nacidos fuera")]
    y = x.merge(rej, left_on=[*SUP, "convencion", "hijos", "grupo"], right_on=[*SUP, "bienes", "educ_hijos", "grupo"])
    assert len(y) == len(x) == 128 and (y.valor - y.neta_pc).abs().max() < 0.01
    ic = bs.groupby(["convencion", "grupo", "medida"]).valor.quantile([0.025, 0.975]).unstack()
    ic.columns = ["p025", "p975"]
    ic = pr[pr.hijos == "todos"].set_index(["convencion", "grupo", "medida"])[["valor"]].join(ic)
    ic.reset_index().to_csv(O / "educacion_muestreo.csv", index=False, float_format="%.2f")
    q = t.groupby(["grupo", "medida", "convencion", "hijos"]).valor.agg(minimo="min", maximo="max", positivas=lambda s: int((s > 0).sum()), n="size").reset_index()
    q = q.merge(pr[["grupo", "medida", "convencion", "hijos", "valor"]].rename(columns={"valor": "principal"}))
    q.to_csv(O / "educacion_resumen.csv", index=False, float_format="%.2f")
    nom = {"dif_nat": ("BRUTA", "bruto", "C2", "en bruto"), "dif_nat_est": ("EST", "edad y sexo", "C4", "a igual edad y sexo")}
    for r in q[(q.hijos == "todos") & q.medida.isin(nom)].itertuples():
        i, nivel, capa, txt = nom[r.medida]
        base = f"R11_EDUC_{i}_{r.grupo.replace(' ', '_')}_{r.convencion.upper()}"
        com = (capa, FUENTE, "2024", "España", r.grupo)
        d = (f"Diferencia de la contribución neta con los nacidos en España, {txt}, con la educación de los menores a cargo de sus progenitores y "
             f"bienes públicos {TXT[r.convencion]}, {r.grupo}")
        cf.add(base, round(r.principal, 0), "€ por persona y año", f"{d}: principal e intervalo de las {r.n} combinaciones; positiva en {r.positivas} ({R11})", *com,
               nivel_ajuste=nivel, ic_inf=round(r.minimo, 0), ic_sup=round(r.maximo, 0))
        cf.add(f"{base}_POSITIVAS", r.positivas, "combinaciones", f"{d}: combinaciones positivas de {r.n} ({R11})", *com, nivel_ajuste=nivel)
        b = ic.loc[(r.convencion, r.grupo, r.medida)]
        cf.add(f"{base}_IC", round(b.valor, 0), "€ por persona y año", f"{d}: principal e IC 95 % por muestreo de hogares ({R11})", *com, nivel_ajuste=nivel,
               ic_inf=round(b.p025, 0), ic_sup=round(b.p975, 0))
    cf.escribir()
    print(q[q.medida != "neta_pc"].round(0).to_string())
    print(ic.round(0).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
