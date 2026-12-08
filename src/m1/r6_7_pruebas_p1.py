"""M1 · Ronda 6, R6-M7 y R6-M8 (a posteriori, D23): las pruebas de A3.7 (pretendencia 1999-2004) y A4.4 (control del ciclo de la
construcción) con el mismo estándar en las dos direcciones y rotuladas como pruebas NO limpias. Capa C4; no cambia ninguna
clasificación de la fase 5. Sin red: microdatos de la EPA 1999-2004 ya descargados (data/raw/a3/grandes) y padrón de F2.

1. Comprobación del dato: población nacida fuera y de nacionalidad extranjera en el padrón, 1999 y 2004 (la afirmación «se cuadruplica»).
2. Pretendencia (la regresión de A3.7: Δ y sobre z_A con z_P0 y la suma de cuotas, ponderada, HC1 y wild cluster bootstrap de Webb por
   comunidad) para P1-H1 (tasa de empleo de los nativos de 16-64), P1-H2 (tasa de paro), P1-E3a (empleo con estudios bajos; reproduce A3.7)
   y P1-E3c (empleo con estudios superiores; solo 2000→2004, porque la clasificación de estudios de 1999 no separa bien los superiores).
   Variante «efecto temprano»: se añade el cambio observado 1999→2004 de la población nacida fuera de la provincia (padrón) sobre la
   población inicial; si el coeficiente de z_A cae, la pretendencia puede ser un efecto temprano de la propia inmigración (que ya crecía en
   1999-2004) y no una tendencia previa: la prueba no es limpia en ninguno de los dos sentidos.
3. Control del ciclo de la construcción de A4.4 para P1-H1, P1-H2 y P1-E3c (antes solo P1-E3a), con cuatro variantes: publicada; Δ de la
   cuota de construcción 1999-2004 (puede ser un mediador: la inmigración ya crecía); Δ y nivel de 1999; solo el nivel de 1999 (anterior,
   no mediador).
El placebo con los Censos de 1991 y 2001 es NO ESTIMABLE en esta ronda: no están en data/raw y su descarga no está en fuentes.py (se dice).
Salidas: data/processed/r6/epa9904_celdas_r6.csv.gz, output/r6/pretendencia_p1.csv, ciclo_construccion_p1.csv y cifras R6_M7_*, R6_M8_*.
"""
from __future__ import annotations

import io
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a3_7_pretendencia_epa as P7  # noqa: E402
import a3_comun as C3  # noqa: E402
import a4_4_ciclo_inmobiliario as A44  # noqa: E402
import econ  # noqa: E402
import f5_p1_shiftshare as p1  # noqa: E402
from comun import OUT, PROC, UMBRAL_CELDA, Cifras  # noqa: E402
from territorio import PROV  # noqa: E402

O = OUT / "r6"
R6 = "a posteriori (ronda 6)"
EDUC = {"AN": "baja", "P1": "baja", "P2": "baja", "S1": "baja", "SG": "media", "SP": "media", "SU": "alta"}
HIP = {"P1-H1": "tasa_empleo", "P1-H2": "tasa_paro", "P1-E3a": "tasa_empleo_educ_baja", "P1-E3c": "tasa_empleo_educ_alta"}
FUENTE = "EPA 1999-2004 y 2005-2022 (INE, microdatos) y padrón (INE)"


def trimestre(ruta: Path) -> pd.DataFrame:
    with zipfile.ZipFile(ruta) as z:
        txt = z.read(next(n for n in z.namelist() if re.search(r"datos_\dt\d\d", n, re.I)))
    d = pd.read_fwf(io.BytesIO(txt), colspecs=[(a, b) for _, a, b in P7.CAMPOS], names=[c for c, _, _ in P7.CAMPOS], dtype=str,
                    keep_default_na=False)
    d = d[(d.nivel == "1") & d.e5.isin(P7.E6) & d.aoi.isin([f"{i:02d}" for i in range(3, 10)]) & (d.reg.str.strip() == "")]
    m = re.search(r"(\d)t(\d\d)", ruta.name)
    anio = 1900 + int(m.group(2)) if int(m.group(2)) > 50 else 2000 + int(m.group(2))
    est = d.est.str.strip()
    educ = np.where(est.isin(P7.BAJA_1999), "baja", "otra") if anio == 1999 else est.map(EDUC).fillna("no consta")
    return pd.DataFrame({"anio": anio, "prov": d.prov.str.zfill(2), "educ": educ, "w": pd.to_numeric(d.f, errors="coerce"),
                         "ocu": d.aoi.isin(["03", "04"]).astype(float), "par": d.aoi.isin(["05", "06"]).astype(float)})


