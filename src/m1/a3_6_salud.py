"""M1-A3 · Bloque 6 (a posteriori): mejora 9, uso sanitario con la EESE 2020 frente a la ENSE 2017 (docs/ampliacion_a3.md, 6).

Razón de uso por persona, nacidos fuera / nacidos en España (país de nacimiento), por tramo amplio de edad (los de F4 y A4: 15-34, 35-54,
55-74, 75+) y para el conjunto de 15 años y más, en los tres niveles: bruto (cociente de medias ponderadas, la definición de F4);
ajustado por edad (años quinquenales) y sexo; y ajustado además por estudios (tres niveles) y comunidad autónoma (sin años de residencia,
que ninguna de las dos encuestas trae). Las razones ajustadas son (media de los nativos + diferencia ajustada) / media de los nativos,
con la diferencia ajustada de una regresión ponderada por el factor de elevación. IC 95 % por bootstrap de personas estratificado por
comunidad (B = 300, SEED=20261019); ninguna de las dos encuestas publica las secciones censales del muestreo, así que el diseño completo
no se reproduce (se dice).

Servicios (por persona y año): consultas de primaria y especialista (consultas en cuatro semanas × 13), días u noches de hospital,
visitas a urgencias y uso de medicamentos recetados en dos semanas (proporción). ENSE 2017: días de hospital ≈ ingresos × días del
último ingreso (definición de F2); EESE 2020: noches totales ingresado (O68), que es la medida directa. Mismo código para las dos.
Campo de la EESE: julio de 2019 a julio de 2020; el fichero no trae fecha de entrevista, así que no se puede separar lo anterior a la
pandemia (se dice). Segunda generación (nacidos en España con al menos un progenitor nacido fuera, E1C y E1E de la EESE) por separado
frente a los nacidos en España de padre y madre nacidos en España, solo para 15 años y más. Celdas con < 50 observaciones, suprimidas.
No recalcula la variante «observado» de F4 ni ninguna cifra de F6: es comparación.
Salidas: output/a3/salud_razones.csv, salud_segunda_generacion.csv y cifras A3_B6_*.
"""
from __future__ import annotations

import io
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a3_comun as C  # noqa: E402
from comun import PROC, SEED, UMBRAL_CELDA, Cifras  # noqa: E402

VARS = {"consultas": "consultas de primaria y especialista", "hosp": "días de hospital", "urg": "urgencias",
        "far": "uso de medicamentos recetados"}
TRAMOS = [("15_34", 15, 34), ("35_54", 35, 54), ("55_74", 55, 74), ("75mas", 75, 200), ("15mas", 15, 200)]
NIVELES = ("bruto", "edad y sexo", "completo")
B = 300
FUENTE = {"EESE": "EESE 2020 (INE, microdatos de adultos)", "ENSE": "ENSE 2017 (INE, microdatos de adultos)"}


def educ3(x: pd.Series) -> pd.Series:
    """Códigos 02-09 de las dos encuestas: hasta primera etapa de secundaria, bajo; bachillerato y FP media, medio; FP superior y
    universidad, alto."""
    x = pd.to_numeric(x, errors="coerce")
    return pd.Series(np.select([x.between(2, 5), x.between(6, 7), x.between(8, 9)], ["bajo", "medio", "alto"], "nd"), index=x.index)


def eese() -> pd.DataFrame:
    with zipfile.ZipFile(C.RAW_A3 / "grandes" / "eese_datos_2020_individual.zip") as z:
        nombre = next(n for n in z.namelist() if n.endswith("EESEadulto_2020.csv"))
        d = pd.read_csv(io.BytesIO(z.read(nombre)), sep="\t", dtype=str)
    d = d.apply(lambda s: s.str.strip())
    n = {c: pd.to_numeric(d[c], errors="coerce") for c in ("EDADa", "N48", "N49", "N50", "N51", "O66", "O68", "O78", "O79", "P85",
                                                         "FACTORADULTO")}
    # 98/99, 998/999: no sabe / no contesta. Sin consulta en cuatro semanas (N48, N50 ≠ 1) o sin ingreso / urgencias: cero.
    gp = n["N49"].where(n["N49"] < 98).where(n["N48"] == 1, 0).where(n["N48"].isin([1, 2, 3, 4]))
    es = n["N51"].where(n["N51"] < 98).where(n["N50"] == 1, 0).where(n["N50"].isin([1, 2, 3, 4]))
    hosp = n["O68"].where(n["O68"] < 998).where(n["O66"] == 1, 0).where(n["O66"].isin([1, 2]))
    urg = n["O79"].where(n["O79"] < 998).where(n["O78"] == 1, 0).where(n["O78"].isin([1, 2]))
    far = (n["P85"] == 1).astype(float).where(n["P85"].isin([1, 2]))
    return pd.DataFrame({"edad": n["EDADa"], "sexo": d["SEXOa"].map({"1": "hombre", "2": "mujer"}), "ccaa": d["CCAA"].astype(str),
                         "educ": educ3(d["ESTUDIOS"]), "factor": n["FACTORADULTO"],
                         "nacido_fuera": d["E1_1"] == "2", "nac_esp": d["E1_1"] == "1",
                         "padre_madre_fuera": (d["E1C"] == "2") | (d["E1E"] == "2"),
                         "padre_madre_esp": (d["E1C"] == "1") & (d["E1E"] == "1"),
                         "consultas": 13 * (gp + es), "hosp": hosp, "urg": urg, "far": far})


