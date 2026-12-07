"""M1-A2 · Bloque 3 (a posteriori): concentración sectorial y ocupacional por origen. Descriptivo (C1; el D esperado al azar,
C4). Sin red.

Medidas (src/m1/a2_comun.py): disimilitud de Duncan (D), especialización de Krugman (K), HHI y cociente de localización (LQ).
- EPA: D entre nacidos fuera y nacidos en España por rama (2008-) y por gran grupo de ocupación (2011-); D de cada grupo de origen
  frente a los nacidos en España; D dentro de cada nivel educativo, de cada sexo y por años de residencia (variación interna); K y
  HHI de cada grupo. Junto a cada D se da el D esperado si el reparto fuera aleatorio con los mismos tamaños muestrales (sesgo
  de muestras pequeñas), por remuestreo con SEED.
- Afiliación (registros completos): D por sección entre extranjeros y no extranjeros (2012-2025), K por provincia (estructura de
  los afiliados extranjeros frente al total de la provincia), LQ por provincia y sección (2025) y mapa por provincia.
Salidas en output/a2/concentracion_*.csv y output/a2/figuras/; cifras en output/cifras/a2_3_concentracion.csv.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import f7_figuras  # noqa: E402
import territorio  # noqa: E402
from a2_2_sectores import anual, ocupados  # noqa: E402
from a2_comun import A2, AFI, EPA, GRUPOS_EPA, OCUPACIONES, PROC_A2, RAMAS, SECCIONES, O, duncan, duncan_aleatorio, hhi, krugman  # noqa: E402
from comun import UMBRAL_CELDA, Cifras, rng  # noqa: E402

ULT = 2025


def _d(x: pd.DataFrame, col: str, a: str, b: str, r) -> dict:
    p = x.pivot_table(index=col, columns="g", values="ocu", aggfunc="sum", fill_value=0.0)
    n = x.pivot_table(index=col, columns="g", values="n_obs", aggfunc="sum", fill_value=0)
    if a not in p or b not in p:
        return {"D": np.nan, "D_aleatorio": np.nan, "n_muestral": 0}
    nm = int(min(n[a].sum(), n[b].sum()))
    if nm < UMBRAL_CELDA:
        return {"D": np.nan, "D_aleatorio": np.nan, "n_muestral": nm}
    return {"D": duncan(p[a], p[b]), "D_aleatorio": duncan_aleatorio(n[a].to_numpy(), n[b].to_numpy(), r), "n_muestral": nm}


def epa(cf: Cifras) -> None:
    r = rng()
    d = ocupados()
    d = d[d.sector.isin(RAMAS)]
    d["fuera"] = np.where(d.grupo == "España", "España", "nacidos fuera")
    filas = []
    for col, desde, cats in (("sector", 2008, RAMAS), ("ocup", 2011, OCUPACIONES)):
        x = d[(d.anio >= desde) & d[col].isin(cats)]
        a = anual(x, ["fuera", "grupo", "educ", "sexo", "resid", col])
        for anio, y in a.groupby("anio"):
            filas.append({"anio": anio, "dimension": col, "comparacion": "nacidos fuera / España", "subgrupo": "todos",
                          **_d(y.assign(g=y.fuera), col, "nacidos fuera", "España", r)})
            if anio in (2011, 2019, ULT, 2026):
                for g in GRUPOS_EPA[1:]:
                    filas.append({"anio": anio, "dimension": col, "comparacion": f"{g} / España", "subgrupo": "todos",
                                  **_d(y[y.grupo.isin([g, "España"])].assign(g=lambda z: z.grupo), col, g, "España", r)})
                for v, vals in (("educ", ["baja", "media", "alta"]), ("sexo", ["hombre", "mujer"])):
                    for k in vals:
                        z = y[y[v] == k]
                        filas.append({"anio": anio, "dimension": col, "comparacion": "nacidos fuera / España",
                                      "subgrupo": f"{v}={k}", **_d(z.assign(g=z.fuera), col, "nacidos fuera", "España", r)})
                for k in ("0-4", "5-9", "10-19", "20+"):
                    z = y[(y.resid == k) | (y.fuera == "España")]
                    filas.append({"anio": anio, "dimension": col, "comparacion": "nacidos fuera / España",
                                  "subgrupo": f"residencia={k}", **_d(z.assign(g=z.fuera), col, "nacidos fuera", "España", r)})
    t = pd.DataFrame(filas)
    t.loc[t.n_muestral < UMBRAL_CELDA, ["D", "D_aleatorio"]] = np.nan
    t.to_csv(O / "concentracion_duncan_epa.csv", index=False)
    for col, nom in (("sector", "RAMA"), ("ocup", "OCUP")):
        for anio in ((2008 if col == "sector" else 2011), ULT):
            x = t[(t.dimension == col) & (t.anio == anio) & (t.subgrupo == "todos") & (t.comparacion == "nacidos fuera / España")].iloc[0]
            cf.add(f"A2_DUNCAN_{nom}_FUERA_{anio}", round(x.D, 3), "índice (0-1)",
                   f"Disimilitud de Duncan entre nacidos fuera y nacidos en España por {'rama de actividad (10)' if col == 'sector' else 'gran grupo de ocupación (10)'} "
                   f"({A2}; D esperado con reparto aleatorio: {x.D_aleatorio:.3f})", "C1", EPA, str(anio), "España", "nacidos fuera")
        for sub in ("educ=baja", "educ=media", "educ=alta", "residencia=0-4", "residencia=5-9", "residencia=10-19", "residencia=20+"):
            x = t[(t.dimension == col) & (t.anio == ULT) & (t.subgrupo == sub)]
            if len(x) and pd.notna(x.iloc[0].D):
                cf.add(f"A2_DUNCAN_{nom}_FUERA_{ULT}_{sub.replace('=', '_').replace('+', 'mas').replace('-', '_')}",
                       round(x.iloc[0].D, 3), "índice (0-1)",
                       f"Disimilitud de Duncan entre nacidos fuera y nacidos en España por {'rama' if col == 'sector' else 'ocupación'}, "
                       f"solo {sub.replace('educ=', 'educación ').replace('residencia=', 'nacidos fuera con años de residencia ')} ({A2})",
                       "C1", EPA, str(ULT), "España", "nacidos fuera")
        for g in GRUPOS_EPA[1:]:
            x = t[(t.dimension == col) & (t.anio == ULT) & (t.comparacion == f"{g} / España")]
            if len(x) and pd.notna(x.iloc[0].D):
                cf.add(f"A2_DUNCAN_{nom}_{g.replace(' ', '_')}_{ULT}", round(x.iloc[0].D, 3), "índice (0-1)",
                       f"Disimilitud de Duncan entre nacidos en {g} y nacidos en España por {'rama' if col == 'sector' else 'ocupación'} ({A2})",
                       "C1", EPA, str(ULT), "España", g)
    # K y HHI por grupo (2025)
    kh = []
    for col, cats in (("sector", RAMAS), ("ocup", OCUPACIONES)):
        a = anual(d[(d.anio == ULT) & d[col].isin(cats)], ["grupo", col])
        tot = a.groupby(col)["ocu"].sum()
        for g, y in a.groupby("grupo"):
            s = y.set_index(col)["ocu"]
            kh.append({"anio": ULT, "dimension": col, "grupo": g, "krugman": krugman(s, tot), "hhi": hhi(s),
                       "n_muestral": int(y.n_obs.sum())})
        f = a[a.grupo != "España"].groupby(col)["ocu"].sum()
        kh.append({"anio": ULT, "dimension": col, "grupo": "nacidos fuera", "krugman": krugman(f, tot), "hhi": hhi(f),
                   "n_muestral": int(a[a.grupo != "España"].n_obs.sum())})
    kh = pd.DataFrame(kh)
    kh.loc[kh.n_muestral < UMBRAL_CELDA, ["krugman", "hhi"]] = np.nan
    kh.to_csv(O / "concentracion_krugman_hhi_epa.csv", index=False)
    for _, x in kh[kh.grupo.isin(["nacidos fuera", "España"])].iterrows():
        nom = "RAMA" if x.dimension == "sector" else "OCUP"
        g = "FUERA" if x.grupo == "nacidos fuera" else "ESP"
        cf.add(f"A2_HHI_{nom}_{g}_{ULT}", round(x.hhi, 3), "índice (1/10-1)",
               f"Herfindahl de la distribución de los ocupados {'nacidos fuera' if g == 'FUERA' else 'nacidos en España'} por "
               f"{'rama (10)' if nom == 'RAMA' else 'gran grupo de ocupación (10)'} ({A2})", "C1", EPA, str(ULT), "España", x.grupo)
        cf.add(f"A2_KRUGMAN_{nom}_{g}_{ULT}", round(x.krugman, 3), "índice (0-2)",
               f"Especialización de Krugman de los ocupados {'nacidos fuera' if g == 'FUERA' else 'nacidos en España'} frente al empleo "
               f"total por {'rama' if nom == 'RAMA' else 'ocupación'} ({A2})", "C1", EPA, str(ULT), "España", x.grupo)


def afiliacion(cf: Cifras) -> None:
    a = pd.read_csv(PROC_A2 / "afiliacion_seccion.csv.gz", dtype={"prov": str})
    a = a[(a.cnae == "CNAE-09") & (a.seccion != "TOTAL") & (a.seccion != "U")].copy()
    a["no_ext"] = a.total - a.extranjeros
    nac = a[(a.prov == "00") & (a.anio >= 2012)]   # extranjeros por sección: desde 2012
    filas = [{"anio": k, "D": duncan(x.set_index("seccion").extranjeros, x.set_index("seccion").no_ext)} for k, x in nac.groupby("anio")]
    dt = pd.DataFrame(filas)
    dt.to_csv(O / "concentracion_duncan_afiliacion.csv", index=False)
    for anio in (2012, ULT):
        cf.add(f"A2_DUNCAN_AFI_SECCION_{anio}", round(float(dt.loc[dt.anio == anio, "D"].iloc[0]), 3), "índice (0-1)",
               f"Disimilitud de Duncan por sección CNAE (20) entre afiliados extranjeros y no extranjeros (RG y RETA; {A2})", "C1",
               AFI, str(anio), "España", "extranjeros")
    p = a[(a.prov != "00") & (a.anio == ULT)].copy()
    ext_nac = nac[nac.anio == ULT].extranjeros.sum() / nac[nac.anio == ULT].total.sum()
    p["lq"] = (p.extranjeros / p.total) / ext_nac
    p.loc[p.total < UMBRAL_CELDA, "lq"] = np.nan          # celdas muy pequeñas (riesgo de identificación)
    p["etiqueta"] = p.seccion.map(SECCIONES)
    p["provincia"] = p.prov.map(territorio.nombre)
    p.to_csv(O / "concentracion_lq_provincia_seccion.csv", index=False)
    kp = []
    for prov, x in p.groupby("prov"):
        s = x.set_index("seccion")
        kp.append({"prov": prov, "provincia": territorio.nombre(prov), "cuota_ext": s.extranjeros.sum() / s.total.sum(),
                   "krugman_ext_vs_total": krugman(s.extranjeros, s.total), "duncan_ext_no_ext": duncan(s.extranjeros, s.no_ext),
                   "hhi_ext": hhi(s.extranjeros), "afiliados_ext": s.extranjeros.sum()})
    kp = pd.DataFrame(kp)
    kp.to_csv(O / "concentracion_provincias.csv", index=False)
    cf.add(f"A2_DUNCAN_AFI_PROV_MEDIANA_{ULT}", round(kp.duncan_ext_no_ext.median(), 3), "índice (0-1)",
           f"Mediana provincial de la disimilitud de Duncan por sección entre afiliados extranjeros y no extranjeros ({A2})", "C1", AFI,
           str(ULT), "52 provincias", "extranjeros")
    for etq, fila in (("MAX", kp.loc[kp.duncan_ext_no_ext.idxmax()]), ("MIN", kp.loc[kp.duncan_ext_no_ext.idxmin()])):
        cf.add(f"A2_DUNCAN_AFI_PROV_{etq}_{ULT}", round(fila.duncan_ext_no_ext, 3), "índice (0-1)",
               f"Disimilitud de Duncan por sección entre afiliados extranjeros y no extranjeros, provincia con el valor "
               f"{'máximo' if etq == 'MAX' else 'mínimo'}: {fila.provincia} ({A2})", "C1", AFI, str(ULT), fila.provincia, "extranjeros")
    # mapas por provincia (NUTS3)
    f7_figuras.F = O / "figuras"
    f7_figuras.F.mkdir(parents=True, exist_ok=True)
    n3 = {n: v for prov, v in kp.set_index("prov").duncan_ext_no_ext.items() for n in territorio.PROV[prov][3]}
    f7_figuras.mapa(n3, 3, f"Disimilitud por sección: afiliados extranjeros frente al resto, {ULT}", "a2_mapa_duncan_provincias.png",
                    "D de Duncan", extent=(-10, 4.6, 34.6, 44.2), canarias=True)
    for s in ("A", "F", "I"):
        x = p[p.seccion == s].set_index("prov").lq
        n3 = {n: v for prov, v in x.items() for n in territorio.PROV[prov][3]}
        f7_figuras.mapa(n3, 3, f"Cociente de localización de los afiliados extranjeros, {SECCIONES[s]}, {ULT}",
                        f"a2_mapa_lq_{s}.png", "LQ (1 = media nacional)", extent=(-10, 4.6, 34.6, 44.2), canarias=True)


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("a2_3_concentracion", "src/m1/a2_3_concentracion.py")
    epa(cf)
    afiliacion(cf)
    cf.escribir()
    print("a2_3_concentracion: hecho;", len(cf.filas), "cifras")
    return 0


if __name__ == "__main__":
    sys.exit(main())