def celdas() -> pd.DataFrame:
    p = PROC / "r6" / "epa9904_celdas_r6.csv.gz"
    if p.exists():
        return pd.read_csv(p, dtype={"prov": str})
    filas = []
    for ruta in sorted((C3.RAW_A3 / "grandes").glob("epa_datos_*.zip")):
        d = trimestre(ruta)
        g = d.assign(wo=d.w * d.ocu, wp=d.w * d.par).groupby(["anio", "prov", "educ"])
        filas.append(pd.DataFrame({"pob": g.w.sum() / 4, "ocu": g.wo.sum() / 4, "par": g.wp.sum() / 4, "n_obs": g.size()}).reset_index())
    c = pd.concat(filas).groupby(["anio", "prov", "educ"]).sum().reset_index()
    p.parent.mkdir(parents=True, exist_ok=True)
    c.to_csv(p, index=False, float_format="%.3f")
    return c


def series(c: pd.DataFrame) -> dict[str, pd.DataFrame]:
    g = c.groupby(["prov", "anio"])
    t = pd.DataFrame({"tasa_empleo": g.ocu.sum() / g.pob.sum(), "tasa_paro": g.par.sum() / (g.ocu.sum() + g.par.sum()), "n": g.n_obs.sum()})
    out = {"tasa_empleo": t[["tasa_empleo", "n"]].rename(columns={"tasa_empleo": "y"}),
           "tasa_paro": t[["tasa_paro", "n"]].rename(columns={"tasa_paro": "y"})}
    for e in ("baja", "alta"):
        ge = c[c.educ == e].groupby(["prov", "anio"])
        out[f"tasa_empleo_educ_{e}"] = pd.DataFrame({"y": ge.ocu.sum() / ge.pob.sum(), "n": ge.n_obs.sum()})
    return out


def dato_padron(cf: Cifras) -> pd.Series:
    P = p1.padron()
    m = {k: P[P.nacionalidad == k].groupby("anio").valor.sum() for k in ("total", "extranjera")}
    for k, nom, g in (("total", "NACIDOS_FUERA", "nacidos fuera"), ("extranjera", "EXTRANJEROS", "nacidos fuera de nacionalidad extranjera")):
        cf.add(f"R6_M7_PADRON_{nom}_RAZON_2004_1999", round(float(m[k].loc[2004] / m[k].loc[1999]), 2), "razón",
               f"Población {g} empadronada el 1 de enero de 2004 sobre la de 1999 ({m[k].loc[1999] / 1e6:.2f} M y {m[k].loc[2004] / 1e6:.2f} M) "
               f"({R6})", "C1", "INE, padrón (explotación por país de nacimiento y nacionalidad)", "1999-2004", "España", g)
    tot = P[P.nacionalidad == "total"].groupby(["anio", "prov"]).valor.sum().unstack(0)
    return tot[2004] - tot[1999]