def ense() -> pd.DataFrame:
    s = pd.read_csv(PROC / "ense_uso.csv.gz")
    s = s[s.poblacion == "adulto"]
    return pd.DataFrame({"edad": s.edad, "sexo": s.sexo, "ccaa": s.CCAA.astype(str), "educ": educ3(s.nivest), "factor": s.factor,
                         "nacido_fuera": s.nacido_fuera.astype(bool), "nac_esp": ~s.nacido_fuera.astype(bool),
                         # la misma suma que perfil_sanitario de F4: una consulta sin dato de un tipo cuenta como cero
                         "consultas": s.consultas_ap.fillna(0) + s.consultas_esp.fillna(0), "hosp": s.dias_hosp.fillna(0),
                         "urg": s.urgencias, "far": s.med_receta})


def diseno(g: pd.DataFrame, nivel: str, grupo: str) -> np.ndarray:
    cols = [np.ones(len(g)), g[grupo].to_numpy(float)]
    if nivel != "bruto":
        cols.append(pd.get_dummies(g.e5.astype(str) + g.sexo, drop_first=True).to_numpy(float))
    if nivel == "completo":
        cols.append(pd.get_dummies(g.educ, drop_first=True).to_numpy(float))
        cols.append(pd.get_dummies(g.ccaa, drop_first=True).to_numpy(float))
    return np.column_stack(cols)


def razon(y: np.ndarray, X: np.ndarray, w: np.ndarray, ref: np.ndarray) -> float:
    """(media ponderada de la referencia + coeficiente del grupo) / media ponderada de la referencia."""
    mref = np.average(y[ref], weights=w[ref])
    sw = np.sqrt(w)
    b = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
    return (mref + b[1]) / mref if mref > 0 else np.nan


