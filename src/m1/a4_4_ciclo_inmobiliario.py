"""M1-A4 · Bloque 4 (a posteriori): mejora 10, control del ciclo inmobiliario anterior a 2005 y jackknife de P1-E3a con él
(docs/ampliacion_a4.md, 4). Solo verificación (capa C4): NO cambia la clasificación (ASOCIACIÓN) de P1-E3a ni ninguna cifra de F5.

Control: variación 1999→2004, en puntos, de la cuota del empleo en construcción (ACT1 = 4, CNAE-93 45) entre los ocupados nacidos en
España de 16-64 años, por provincia, con los microdatos trimestrales de la EPA 1999-2004 (medias de los cuatro trimestres; mismos
filtros que A3, bloque 7: registros de nivel 1, región de nacimiento extranjera en blanco). Es anterior al periodo A, así que no lo
contamina el tratamiento. Entra en la especificación principal de P1 como el control de construcción de 2005 ya existente:
interactuado con cada periodo (A, B, C). Variante: además la cuota de 1999 interactuada. Jackknife: se quita cada comunidad autónoma
con el control. Inferencia como en F5 (AKM0 y error BHJ; F al nivel del shock).
Visados de dirección de obra y valor tasado de la vivienda libre por provincia de 1999-2004 (Ministerio de Transportes / Vivienda):
el servidor de series (apps.fomento.gob.es/BoletinOnline2) respondió 503 a la descarga automática el 07-12-2026; no se intenta
sortear. NO ESTIMABLE con ellos en esta ampliación (se dice); el control se apoya solo en la EPA.
Salidas: data/processed/a4/epa9904_construccion.csv, output/a4/ciclo_inmobiliario_e3a.csv, ciclo_inmobiliario_jackknife.csv y
cifras A4_B4_*.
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
import a3_comun as C3  # noqa: E402
import a3_7_pretendencia_epa as P7  # noqa: E402
import a4_comun as C  # noqa: E402
import f5_p1_shiftshare as p1  # noqa: E402
from comun import UMBRAL_CELDA, Cifras  # noqa: E402
from territorio import PROV  # noqa: E402

CAMPOS = P7.CAMPOS + [("act", 65, 66)]
Y = "tasa_empleo_educ_baja"
FUENTE = "EPA 1999-2004 y 2005-2022, padrón y ECP (INE)"


def trimestre(ruta: Path) -> pd.DataFrame:
    with zipfile.ZipFile(ruta) as z:
        txt = z.read(next(n for n in z.namelist() if re.search(r"datos_\dt\d\d", n, re.I)))
    d = pd.read_fwf(io.BytesIO(txt), colspecs=[(a, b) for _, a, b in CAMPOS], names=[c for c, _, _ in CAMPOS], dtype=str,
                    keep_default_na=False)
    d = d[(d.nivel == "1") & d.e5.isin(P7.E6) & d.aoi.isin(["03", "04"]) & (d.reg.str.strip() == "")]
    m = re.search(r"(\d)t(\d\d)", ruta.name)
    anio = 1900 + int(m.group(2)) if int(m.group(2)) > 50 else 2000 + int(m.group(2))
    w = pd.to_numeric(d.f, errors="coerce")
    return pd.DataFrame({"anio": anio, "prov": d.prov.str.zfill(2), "w": w, "cons": (d.act.str.strip() == "4").astype(float)})


def construccion() -> pd.DataFrame:
    p = C.PROC_A4 / "epa9904_construccion.csv"
    if p.exists():
        return pd.read_csv(p, dtype={"prov": str})
    filas = []
    for ruta in sorted((C3.RAW_A3 / "grandes").glob("epa_datos_*.zip")):
        d = trimestre(ruta)
        g = d.assign(wc=d.w * d.cons).groupby(["anio", "prov"])
        filas.append(pd.DataFrame({"ocu": g.w.sum(), "ocu_cons": g.wc.sum(), "n_obs": g.size()}).reset_index())
    c = pd.concat(filas).groupby(["anio", "prov"]).sum().reset_index()
    c["cuota_cons"] = 100 * c.ocu_cons / c.ocu
    C.PROC_A4.mkdir(parents=True, exist_ok=True)
    c.to_csv(p, index=False, float_format="%.4f")
    return c


def main() -> int:
    C.O.mkdir(parents=True, exist_ok=True)
    c = construccion()
    t = c.pivot(index="prov", columns="anio", values="cuota_cons")
    n = c.pivot(index="prov", columns="anio", values="n_obs")
    ok = (n[1999] >= UMBRAL_CELDA) & (n[2004] >= UMBRAL_CELDA)
    ciclo = pd.DataFrame({"d_cons_9904": (t[2004] - t[1999]).where(ok), "cons_1999": t[1999].where(ok)})
    P, E, ce = p1.padron(), p1.ecp(), p1.epa_nativos()
    Yv = p1.resultados_nativos(ce)
    ctrl0, bart, paro = p1.controles(ce)
    d, S, g, grupos, _, _ = p1.panel(p1.PRINCIPAL, P, E, Yv, (ctrl0, bart), paro)
    d = d.join(ciclo, on="prov")
    assert d.d_cons_9904.notna().all(), "provincia sin control"
    original = p1.W_de

    def W_con(cols):
        def f(dd, spec):
            W = original(dd, spec)
            extra = [((dd.periodo == k) * dd[v]).to_numpy(float) for v in cols for k in sorted(dd.periodo.unique())]
            return np.column_stack([W] + extra)
        return f
    filas, jk = [], []
    ccaa = d.prov.map(lambda p: PROV[p][1])
    try:
        for nombre, cols in (("publicada", []), ("con Δ construcción 1999-2004", ["d_cons_9904"]),
                             ("con Δ y cuota de 1999", ["d_cons_9904", "cons_1999"])):
            p1.W_de = W_con(cols)
            r = p1.estimar(d, S, g, grupos, p1.PRINCIPAL, Y)
            filas.append({"especificacion": nombre, "b": r["b"], "se_bhj": r["se_bhj"], "akm0_p": r["akm0_p"], "akm0_inf": r["akm0_inf"],
                          "akm0_sup": r["akm0_sup"], "acotado": r["akm0_acotado"], "F_shock": r["F_shock"], "n": r["n"],
                          # ronda 6, F6 (a posteriori; descriptivo): el conjunto AKM0 como unión de intervalos, no solo su envolvente
                          "akm0_conjunto": " ∪ ".join(f"[{lo:.3f}, {hi:.3f}]" for lo, hi in r.get("akm0_conjunto", [])),
                          "akm0_contiene_cero": any(lo <= 0 <= hi for lo, hi in r.get("akm0_conjunto", []))})
            if nombre == "con Δ construcción 1999-2004":
                for k in sorted(ccaa.unique()):
                    m = (ccaa != k).to_numpy()
                    rj = p1.estimar(d[m].reset_index(drop=True), S[m], g, grupos, p1.PRINCIPAL, Y)
                    jk.append({"ccaa_excluida": k, "b": rj["b"], "akm0_p": rj["akm0_p"], "F_shock": rj["F_shock"]})
    finally:
        p1.W_de = original
    r = pd.DataFrame(filas)
    jk = pd.DataFrame(jk)
    pub = pd.read_csv(Path(C.OUT) / "cifras_clave.csv").set_index("id").valor
    assert abs(r.b.iloc[0] - pub["F5_P1_E3a_beta"]) < 5e-4, "no se reproduce la β publicada de P1-E3a"
    r.to_csv(C.O / "ciclo_inmobiliario_e3a.csv", index=False, float_format="%.5f")
    jk.to_csv(C.O / "ciclo_inmobiliario_jackknife.csv", index=False, float_format="%.5f")
    cf = Cifras("a4_4_ciclo_inmobiliario", "src/m1/a4_4_ciclo_inmobiliario.py")
    nat = ciclo.d_cons_9904
    cf.add("A4_B4_D_CONS_9904_MEDIANA", round(float(nat.median()), 1), "pp", "Variación 1999-2004 de la cuota del empleo en construcción "
           f"de los nacidos en España de 16-64 años: mediana provincial (intervalo: mínimo y máximo de {int(nat.notna().sum())} provincias) "
           f"({C.A4})", "C1", "EPA 1999-2004 (INE, microdatos)", "1999-2004", "50 provincias", "nacidos en España",
           ic_inf=round(float(nat.min()), 1), ic_sup=round(float(nat.max()), 1))
    cid = {"con Δ construcción 1999-2004": "DCONS", "con Δ y cuota de 1999": "DCONS_NIVEL"}
    for _, x in r.iloc[1:].iterrows():
        k = cid[x.especificacion]
        cf.add(f"A4_B4_E3a_{k}", round(x.b, 3), "pp por pp", f"P1-E3a {x.especificacion} (control interactuado con cada periodo; IC: "
               f"envolvente del conjunto AKM0, acotado = {bool(x.acotado)}; F al nivel del shock = {x.F_shock:.1f}; publicada: "
               f"{r.b.iloc[0]:.3f}); verificación, no cambia la clasificación ({C.A4})", "C4", FUENTE, "2005-2022", "50 provincias",
               "nacidos en España con educación baja", nivel_ajuste="especificación principal más control", clasificacion="ASOCIACIÓN",
               ic_inf=round(x.akm0_inf, 3) if np.isfinite(x.akm0_inf) else np.nan,
               ic_sup=round(x.akm0_sup, 3) if np.isfinite(x.akm0_sup) else np.nan)
        cf.add(f"A4_B4_E3a_{k}_p", round(x.akm0_p, 3), "p", f"P1-E3a {x.especificacion}: p de AKM0 sin ajustar ({C.A4})", "C4", FUENTE,
               "2005-2022", "50 provincias", "nacidos en España con educación baja")
    cf.add("A4_B4_JK_E3a_DCONS", round(float(jk.b.median()), 2), "pp por pp", f"P1-E3a con el control de Δ construcción 1999-2004: mediana "
           f"de β al excluir una comunidad autónoma cada vez ({len(jk)} exclusiones; intervalo: mínimo y máximo; {int((jk.b < 0).sum())} "
           f"negativas) ({C.A4})", "C4", FUENTE, "2005-2022", "provincias", "nacidos en España con educación baja", clasificacion="ASOCIACIÓN",
           ic_inf=round(float(jk.b.min()), 2), ic_sup=round(float(jk.b.max()), 2))
    cf.add("A4_B4_JK_E3a_DCONS_RECHAZA", int((jk.akm0_p < 0.05).sum()), "especificaciones", "P1-E3a con el control: exclusiones en las que "
           f"AKM0 rechaza β = 0 al 5 % sin ajuste (de {len(jk)}) ({C.A4})", "C4", FUENTE, "2005-2022", "provincias", "nacidos en España")
    cf.escribir()
    print(r.round(4).to_string())
    print(jk.round(3).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
