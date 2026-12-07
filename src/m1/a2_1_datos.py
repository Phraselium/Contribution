"""M1-A2 · Bloque 1 (a posteriori): agregados de la EPA con rama y ocupación (2008T1-2026T3), afiliación por sección y
provincia (2012-2026) y actualización descriptiva hasta el 3T de 2026. Sin red.

- EPA: lee los trimestres de data/raw/epa/grandes (registrados en las fases 2-7, solo lectura) desde 2008T1 y, solo para A2, la
  edición nueva data/raw/a2/grandes/epa_datos_3t26.zip. Reutiliza f2_epa.trimestre (mismas definiciones de grupo, educación,
  residencia y actividad) añadiendo las variables SIDI1 (situación de inactividad), ACTA (rama del último empleo si lo dejó hace
  menos de un año) y DESEA (desea trabajar). Salidas (derivadas, ignoradas por git; se regeneran con este script):
  data/processed/a2/grandes/epa_ocupados.csv.gz (ocupados por año, trimestre, provincia, grupo, sexo, edad, educación, residencia,
  rama y ocupación) y epa_poblacion.csv.gz (16-64 por relación con la actividad y situación de inactividad), y
  data/processed/a2/epa_nacionalidad.csv.gz (ocupados por nacionalidad, rama y ocupación).
- Afiliación: tablas 5m09/5m25 (extranjeros) y 04m09/04m25 (total) de la TGSS, medias anuales de los afiliados medios mensuales
  (RG y RETA) por provincia y sección: data/processed/a2/afiliacion_seccion.csv.gz.
- Actualización (C1): tasas de empleo y paro por origen en 2026T1-T3 frente a 2025T1-T3; paro registrado y contratos de
  extranjeros (SEPE, noviembre de 2026); titulares del IMV por nacionalidad (octubre de 2026).
Las cifras congeladas de las fases 2-7 no cambian: nada de esto se escribe en sus ficheros.
"""
from __future__ import annotations

import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import f2_epa  # noqa: E402
from a2_comun import A2, EPA, PROC_A2, RAW_A2, leer_px  # noqa: E402
from comun import RAW, UMBRAL_CELDA, Cifras  # noqa: E402

EXTRA = ["SIDI1", "ACTA", "DESEA"]
DIM_OCU = ["anio", "trim", "PROV", "g_nac", "sexo", "edad6", "educ", "resid", "sector", "ocup"]
DIM_POB = ["anio", "trim", "g_nac", "sexo", "edad6", "educ", "estado", "sidi", "acta", "desea"]


def _trimestre(ruta: str):
    f2_epa.COLS = list(dict.fromkeys(f2_epa.COLS + EXTRA))
    d = f2_epa.trimestre(Path(ruta))
    if ruta.endswith("epa_datos_3t26.zip"):
        d["anio"], d["trim"] = 2026, 3
    for c in EXTRA:
        if c not in d:
            d[c] = ""
    d["ocup"] = d["OCUP1"].where(d["ocu"] == 1)
    d["n"] = 1
    d["hw"] = d["horas"] * d["w"]
    o = d[d["ocu"] == 1].groupby(DIM_OCU, dropna=False).agg(ocu=("w", "sum"), horas=("hw", "sum"), n=("n", "sum")).reset_index()
    p = d[d["edad"].between(16, 64)].copy()
    p["estado"] = np.select([p["ocu"] == 1, p["par"] == 1], ["ocupado", "parado"], "inactivo")
    p["sidi"] = p["SIDI1"].where(p["estado"] == "inactivo", "")
    p["acta"] = p["ACTA"].where(p["estado"] != "ocupado", "")
    p["desea"] = p["DESEA"].where(p["estado"] == "inactivo", "")
    pb = p.groupby(DIM_POB, dropna=False).agg(pob=("w", "sum"), n=("n", "sum")).reset_index()
    nc = d[d["ocu"] == 1].groupby(["anio", "trim", "g_ncl", "sector", "ocup"], dropna=False).agg(ocu=("w", "sum"), n=("n", "sum"))
    return o, pb, nc.reset_index()