def razones(d: pd.DataFrame, encuesta: str, grupo: str, ref_col: str, tramos, rng) -> list[dict]:
    filas = []
    for t, lo, hi in tramos:
        a = d[d.edad.between(lo, hi) & (d[grupo] | d[ref_col])].copy()
        a["e5"] = (a.edad.clip(upper=85) // 5) * 5
        for v in VARS:
            g = a.dropna(subset=[v, "factor"]).reset_index(drop=True)
            n_g, n_r = int(g[grupo].sum()), int((~g[grupo]).sum())
            y, w, ref = g[v].to_numpy(float), g.factor.to_numpy(float), (~g[grupo]).to_numpy()
            estr = [np.flatnonzero((g.ccaa == c).to_numpy()) for c in g.ccaa.unique()]
            for nivel in NIVELES:
                fila = {"encuesta": encuesta, "comparacion": grupo, "tramo": t, "servicio": v, "nivel_ajuste": nivel,
                        "n_grupo": n_g, "n_referencia": n_r,
                        "media_grupo": np.average(y[~ref], weights=w[~ref]) if n_g else np.nan,
                        "media_referencia": np.average(y[ref], weights=w[ref])}
                if n_g < UMBRAL_CELDA:
                    filas.append({**fila, "razon": np.nan, "ic_inf": np.nan, "ic_sup": np.nan, "suprimida": True})
                    continue
                X = diseno(g, nivel, grupo)
                r = razon(y, X, w, ref)
                bs = []
                for _ in range(B):
                    i = np.concatenate([rng.choice(e, len(e)) for e in estr])
                    bs.append(razon(y[i], X[i], w[i], ref[i]))
                lo_, hi_ = np.nanpercentile(bs, [2.5, 97.5])
                filas.append({**fila, "razon": r, "ic_inf": lo_, "ic_sup": hi_, "suprimida": False})
    return filas


def main() -> int:
    C.O.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    e, s = eese(), ense()
    filas = razones(e, "EESE", "nacido_fuera", "nac_esp", TRAMOS, rng) + razones(s, "ENSE", "nacido_fuera", "nac_esp", TRAMOS, rng)
    r = pd.DataFrame(filas)
    # control: la razón bruta de la ENSE con este código reproduce la de F4/F6 (output/f4/razones_uso_sanitario_ense.csv)
    f4 = pd.read_csv(C.OUT / "f4" / "razones_uso_sanitario_ense.csv").set_index("amplio")
    for t in ("15_34", "35_54", "55_74"):
        for v in VARS:
            x = r[(r.encuesta == "ENSE") & (r.tramo == t) & (r.servicio == v) & (r.nivel_ajuste == "bruto")].razon.iloc[0]
            assert abs(x - f4.loc[t.replace("_", "-"), f"razon_{v}"]) < 1e-6, (t, v, x)
    r.to_csv(C.O / "salud_razones.csv", index=False, float_format="%.5f")
    # segunda generación (solo EESE): nacidos en España con al menos un progenitor nacido fuera frente a los de padre y madre nacidos aquí
    e2 = e[e.nac_esp].assign(seg=lambda x: x.padre_madre_fuera & ~x.nacido_fuera, ref2=lambda x: x.padre_madre_esp)
    e2 = e2[e2.seg | e2.ref2]
    sg = pd.DataFrame(razones(e2, "EESE", "seg", "ref2", [("15mas", 15, 200)], rng))
    sg.to_csv(C.O / "salud_segunda_generacion.csv", index=False, float_format="%.5f")

    cf = Cifras("a3_6_salud", "src/m1/a3_6_salud.py")
    nivel_id = {"bruto": "BRUTO", "edad y sexo": "EDADSEXO", "completo": "COMPLETO"}
    for _, x in r[~r.suprimida].iterrows():
        if x.encuesta == "ENSE" and not (x.tramo == "15mas" or x.nivel_ajuste != "bruto"):
            continue   # las brutas por tramo de la ENSE ya están publicadas en F6 (F6_ENSE_RAZON_*) y se reproducen exactamente
        tr = {"15mas": "15 años y más", "75mas": "75 años y más"}.get(x.tramo, x.tramo.replace("_", "-") + " años")
        cf.add(f"A3_B6_{x.encuesta}_RAZON_{x.servicio.upper()}_{x.tramo.upper()}_{nivel_id[x.nivel_ajuste]}", round(x.razon, 2),
               "razón (nativos = 1)", f"Uso relativo de {VARS[x.servicio]}: nacidos fuera / nacidos en España, {tr}, {x.nivel_ajuste} "
               f"(n nacidos fuera = {x.n_grupo}; IC por bootstrap estratificado por comunidad) ({C.A3})", "C4", FUENTE[x.encuesta],
               "2019-2020" if x.encuesta == "EESE" else "2017", "España", "nacidos fuera", nivel_ajuste=x.nivel_ajuste,
               ic_inf=round(x.ic_inf, 2), ic_sup=round(x.ic_sup, 2))
    # la frase de A4 («no es mayor en la mayoría de los tramos y partidas»): celdas tramo × servicio de 15-74 años con razón bruta > 1
    for enc in ("EESE", "ENSE"):
        x = r[(r.encuesta == enc) & r.tramo.isin(["15_34", "35_54", "55_74"]) & (r.nivel_ajuste == "bruto")]
        sig = int((x.ic_inf > 1).sum())
        cf.add(f"A3_B6_{enc}_CELDAS_MAYOR1", int((x.razon > 1).sum()), f"celdas de {len(x)}", f"Celdas tramo de edad × servicio (15-74 "
               f"años, cuatro servicios) con razón bruta nacidos fuera / nacidos en España mayor que 1 (con IC 95 % por encima de 1: {sig}) "
               f"({C.A3})", "C4", FUENTE[enc], "2019-2020" if enc == "EESE" else "2017", "España", "nacidos fuera", nivel_ajuste="bruto")
    n_f = int(e.nacido_fuera.sum())
    cf.add("A3_B6_EESE_N_NACIDOS_FUERA", n_f, "personas (muestra)", f"Adultos nacidos fuera en la muestra de la EESE 2020 (de {len(e)}) "
           f"({C.A3})", "C1", FUENTE["EESE"], "2019-2020", "España", "nacidos fuera")
    for _, x in sg[~sg.suprimida].iterrows():
        cf.add(f"A3_B6_EESE_SEGGEN_RAZON_{x.servicio.upper()}_{nivel_id[x.nivel_ajuste]}", round(x.razon, 2), "razón (padres nativos = 1)",
               f"Uso relativo de {VARS[x.servicio]}: nacidos en España con al menos un progenitor nacido fuera / nacidos en España de padre y "
               f"madre nacidos en España, 15 años y más, {x.nivel_ajuste} (n = {x.n_grupo}) ({C.A3})", "C4", FUENTE["EESE"], "2019-2020",
               "España", "segunda generación", nivel_ajuste=x.nivel_ajuste, ic_inf=round(x.ic_inf, 2), ic_sup=round(x.ic_sup, 2))
    if len(sg):
        cf.add("A3_B6_EESE_SEGGEN_N", int(sg.n_grupo.iloc[0]), "personas (muestra)", "Adultos nacidos en España con al menos un progenitor "
               f"nacido fuera en la muestra de la EESE 2020 (incluye hijos de emigrantes españoles nacidos fuera) ({C.A3})", "C1",
               FUENTE["EESE"], "2019-2020", "España", "segunda generación")
    cf.escribir()
    print(f"a3_6_salud: {len(cf.filas)} cifras")
    return 0


if __name__ == "__main__":
    sys.exit(main())
