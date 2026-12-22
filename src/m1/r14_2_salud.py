"""M1 · Ronda 14 (a posteriori, D33): uso sanitario por persona con la Encuesta de Salud de España de 2025 (y la de 2023 como contraste).

Mismo código que A3.6 (a3_6_salud.py): razón de uso por persona, nacidos fuera / nacidos en España, por tramo de edad, en tres niveles (bruto; edad y
sexo; más estudios y comunidad), con IC 95 % por bootstrap de personas estratificado por comunidad (B = 300, SEED). Las preguntas de consultas (I1-I4),
hospital (J1, J3), urgencias (J9, J10) y medicamentos recetados (K1) tienen el mismo enunciado y periodo de referencia que las de la EESE 2020
(N48-N51, O66, O68, O78, O79, P85). Cambia el modo de recogida (primero por internet, después en persona) y la EESE coincidió en parte con la
pandemia: no se interpreta la diferencia entre ediciones como un cambio del uso. La ESdE no publica las secciones censales: el diseño completo no se
reproduce. Celdas con < 50 observaciones, suprimidas.
Salidas: output/r14/salud_razones.csv, salud_segunda_generacion.csv y output/cifras/r14_2_salud.csv.
"""
from __future__ import annotations

import io
import sys
import zipfile
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a3_6_salud as A  # noqa: E402
from comun import OUT, RAW, SEED, Cifras  # noqa: E402

O = OUT / "r14"
R14 = "a posteriori (ronda 14)"
PERIODO = {2023: "2023", 2025: "2025-2026"}
NIVEL_ID = {"bruto": "BRUTO", "edad y sexo": "EDADSEXO", "completo": "COMPLETO"}


def fuente(anio: int) -> str:
    return f"ESdE {anio} (INE, microdatos de adultos)"


def esde(anio: int) -> pd.DataFrame:
    with zipfile.ZipFile(RAW / "r14" / "grandes" / f"esde_datos_{anio}.zip") as z:
        with zipfile.ZipFile(io.BytesIO(z.read(f"ESdEadulto_{anio}.zip"))) as y:
            nombre = next(n for n in y.namelist() if n.endswith((f"ESdEadulto_{anio}.tab", f"ESdEadulto_{anio}.csv")))
            d = pd.read_csv(io.BytesIO(y.read(nombre)), sep="\t", dtype=str)
    d = d.apply(lambda s: s.str.strip())
    n = {c: pd.to_numeric(d[c], errors="coerce") for c in ("EDADa", "I1", "I2", "I3", "I4", "J1", "J3", "J9", "J10", "K1", "FACTORADULTO")}
    # mismos criterios que A3.6: 98/99 y 998/999, sin dato; sin consulta en cuatro semanas, sin ingreso o sin urgencias, cero
    gp = n["I2"].where(n["I2"] < 98).where(n["I1"] == 1, 0).where(n["I1"].isin([1, 2, 3, 4]))
    es = n["I4"].where(n["I4"] < 98).where(n["I3"] == 1, 0).where(n["I3"].isin([1, 2, 3, 4]))
    hosp = n["J3"].where(n["J3"] < 998).where(n["J1"] == 1, 0).where(n["J1"].isin([1, 2]))
    urg = n["J10"].where(n["J10"] < 998).where(n["J9"] == 1, 0).where(n["J9"].isin([1, 2]))
    far = (n["K1"] == 1).astype(float).where(n["K1"].isin([1, 2]))
    return pd.DataFrame({"edad": n["EDADa"], "sexo": d["SEXOa"].map({"1": "hombre", "2": "mujer"}), "ccaa": d["CCAA"].astype(str),
                         "educ": A.educ3(d["NIVEST"]), "factor": n["FACTORADULTO"], "nacido_fuera": d["A1a"] == "2", "nac_esp": d["A1a"] == "1",
                         "padre_madre_fuera": (d["A1c"] == "2") | (d["A1e"] == "2"), "padre_madre_esp": (d["A1c"] == "1") & (d["A1e"] == "1"),
                         "consultas": 13 * (gp + es), "hosp": hosp, "urg": urg, "far": far})