def pretendencias(cf: Cifras, dM: pd.Series) -> pd.DataFrame:
    c = celdas()
    s = series(c)
    z = P7.instrumento()
    ccaa = pd.Series({k: v[1] for k, v in PROV.items()})
    dobs = (dM.reindex(z.index) / z.w).rename("dobs")
    filas = []
    for h, var in HIP.items():
        t = s[var].reset_index().pivot(index="prov", columns="anio", values=["y", "n"])
        for a0 in ((2000,) if h == "P1-E3c" else (1999, 2000)):
            y = 100 * (t[("y", 2004)] - t[("y", a0)])
            ok = (t[("n", 2004)] >= UMBRAL_CELDA) & (t[("n", a0)] >= UMBRAL_CELDA)
            yy = y[ok].reindex(z.index)
            r = P7.regresion(yy, z, ccaa)
            # variante «efecto temprano»: control del cambio observado de la población nacida fuera 1999-2004
            rr = pd.concat([yy.rename("y"), z, dobs, ccaa.rename("ccaa")], axis=1).dropna()
            X = np.column_stack([np.ones(len(rr)), rr.zA, rr.z0, rr.suma, rr.dobs])
            o = econ.ols(rr.y.to_numpy(), X, None, rr.w.to_numpy())
            filas.append({"hipotesis": h, "variable": var, "ventana": f"{a0}-2004", **r, "coef_zA_con_dobs": float(o["b"][1]),
                          "ee_con_dobs": float(o["se"][1]), "coef_dobs": float(o["b"][4]), "ee_dobs": float(o["se"][4])})
    v = pd.DataFrame(filas)
    v.to_csv(O / "pretendencia_p1.csv", index=False, float_format="%.5f")
    a3 = pd.read_csv(OUT / "a3" / "pretendencia_e3a.csv")
    ref = a3[(a3.variable == "tasa") & (a3.ventana == "1999-2004")].coef_zA.iloc[0]
    mio = v[(v.hipotesis == "P1-E3a") & (v.ventana == "1999-2004")].coef_zA.iloc[0]
    assert abs(ref - mio) < 1e-3 * max(1, abs(ref)), f"no se reproduce la pretendencia de A3.7: {ref} frente a {mio}"
    de = float(z.zA.std())
    for _, x in v.iterrows():
        k = f"{x.hipotesis.replace('-', '_')}_{x.ventana.replace('-', '_')}"
        desc = (f"Pretendencia de {x.hipotesis} ({x.variable}, nacidos en España de 16-64): Δ {x.ventana.replace('-', '→')} en pp por una "
                f"desviación típica de z_A ({de:.3f}), controlando z_P0 y la suma de cuotas; intervalo HC1; p del wild cluster bootstrap por "
                f"comunidad = {x.p_wcb_ccaa:.3f}; prueba NO limpia (la inmigración ya crecía en 1999-2004) ({R6})")
        cf.add(f"R6_M8_PRETEND_{k}", round(x.coef_zA * de, 2), "pp", desc, "C4", FUENTE, x.ventana, "50 provincias", "nacidos en España",
               nivel_ajuste="z_P0 y suma de cuotas", ic_inf=round((x.coef_zA - 1.96 * x.ee) * de, 2), ic_sup=round((x.coef_zA + 1.96 * x.ee) * de, 2))
        cf.add(f"R6_M8_PRETEND_{k}_p_WCB", round(x.p_wcb_ccaa, 3), "p", desc.replace("Pretendencia", "p (wild cluster bootstrap) de la "
               "pretendencia"), "C4", FUENTE, x.ventana, "50 provincias", "nacidos en España")
        cf.add(f"R6_M7_PRETEND_{k}_CON_DOBS", round(x.coef_zA_con_dobs * de, 2), "pp",
               desc.replace("controlando z_P0", "controlando z_P0, el cambio observado 1999-2004 de la población nacida fuera sobre la "
                            "inicial"), "C4", FUENTE, x.ventana, "50 provincias", "nacidos en España",
               nivel_ajuste="z_P0, suma de cuotas y cambio observado", ic_inf=round((x.coef_zA_con_dobs - 1.96 * x.ee_con_dobs) * de, 2),
               ic_sup=round((x.coef_zA_con_dobs + 1.96 * x.ee_con_dobs) * de, 2))
    return v


