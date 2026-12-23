"""M1 · Ronda 15 (a posteriori, D36): empleo por lugar de nacimiento con los cuatro últimos trimestres de la EPA (4T 2025 a 3T 2026).

Mismas celdas (f2_epa.agregar_trimestre), grupos, estimadores (niveles.tres_niveles) y supresión que F3 y A3.2: solo cambia el periodo.
Una media de cuatro trimestres se compara con otra (2014, 2025), de modo que no hay salto estacional. Antes de escribir nada, el mismo
código debe reproducir las cifras publicadas de 2025. Los EE se agrupan por provincia; la EPA no publica estratos ni conglomerados.
Lee microdatos grandes no versionados (checksum en data/fuentes.csv) y deja las celdas en data/processed/epa_celdas_movil.csv.gz;
sin los microdatos, trabaja con esas celdas. Salidas: output/r15/empleo_*.csv y cifras R15_EMP_*.
"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import f2_epa  # noqa: E402
from comun import OUT, PROC, RAW, UMBRAL_CELDA, Cifras  # noqa: E402
from niveles import tres_niveles  # noqa: E402

O = OUT / "r15"
MOVIL = PROC / "epa_celdas_movil.csv.gz"
ZIPS = [RAW / "epa/grandes/datos_4t25.zip", RAW / "epa/grandes/datos_1t26.zip", RAW / "epa/grandes/datos_2t26.zip",
        RAW / "a2/grandes/epa_datos_3t26.zip"]
EPA = "EPA (INE, microdatos trimestrales)"
PER = "4T2025-3T2026"
SEXOS = {"hombre": ("H", "hombres"), "mujer": ("M", "mujeres")}


def celdas_movil() -> pd.DataFrame:
    if not all(z.exists() for z in ZIPS):
        return pd.read_csv(MOVIL, dtype={"prov": str})
    with ProcessPoolExecutor(max_workers=2) as ex:
        c = pd.concat([r[0] for r in ex.map(f2_epa.agregar_trimestre, map(str, ZIPS))], ignore_index=True)
    c = c[c.origen_def == "nacimiento"]
    dims = ["PROV", "origen_def", "grupo", "sexo", "edad6", "educ", "resid"]
    c = c.groupby(dims, dropna=False)[["pob", "act", "ocu", "par", "n"]].sum().reset_index()
    for v in ("pob", "act", "ocu", "par"):
        c[v] = c[v] / len(ZIPS)
    c = c.rename(columns={"PROV": "prov", "n": "n_obs"})
    c.to_csv(MOVIL, index=False, compression={"method": "gzip", "mtime": 0})
    return pd.read_csv(MOVIL, dtype={"prov": str})


def resumen(c: pd.DataFrame) -> dict:
    """Todas las magnitudes del capítulo de trabajo para un periodo (media de cuatro trimestres)."""
    b = c[c.edad6 != "65+"].assign(tasa=lambda x: x.ocu / x.pob, f=lambda x: np.where(x.grupo == "España", "España", "FUERA"))
    s = b.groupby("f")[["ocu", "pob"]].sum()
    tot = c.assign(f=np.where(c.grupo == "España", "España", "FUERA")).groupby("f")[["ocu", "act", "par"]].sum()
    niv = [tres_niveles(b.assign(grupo=b.f), "tasa", "pob").assign(sexo="ambos"), tres_niveles(b, "tasa", "pob").assign(sexo="ambos")]
    niv += [tres_niveles(b[b.sexo == sx].assign(grupo=b.f), "tasa", "pob", nivel1=("edad6",)).assign(sexo=sx) for sx in SEXOS]
    return {"tasa": 100 * s.ocu / s.pob, "paro": 100 * tot.par / tot.act, "ocupados": tot.ocu, "niveles": pd.concat(niv, ignore_index=True)}


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    c = pd.read_csv(PROC / "epa_celdas.csv.gz", dtype={"prov": str})
    c = c[c.origen_def == "nacimiento"]
    # 1. el mismo código reproduce lo publicado para 2025
    pub = pd.read_csv(OUT / "cifras_clave.csv").set_index("id")["valor"].astype(str)
    v25 = resumen(c[c.anio == 2025])
    n = v25["niveles"]
    for sx, (k, _) in SEXOS.items():
        for niv in ("bruto", "edad y sexo", "completo"):
            r = n[(n.sexo == sx) & (n.nivel_ajuste == niv)].iloc[0]
            assert round(100 * r.brecha, 1) == float(pub[f"A3_B2_EMP_BRECHA_FUERA_{k}_{niv.replace(' ', '_')}_2025"]), (sx, niv)
    assert round(v25["tasa"]["FUERA"], 1) == float(pub["F3_EMP_TASA_FUERA_2025"])
    # 2. periodo nuevo
    v = resumen(celdas_movil())
    t = v["niveles"]
    assert (t.n_muestral >= UMBRAL_CELDA).all()
    t.to_csv(O / "empleo_niveles.csv", index=False, float_format="%.5f")
    cf = Cifras("r15_1_empleo", "src/m1/r15_1_empleo.py")
    nom = {"España": "nacidos en España", "FUERA": "nacidos fuera"}
    for g in ("España", "FUERA"):
        cf.add(f"R15_EMP_TASA_{g}", round(v["tasa"][g], 1), "% (16-64)", f"Tasa de empleo 16-64, {nom[g]}, cuatro últimos trimestres", "C1",
               EPA, PER, "España", nom[g])
        cf.add(f"R15_EMP_PARO_{g}", round(v["paro"][g], 1), "%", f"Tasa de paro, {nom[g]}, cuatro últimos trimestres", "C1", EPA, PER,
               "España", nom[g])
    for _, r in t[t.grupo == "FUERA"].iterrows():
        k = SEXOS.get(r.sexo, ("T", "ambos sexos"))
        cf.add(f"R15_EMP_BRECHA_{k[0]}_{r.nivel_ajuste.replace(' ', '_')}", round(100 * r.brecha, 1), "pp",
               f"Brecha de tasa de empleo 16-64 de los nacidos fuera frente a los nacidos en España, {k[1]} ({r.nivel_ajuste})",
               "C1" if r.nivel_ajuste == "bruto" else "C4", EPA, PER, "España", "nacidos fuera", nivel_ajuste=r.nivel_ajuste,
               ic_inf=round(100 * (r.brecha - 1.96 * r.ee), 1), ic_sup=round(100 * (r.brecha + 1.96 * r.ee), 1))
    for _, r in t[(t.grupo != "FUERA") & (t.nivel_ajuste != "completo")].iterrows():
        cf.add(f"R15_EMP_BRECHA_{r.grupo}_{r.nivel_ajuste.replace(' ', '_')}", round(100 * r.brecha, 1), "pp",
               f"Brecha de tasa de empleo 16-64 frente a los nacidos en España, {r.grupo} ({r.nivel_ajuste})",
               "C1" if r.nivel_ajuste == "bruto" else "C4", EPA, PER, "España", r.grupo, nivel_ajuste=r.nivel_ajuste,
               ic_inf=round(100 * (r.brecha - 1.96 * r.ee), 1), ic_sup=round(100 * (r.brecha + 1.96 * r.ee), 1))
    o14 = c[c.anio == 2014].assign(f=lambda x: np.where(x.grupo == "España", "España", "FUERA")).groupby("f").ocu.sum()
    d = v["ocupados"] - o14
    cf.add("R15_EMP_CONTRIB_FUERA", round(100 * d["FUERA"] / d.sum(), 1), "% del aumento", "Parte del aumento de la ocupación entre 2014 y "
           "los cuatro últimos trimestres que corresponde a nacidos fuera (contabilidad, no causal)", "C1", EPA, f"2014 a {PER}", "España",
           "nacidos fuera")
    cf.add("R15_EMP_AUMENTO", round(d.sum() / 1e6, 2), "millones", "Aumento de la ocupación entre 2014 y los cuatro últimos trimestres", "C1",
           EPA, f"2014 a {PER}", "España", "todos")
    cf.add("R15_EMP_AUMENTO_ESPANA", round(d["España"] / 1e6, 2), "millones", "Aumento de la ocupación de los nacidos en España entre 2014 "
           "y los cuatro últimos trimestres", "C1", EPA, f"2014 a {PER}", "España", "nacidos en España")
    cf.escribir()
    print(f"r15_1_empleo: {len(cf.filas)} cifras")
    return 0


if __name__ == "__main__":
    sys.exit(main())