def tarea(a: tuple) -> list[dict]:
    anio, k, tramo, comp = a
    d = esde(anio)
    rng = np.random.default_rng([SEED, anio, k])
    if comp == "nacido_fuera":
        return A.razones(d, f"ESDE{anio}", "nacido_fuera", "nac_esp", [tramo], rng)
    e = d[d.nac_esp].assign(seg=lambda x: x.padre_madre_fuera, ref2=lambda x: x.padre_madre_esp)
    return A.razones(e[e.seg | e.ref2], f"ESDE{anio}", "seg", "ref2", [tramo], rng)


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    tareas = [(a, k, t, "nacido_fuera") for a in (2025, 2023) for k, t in enumerate(A.TRAMOS)] + [(2025, 9, A.TRAMOS[-1], "seg")]
    with Pool(4) as p:
        r = pd.DataFrame([f for fs in p.map(tarea, tareas, chunksize=1) for f in fs])
    sg, r = r[r.comparacion == "seg"], r[r.comparacion == "nacido_fuera"]
    r.to_csv(O / "salud_razones.csv", index=False, float_format="%.5f")
    sg.to_csv(O / "salud_segunda_generacion.csv", index=False, float_format="%.5f")
    cf = Cifras("r14_2_salud", "src/m1/r14_2_salud.py")
    for x in r[~r.suprimida].itertuples():
        anio = int(x.encuesta[-4:])
        if anio == 2023 and x.tramo not in ("15mas", "35_54"):
            continue   # contraste: el conjunto y el tramo que decide la lectura; el resto, en el CSV
        tr = {"15mas": "15 años y más", "75mas": "75 años y más"}.get(x.tramo, x.tramo.replace("_", "-") + " años")
        cf.add(f"R14_{x.encuesta}_RAZON_{x.servicio.upper()}_{x.tramo.upper()}_{NIVEL_ID[x.nivel_ajuste]}", round(x.razon, 2), "razón (nativos = 1)",
               f"Uso relativo de {A.VARS[x.servicio]}: nacidos fuera / nacidos en España, {tr}, {x.nivel_ajuste} (n nacidos fuera = {x.n_grupo}; IC por "
               f"bootstrap estratificado por comunidad) ({R14})", "C4", fuente(anio), PERIODO[anio], "España", "nacidos fuera", nivel_ajuste=x.nivel_ajuste,
               ic_inf=round(x.ic_inf, 2), ic_sup=round(x.ic_sup, 2))
    x = r[(r.encuesta == "ESDE2025") & r.tramo.isin(["15_34", "35_54", "55_74"]) & (r.nivel_ajuste == "bruto")]
    cf.add("R14_ESDE2025_CELDAS_MAYOR1", int((x.razon > 1).sum()), f"celdas de {len(x)}", f"Celdas tramo de edad × servicio (15-74 años, cuatro servicios) con "
           f"razón bruta mayor que 1 (con IC 95 % por encima de 1: {int((x.ic_inf > 1).sum())}) ({R14})", "C4", fuente(2025), PERIODO[2025], "España",
           "nacidos fuera", nivel_ajuste="bruto")
    d = esde(2025)
    cf.add("R14_ESDE2025_N_NACIDOS_FUERA", int(d.nacido_fuera.sum()), "personas (muestra)", f"Adultos nacidos fuera en la muestra de la ESdE 2025 (de {len(d)}) "
           f"({R14})", "C1", fuente(2025), PERIODO[2025], "España", "nacidos fuera")
    cf.escribir()
    print(r[["encuesta", "tramo", "servicio", "nivel_ajuste", "n_grupo", "razon", "ic_inf", "ic_sup"]].round(2).to_string())
    print(sg[["servicio", "nivel_ajuste", "n_grupo", "razon", "ic_inf", "ic_sup"]].round(2).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
