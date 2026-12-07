"""M1-A3 · Bloque 2 (a posteriori): mejora 17, brecha de empleo a igual edad por sexo (docs/ampliacion_a3.md, 2).

Mismos datos y definiciones que la afirmación F4 (EPA, celdas de data/processed/epa_celdas.csv.gz, último año completo, origen por
país de nacimiento, tasa de empleo 16-64, año 2025): para hombres y para mujeres por separado, brecha del conjunto de nacidos fuera y de cada
grupo frente a los nacidos en España del mismo sexo en los tres niveles (bruto; edad; edad, educación, años de residencia y
provincia), Oaxaca-Blinder de la brecha bruta (composición por edad, educación y provincia, y resto) y tasas brutas a 25-54 años.
EE agrupados por provincia; la EPA no publica estratos ni conglomerados (se dice). Celdas con < 50 observaciones, suprimidas.
No sustituye ninguna cifra de F4; el veredicto de F4 no se toca.
Salidas: output/a3/empleo_sexo_tres_niveles.csv, empleo_sexo_oaxaca.csv, empleo_sexo_tasas.csv y cifras A3_B2_*.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a3_comun as C  # noqa: E402
from comun import PROC, UMBRAL_CELDA, Cifras  # noqa: E402
from niveles import oaxaca_celdas, tres_niveles  # noqa: E402

EPA = "EPA (INE, microdatos trimestrales)"
SEXOS = {"hombre": "H", "mujer": "M"}
PL = {"hombre": "hombres", "mujer": "mujeres"}


def main() -> int:
    C.O.mkdir(parents=True, exist_ok=True)
    c = pd.read_csv(PROC / "epa_celdas.csv.gz", dtype={"prov": str})
    c = c[c.origen_def == "nacimiento"]
    ult = 2025   # el mismo año que F4 (f3_empleo.py); 2026 tiene solo dos trimestres en estas celdas
    c = c[c.anio == ult]
    b = c[c.edad6 != "65+"].assign(tasa=lambda x: x.ocu / x.pob)
    cf = Cifras("a3_2_empleo_sexo", "src/m1/a3_2_empleo_sexo.py")
    filas, ox, tasas = [], [], []
    for sx, k in SEXOS.items():
        x = b[b.sexo == sx]
        for agr, d in (("FUERA", x.assign(grupo=np.where(x.grupo == "España", "España", "FUERA"))), ("grupos", x)):
            t = tres_niveles(d, "tasa", "pob", nivel1=("edad6",))
            t["sexo"], t["agrupacion"] = sx, agr
            filas.append(t)
            if agr == "FUERA":
                for _, r in t.iterrows():
                    cf.add(f"A3_B2_EMP_BRECHA_FUERA_{k}_{r.nivel_ajuste.replace(' ', '_')}_{ult}", round(100 * r.brecha, 1), "pp",
                           f"Brecha de tasa de empleo 16-64 de los nacidos fuera frente a los nacidos en España, {PL[sx]} ({r.nivel_ajuste}; "
                           f"en el nivel 2 el ajuste es por edad, al ser un solo sexo) ({C.A3})",
                           "C1" if r.nivel_ajuste == "bruto" else "C4", EPA, str(ult), "España", "nacidos fuera", nivel_ajuste=r.nivel_ajuste,
                           ic_inf=round(100 * (r.brecha - 1.96 * r.ee), 1), ic_sup=round(100 * (r.brecha + 1.96 * r.ee), 1))
        f = x.assign(grupo=np.where(x.grupo == "España", "España", "FUERA"))
        r = oaxaca_celdas(f, "tasa", "pob", "FUERA", covs=("edad6", "educ", "prov"))
        ox.append({"sexo": sx, "grupo": "FUERA", **r, "n_muestral": f.loc[f.grupo == "FUERA", "n_obs"].sum()})
        cf.add(f"A3_B2_EMP_OAXACA_RESTO_FUERA_{k}_{ult}", round(100 * r["resto"], 1), "pp",
               f"Parte de la brecha bruta de empleo 16-64 de los nacidos fuera, {PL[sx]}, no explicada por edad, educación y provincia "
               f"(Oaxaca-Blinder; composición: {100 * r['composicion']:.1f} pp) ({C.A3})", "C4", EPA, str(ult), "España", "nacidos fuera",
               nivel_ajuste="Oaxaca (edad, educación, provincia)")
        for tramo, edades in (("25_54", ["25-34", "35-44", "45-54"]),):
            y = x[x.edad6.isin(edades)]
            g = y.assign(f=np.where(y.grupo == "España", "España", "FUERA")).groupby("f")[["ocu", "pob", "n_obs"]].sum()
            for g_, rr in g.iterrows():
                tasas.append({"sexo": sx, "tramo": tramo, "grupo": g_, "tasa": rr.ocu / rr.pob, "n_muestral": rr.n_obs})
                cf.add(f"A3_B2_EMP_TASA_{'ESP' if g_ == 'España' else 'FUERA'}_{k}_{tramo}_{ult}", round(100 * rr.ocu / rr.pob, 1),
                       "% de la población", f"Tasa de empleo {tramo.replace('_', '-')}, {PL[sx]}, "
                       f"{'nacidos en España' if g_ == 'España' else 'nacidos fuera'} ({C.A3})", "C1", EPA, str(ult), "España",
                       "nacidos en España" if g_ == "España" else "nacidos fuera")
    tn = pd.concat(filas, ignore_index=True)
    tn.to_csv(C.O / "empleo_sexo_tres_niveles.csv", index=False, float_format="%.5f")
    o = pd.DataFrame(ox)
    o.loc[o.n_muestral < UMBRAL_CELDA, ["brecha", "composicion", "resto"]] = np.nan
    o.to_csv(C.O / "empleo_sexo_oaxaca.csv", index=False, float_format="%.5f")
    t = pd.DataFrame(tasas)
    assert (t.n_muestral >= UMBRAL_CELDA).all()
    t.to_csv(C.O / "empleo_sexo_tasas.csv", index=False, float_format="%.5f")
    # grupos por sexo a igual edad: cuántos tienen brecha negativa con IC que excluye el cero (variación interna)
    g = tn[(tn.agrupacion == "grupos") & (tn.nivel_ajuste == "edad y sexo")].dropna(subset=["brecha"])
    for sx, k in SEXOS.items():
        x = g[g.sexo == sx]
        neg = int(((x.brecha + 1.96 * x.ee) < 0).sum())
        pos = int(((x.brecha - 1.96 * x.ee) > 0).sum())
        cf.add(f"A3_B2_EMP_GRUPOS_NEG_{k}_{ult}", neg, f"grupos de {len(x)}", f"Grupos de origen con brecha de empleo negativa a igual "
               f"edad, {PL[sx]} (IC 95 % por debajo de cero; con IC por encima de cero: {pos}) ({C.A3})", "C4", EPA, str(ult), "España",
               "nacidos fuera, por grupo", nivel_ajuste="edad")
    cf.escribir()
    print(f"a3_2_empleo_sexo: {len(cf.filas)} cifras")
    return 0


if __name__ == "__main__":
    sys.exit(main())