def ciclo(cf: Cifras) -> pd.DataFrame:
    c = A44.construccion()
    t = c.pivot(index="prov", columns="anio", values="cuota_cons")
    n = c.pivot(index="prov", columns="anio", values="n_obs")
    ok = (n[1999] >= UMBRAL_CELDA) & (n[2004] >= UMBRAL_CELDA)
    cic = pd.DataFrame({"d_cons_9904": (t[2004] - t[1999]).where(ok), "cons_1999": t[1999].where(ok)})
    P, E, ce = p1.padron(), p1.ecp(), p1.epa_nativos()
    Yv = p1.resultados_nativos(ce)
    ctrl0, bart, paro = p1.controles(ce)
    d, S, g, grupos, _, _ = p1.panel(p1.PRINCIPAL, P, E, Yv, (ctrl0, bart), paro)
    d = d.join(cic, on="prov")
    original = p1.W_de

    def W_con(cols):
        def f(dd, spec):
            W = original(dd, spec)
            extra = [((dd.periodo == k) * dd[v]).to_numpy(float) for v in cols for k in sorted(dd.periodo.unique())]
            return np.column_stack([W] + extra)
        return f
    pub = pd.read_csv(OUT / "cifras_clave.csv").set_index("id").valor
    filas = []
    try:
        for h in ("P1-H1", "P1-H2", "P1-E3c", "P1-E3a"):
            for nombre, cols in (("publicada", []), ("con Δ construcción 1999-2004", ["d_cons_9904"]),
                                 ("con Δ y cuota de 1999", ["d_cons_9904", "cons_1999"]), ("solo cuota de 1999", ["cons_1999"])):
                p1.W_de = W_con(cols)
                r = p1.estimar(d, S, g, grupos, p1.PRINCIPAL, HIP[h])
                conj = r.get("akm0_conjunto", [])
                filas.append({"hipotesis": h, "especificacion": nombre, "b": r["b"], "se_bhj": r["se_bhj"], "akm0_p": r["akm0_p"],
                              "akm0_inf": r["akm0_inf"], "akm0_sup": r["akm0_sup"], "F_shock": r["F_shock"], "n": r["n"],
                              "akm0_conjunto": " ∪ ".join(f"[{lo:.3f}, {hi:.3f}]" for lo, hi in conj),
                              "akm0_contiene_cero": any(lo <= 0 <= hi for lo, hi in conj)})
    finally:
        p1.W_de = original
    v = pd.DataFrame(filas)
    for h in HIP:
        b0 = v[(v.hipotesis == h) & (v.especificacion == "publicada")].b.iloc[0]
        k = f"F5_{h.replace('-', '_')}_beta"
        if k in pub.index:
            assert abs(b0 - pub[k]) < 5e-4, f"no se reproduce la β publicada de {h}"
    v.to_csv(O / "ciclo_construccion_p1.csv", index=False, float_format="%.5f")
    cid = {"con Δ construcción 1999-2004": "DCONS", "con Δ y cuota de 1999": "DCONS_NIVEL", "solo cuota de 1999": "NIVEL1999"}
    for _, x in v[v.especificacion != "publicada"].iterrows():
        b0 = v[(v.hipotesis == x.hipotesis) & (v.especificacion == "publicada")].b.iloc[0]
        cf.add(f"R6_M8_CICLO_{x.hipotesis.replace('-', '_')}_{cid[x.especificacion]}", round(x.b, 3), "pp por pp",
               f"{x.hipotesis} {x.especificacion} (control interactuado con cada periodo; IC: envolvente del conjunto AKM0 "
               f"{x.akm0_conjunto or 'no acotado'}; contiene el cero: {'sí' if x.akm0_contiene_cero else 'no'}; F al nivel del shock = "
               f"{x.F_shock:.1f}; publicada: {b0:.3f}); prueba no limpia: la Δ 1999-2004 puede ser un mediador ({R6})", "C4",
               FUENTE, "2005-2022", "50 provincias", "nacidos en España", nivel_ajuste="especificación principal más control",
               ic_inf=round(x.akm0_inf, 3) if np.isfinite(x.akm0_inf) else np.nan,
               ic_sup=round(x.akm0_sup, 3) if np.isfinite(x.akm0_sup) else np.nan)
        cf.add(f"R6_M8_CICLO_{x.hipotesis.replace('-', '_')}_{cid[x.especificacion]}_p", round(x.akm0_p, 3), "p",
               f"{x.hipotesis} {x.especificacion}: p de AKM0 sin ajustar ({R6})", "C4", FUENTE, "2005-2022", "50 provincias", "nacidos en España")
    return v


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("r6_7_pruebas_p1", "src/m1/r6_7_pruebas_p1.py")
    dM = dato_padron(cf)
    v = pretendencias(cf, dM)
    w = ciclo(cf)
    cf.escribir()
    pd.set_option("display.width", 250)
    print(v.round(4).to_string())
    print(w.drop(columns=["n"]).round(4).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