def epa() -> None:
    zips = [str(p) for p in sorted((RAW / "epa" / "grandes").glob("datos_?t??.zip")) if int(p.stem[-2:]) >= 8]
    zips.append(str(RAW_A2 / "grandes" / "epa_datos_3t26.zip"))
    with ProcessPoolExecutor(max_workers=6) as ex:
        res = list(ex.map(_trimestre, zips))
    (PROC_A2 / "grandes").mkdir(parents=True, exist_ok=True)
    o = pd.concat([r[0] for r in res], ignore_index=True).rename(columns={"PROV": "prov", "g_nac": "grupo", "n": "n_obs"})
    pb = pd.concat([r[1] for r in res], ignore_index=True).rename(columns={"g_nac": "grupo", "n": "n_obs"})
    nc = pd.concat([r[2] for r in res], ignore_index=True).rename(columns={"g_ncl": "grupo", "n": "n_obs"})
    o.to_csv(PROC_A2 / "grandes" / "epa_ocupados.csv.gz", index=False)
    pb.to_csv(PROC_A2 / "grandes" / "epa_poblacion.csv.gz", index=False)
    nc.to_csv(PROC_A2 / "epa_nacionalidad.csv.gz", index=False)
    print(f"a2_1_datos: EPA {len(zips)} trimestres ({o.anio.min()}-{o.anio.max()}); {len(o)} celdas de ocupados, {len(pb)} de población")


SEC = re.compile(r"^([A-U])\.")


def _afi(nombre: str, ext: bool) -> pd.DataFrame:
    d = leer_px(RAW / "admin" / nombre)
    col = {k: next(c for c in d.columns if c.lower().startswith(k)) for k in ("per", "prov", "secc", "r")}
    d = d[d[col["r"]].str.upper().str.startswith("TOTAL")]
    if ext:
        d = d[d["UEnoUE"].str.upper().str.startswith("TOTAL")]
    d = d.assign(seccion=d[col["secc"]].str.extract(SEC)[0].fillna("TOTAL"),
                 prov=d[col["prov"]].str.extract(r"^(\d+)\.")[0].str.zfill(2).fillna("00"),
                 anio=d[col["per"]].str[:4].astype(int))
    return d.groupby(["anio", "prov", "seccion"])["valor"].mean().rename("extranjeros" if ext else "total").reset_index()


def afiliacion() -> pd.DataFrame:
    a = RAW / "admin"
    f = {k: next(a.glob(p)).name for k, p in (("e09", "ss_px_ext_5m09*"), ("e25", "ss_px_ext_5m25*"), ("t09", "ss_px_04m09*"),
                                              ("t25", "ss_px_04m25*"))}
    out = []
    for cnae, e, t in (("CNAE-09", f["e09"], f["t09"]), ("CNAE-25", f["e25"], f["t25"])):
        x = _afi(e, True).merge(_afi(t, False), on=["anio", "prov", "seccion"], how="outer")
        x["cnae"] = cnae
        out.append(x)
    d = pd.concat(out, ignore_index=True)
    PROC_A2.mkdir(parents=True, exist_ok=True)
    d.to_csv(PROC_A2 / "afiliacion_seccion.csv.gz", index=False)
    print(f"a2_1_datos: afiliación {len(d)} filas, años {d.anio.min()}-{d.anio.max()}")
    return d


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return np.nan


def sepe(cf: Cifras) -> None:
    x = pd.read_excel(RAW_A2 / "sepe_avance_202611.xls", sheet_name=None, header=None)
    # PAG 32: serie mensual del paro registrado de extranjeros (total en la columna 3)
    s = x["PAG 32"].fillna("")
    filas, anio = [], None
    for _, r in s.iterrows():
        t = " ".join(str(v) for v in r.values).upper()
        m = re.search(r"AÑO\s+(\d{4})", t)
        if m:
            anio = int(m.group(1))
        m2 = re.match(r"^\s*(\d{2})\s*$", str(r.values[1])) if len(r.values) > 1 else None
        if anio and m2:
            filas.append((anio, int(m2.group(1)), _num(r.values[3])))
    p = pd.DataFrame(filas, columns=["anio", "mes", "paro_ext"]).dropna()
    nov = p[p.mes == 11].set_index("anio")["paro_ext"]
    cf.add("A2_SEPE_PARO_EXT_2026_11", int(nov[2026]), "personas",
           f"Paro registrado de extranjeros en noviembre de 2026 ({A2})", "C1", "SEPE, datos avance (noviembre de 2026)",
           "2026-11", "España", "extranjeros")
    cf.add("A2_SEPE_PARO_EXT_VAR_2026_11", round(100 * (nov[2026] / nov[2025] - 1), 1), "%",
           f"Variación interanual del paro registrado de extranjeros, noviembre de 2026 frente a noviembre de 2025 ({A2})", "C1",
           "SEPE, datos avance (noviembre de 2026)", "2025-11 a 2026-11", "España", "extranjeros")
    p.to_csv(PROC_A2 / "sepe_paro_extranjeros.csv", index=False)


