"""M1 · Ronda 10 (a posteriori, D28): dos comprobaciones de la fase 5 con los controles de la especificación principal de P1. No cambian ninguna
estimación ni ninguna clasificación; dicen cuánto valen dos pruebas que el texto usaba como apoyo.

1. Pretendencia (A3.7 y R6-M8) con y sin z_P0, el instrumento del periodo previo, casi colineal con z_A: signo y p del wild cluster bootstrap.
2. Tamaño real del placebo de permutación de los shocks (`f5_p1_shiftshare.permutaciones`) cuando el efecto verdadero es cero: Monte Carlo con las
   cuotas, los pesos y los controles reales. Shocks: media del periodo más la desviación observada de cada origen por un normal, con correlación
   0,6 entre periodos del mismo origen. Tratamiento: π·z más el residuo observado de la primera etapa con signo aleatorio por provincia. Resultado:
   ruido correlacionado (0,5) con ese residuo; en «origen», además, un 30 % de la varianza es una perturbación común por origen.

Salidas: output/r10/pretendencia_sin_zP0.csv, output/r10/tamano_permutacion.csv y cifras R10_M10_* y R10_M11_*.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a3_7_pretendencia_epa as P7  # noqa: E402
import econ  # noqa: E402
import f5_p1_shiftshare as p1  # noqa: E402
import r6_7_pruebas_p1 as R67  # noqa: E402
from comun import OUT, SEED, UMBRAL_CELDA, Cifras  # noqa: E402
from territorio import PROV  # noqa: E402

O = OUT / "r10"
R10 = "a posteriori (ronda 10, D28)"
REPLICAS, PERMUTACIONES = 1000, 299
CORTE = float(stats.chi2.ppf(0.95, 1))


def pretendencia(cf: Cifras) -> pd.DataFrame:
    s, z = R67.series(R67.celdas()), P7.instrumento()
    ccaa = pd.Series({k: v[1] for k, v in PROV.items()})
    de, filas = float(z.zA.std()), []
    for h, var in R67.HIP.items():
        t = s[var].reset_index().pivot(index="prov", columns="anio", values=["y", "n"])
        for a0 in ((2000,) if h == "P1-E3c" else (1999, 2000)):
            ok = (t[("n", 2004)] >= UMBRAL_CELDA) & (t[("n", a0)] >= UMBRAL_CELDA)
            y = (100 * (t[("y", 2004)] - t[("y", a0)]))[ok].reindex(z.index)
            r = pd.concat([y.rename("y"), z, ccaa.rename("ccaa")], axis=1).dropna()
            for nombre, cols in (("con z_P0", ["z0", "suma"]), ("sin z_P0", ["suma"])):
                X = np.column_stack([np.ones(len(r)), r.zA, *[r[c] for c in cols]])
                o = econ.ols(r.y.to_numpy(), X, None, r.w.to_numpy())
                p = econ.wcr_boot(r.y.to_numpy(), X, 1, r.ccaa.to_numpy(), B=9999, w=r.w.to_numpy())["p"]
                b, ee = float(o["b"][1]) * de, float(o["se"][1]) * de
                filas.append({"hipotesis": h, "ventana": f"{a0}-2004", "control": nombre, "por_1de": b, "inf": b - 1.96 * ee, "sup": b + 1.96 * ee,
                              "p_wcb": float(p), "n": len(r)})
    v = pd.DataFrame(filas)
    ref = pd.read_csv(OUT / "r6" / "pretendencia_p1.csv")
    for x in ref.itertuples():
        mio = v[(v.hipotesis == x.hipotesis) & (v.ventana == x.ventana) & (v.control == "con z_P0")].por_1de.iloc[0]
        assert abs(mio - x.coef_zA * de) < 1e-3, f"no se reproduce la pretendencia publicada de {x.hipotesis}: {mio} y {x.coef_zA * de}"
    v.to_csv(O / "pretendencia_sin_zP0.csv", index=False, float_format="%.4f")
    for x in v[v.control == "sin z_P0"].itertuples():
        k = f"R10_M11_PRETEND_{x.hipotesis.replace('-', '_')}_{x.ventana.replace('-', '_')}_SIN_ZP0"
        d = (f"Pretendencia de {x.hipotesis} en {x.ventana} sin el control del instrumento del periodo previo (casi colineal con z_A), en pp por una "
             f"desviación típica de z_A; intervalo HC1 ({R10})")
        com = ("C4", R67.FUENTE, x.ventana, "50 provincias", "nacidos en España")
        cf.add(k, round(x.por_1de, 2), "pp", d, *com, nivel_ajuste="suma de cuotas", ic_inf=round(x.inf, 2), ic_sup=round(x.sup, 2))
        cf.add(k + "_p_WCB", round(x.p_wcb, 3), "p", "p del wild cluster bootstrap por comunidad. " + d, *com)
    return v


def tamano_permutacion(cf: Cifras) -> pd.DataFrame:
    P, E, c = p1.padron(), p1.ecp(), p1.epa_nativos()
    ctrl0, bart, paro = p1.controles(c)
    d, S, g, _, _, periodos = p1.panel(p1.PRINCIPAL, P, E, p1.resultados_nativos(c), (ctrl0, bart), paro)
    W, w, n_per = p1.W_de(d, p1.PRINCIPAL), d.pob0.to_numpy(float), len(periodos)
    n_o, rw = len(g) // n_per, np.sqrt(w)
    W = W[:, np.abs(W).max(0) > 0]
    q = np.linalg.qr(W / np.abs(W).max(0) * rw[:, None])[0]

    def res(m):
        a = m * rw[:, None]
        return (a - q @ (q.T @ a)) / rw[:, None]

    pc = np.unique(d.prov, return_inverse=True)[1]
    zr, xr = res((S @ g)[:, None])[:, 0], res(d.x.to_numpy(float)[:, None])[:, 0]
    pi = float((w * zr * xr).sum() / (w * zr * zr).sum())
    v0 = xr - pi * zr
    sv = np.sqrt(np.average(v0 ** 2, weights=w))
    per = np.repeat(np.arange(n_per), n_o)
    media = np.array([g[per == i].mean() for i in range(n_per)])[per]
    desv = g - media
    so = (w[:, None] * S).sum(0)

    def centrar(m):
        return m - (so @ m) / so.sum()

    def t_bhj(gs, yo, xo):   # el mismo t que p1.permutaciones: β de MC2E con el error de BHJ al nivel origen × periodo
        gd = centrar(gs)
        b = (gs.T @ yo) / (gs.T @ xo)
        e = yo[:, None] - b[None, :] * xo[:, None]
        return b / (np.sqrt(((gd * e) ** 2).sum(0)) / np.abs((gd * xo[:, None]).sum(0)))

    filas = []
    for modo in ("independiente", "origen"):
        rng = np.random.default_rng(SEED)
        fuera, recentrado, akm = [], [], []
        for _ in range(REPLICAS):
            xi = np.sqrt(0.6) * np.tile(rng.standard_normal(n_o), n_per) + np.sqrt(0.4) * rng.standard_normal(n_o * n_per)
            gs = media + desv * xi
            v = v0 * rng.choice([-1.0, 1.0], pc.max() + 1)[pc]
            e = 0.5 * v / sv + np.sqrt(0.75) * rng.standard_normal(len(d))
            if modo == "origen":
                u = res((S @ (desv * rng.standard_normal(len(g))))[:, None])[:, 0]
                e = np.sqrt(0.7) * e + np.sqrt(0.3) * u / np.sqrt(np.average(u ** 2, weights=w))
            yo = S.T @ (w * res(e[:, None])[:, 0])
            xo = S.T @ (w * res((pi * (S @ gs) + v)[:, None])[:, 0])
            t0 = t_bhj(gs[:, None], yo, xo)[0]
            perm = np.column_stack([np.concatenate([gs[i * n_o:(i + 1) * n_o][rng.permutation(n_o)] for i in range(n_per)])
                                    for _ in range(PERMUTACIONES)])
            ts = t_bhj(perm, yo, xo)
            lo, hi = np.quantile(ts, [0.025, 0.975])
            med = np.median(ts)
            fuera.append(t0 < lo or t0 > hi)
            recentrado.append(np.mean(np.abs(ts - med) >= abs(t0 - med)) <= 0.05)
            a = (centrar(gs) * yo).reshape(n_per, n_o).sum(0)
            akm.append(a.sum() ** 2 / (a @ a) > CORTE)
        for criterio, x in (("fuera del 95 % central", fuera), ("p recentrado ≤ 0,05", recentrado), ("AKM0 (contraste)", akm)):
            filas.append({"errores": modo, "criterio": criterio, "rechazo_pct": 100 * np.mean(x), "replicas": REPLICAS, "permutaciones": PERMUTACIONES})
    r = pd.DataFrame(filas)
    r.to_csv(O / "tamano_permutacion.csv", index=False, float_format="%.1f")
    p = r[r.criterio != "AKM0 (contraste)"].rechazo_pct
    cf.add("R10_M10_TAMANO_PERM", round(float(p.mean()), 0), "% de rechazos", "Rechazos del placebo de permutación de los shocks con nivel nominal del 5 % y "
           f"efecto verdadero cero; Monte Carlo de {REPLICAS} réplicas con las cuotas, pesos y controles de P1; media y rango de dos criterios de rechazo y "
           f"dos estructuras de error ({R10})", "C4", R67.FUENTE, "2005-2022", "50 provincias", "nacidos en España", ic_inf=round(float(p.min()), 0),
           ic_sup=round(float(p.max()), 0))
    a = r[r.criterio == "AKM0 (contraste)"].rechazo_pct
    cf.add("R10_M10_TAMANO_AKM0", round(float(a.mean()), 0), "% de rechazos", f"Lo mismo con el contraste AKM0, la inferencia principal ({R10})", "C4",
           R67.FUENTE, "2005-2022", "50 provincias", "nacidos en España", ic_inf=round(float(a.min()), 0), ic_sup=round(float(a.max()), 0))
    return r


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("r10_3_pruebas", "src/m1/r10_3_pruebas.py")
    print(pretendencia(cf).to_string(index=False))
    print(tamano_permutacion(cf).to_string(index=False))
    cf.escribir()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