def imv(cf: Cifras) -> None:
    x = pd.read_excel(RAW_A2 / "imv_dossier_202610.xlsx", sheet_name=None, header=None)
    h = next(v for k, v in x.items() if k.startswith("IMV. 1.5"))
    tot = None
    for _, r in h.iterrows():
        vals = [v for v in r.values if pd.notna(v)]
        if vals and str(vals[0]).strip().upper().startswith("TOTAL"):
            nums = [_num(v) for v in vals[1:] if not np.isnan(_num(v))]
            tot = nums
            break
    if tot and len(tot) >= 5:
        titulares, _, _, esp, ext = tot[:5]
        cf.add("A2_IMV_TITULARES_EXT_2026_10", round(100 * ext / titulares, 1), "% de titulares",
               f"Titulares del IMV de nacionalidad extranjera, nómina de octubre de 2026 ({A2})", "C1",
               "INSS, dosier del IMV (octubre de 2026)", "2026-10", "España", "extranjeros")


def actualizacion(cf: Cifras) -> None:
    pb = pd.read_csv(PROC_A2 / "grandes" / "epa_poblacion.csv.gz", dtype={"sidi": str, "acta": str, "desea": str})
    pb = pb[pb.trim <= 3]
    pb["fuera"] = np.where(pb.grupo == "España", "España", "nacidos fuera")
    filas = []
    for (a, g), x in pb[pb.anio.isin([2025, 2026])].groupby(["anio", "fuera"]):
        ocu = x.loc[x.estado == "ocupado", "pob"].sum()
        par = x.loc[x.estado == "parado", "pob"].sum()
        filas.append({"anio": a, "grupo": g, "tasa_empleo": ocu / x.pob.sum(), "tasa_paro": par / (ocu + par), "n_muestral": x.n_obs.sum()})
    t = pd.DataFrame(filas)
    t.to_csv(PROC_A2 / "actualizacion_epa_t1t3.csv", index=False)
    for _, r in t[t.anio == 2026].iterrows():
        g = "ESP" if r.grupo == "España" else "FUERA"
        r25 = t[(t.anio == 2025) & (t.grupo == r.grupo)].iloc[0]
        cf.add(f"A2_EPA_TASA_EMPLEO_{g}_2026T1T3", round(100 * r.tasa_empleo, 1), "% (16-64)",
               f"Tasa de empleo 16-64, media de 2026T1-T3 ({A2}; 2025T1-T3: {100 * r25.tasa_empleo:.1f})", "C1", EPA,
               "2026T1-T3", "España", r.grupo)
        cf.add(f"A2_EPA_TASA_PARO_{g}_2026T1T3", round(100 * r.tasa_paro, 1), "%",
               f"Tasa de paro, media de 2026T1-T3 ({A2}; 2025T1-T3: {100 * r25.tasa_paro:.1f})", "C1", EPA, "2026T1-T3", "España",
               r.grupo)
    assert (t.n_muestral >= UMBRAL_CELDA).all()


def main() -> int:
    PROC_A2.mkdir(parents=True, exist_ok=True)
    if "--sin-epa" not in sys.argv:
        epa()
    afiliacion()
    cf = Cifras("a2_1_datos", "src/m1/a2_1_datos.py")
    actualizacion(cf)
    sepe(cf)
    imv(cf)
    cf.escribir()
    print("a2_1_datos: hecho;", len(cf.filas), "cifras")
    return 0


if __name__ == "__main__":
    sys.exit(main())
