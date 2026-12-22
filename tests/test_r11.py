"""Ronda 11: hogares con tasa de jefatura por edad y gasto en educación a cargo de los progenitores."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src" / "m1"))
R = RAIZ / "output" / "r11"


def _c() -> pd.DataFrame:
    return pd.read_csv(RAIZ / "output" / "cifras_clave.csv").set_index("id")


def test_hogares_suman_y_cuadran_con_las_cifras():
    t, c = pd.read_csv(R / "hogares_por_edad.csv"), _c()
    s = (t.variacion * t.tasa_jefatura).groupby(t.grupo).sum() / 1e3
    assert round(s["España"]) == c.valor["R11_HOG_EDAD_ESPANA"] and round(s["nacidos fuera"]) == c.valor["R11_HOG_EDAD_FUERA"]
    assert (t[t.e5 < 15].tasa_jefatura == 0).all() and t.tasa_jefatura.between(0, 1).all() and (t.n_muestral >= 50).all()


def test_la_mayor_bajada_de_nacidos_en_espana_es_de_30_a_44():
    v = pd.read_csv(R / "hogares_por_edad.csv").query("grupo == 'España'").set_index("e5").variacion
    assert v.loc[30:44].sum() < 3 * v.loc[:29].sum() < 0


def test_mover_conserva_el_total_y_es_simetrico():
    import r11_2_educacion_hijos as r
    d = pd.DataFrame({"edad": [40, 41, 10, 35, 8], "grupo_padres": [None, None, None, None, "Resto UE"], "PE010": [2, 2, 1, 2, 1]})
    c = pd.DataFrame({"w": [2.0, 1.0, 2.0, 1.0, 1.0], "gas_educacion": [0.0, 0, 100, 0, 60], "gastos": [0.0, 0, 100, 0, 60], "neta": [0.0, 0, -100, 0, -60]})
    p = pd.DataFrame({"hijo": [2, 2, 4], "prog": [0, 1, 3], "k": [2, 2, 1]})
    m = r.mover(c, d, p, "todos")
    assert np.allclose(m.gas_educacion, [50, 100, 0, 60, 0]) and np.isclose((m.neta * m.w).sum(), (c.neta * c.w).sum())
    assert np.allclose(r.mover(c, d, p, "solo_seggen").gas_educacion, [0, 0, 100, 60, 0])


def test_frases_de_la_tercera_regla():
    c = _c()
    v = c.valor
    assert v["R11_EDUC_BRUTA_nacidos_fuera_MEDIO_POSITIVAS"] == 16
    x = c.loc["R11_EDUC_BRUTA_Resto_del_mundo_MEDIO_IC"]
    assert x.ic_inf < 0 < x.ic_sup
    for g in ("Resto_UE", "Resto_del_mundo"):   # «a igual edad y sexo ningún signo del escenario principal cambia»
        assert np.sign(v[f"R11_EDUC_EST_{g}_MEDIO"]) == np.sign(v[f"F4_NETA_EST_DIF_NAT_{g}_2024"])
    q = pd.read_csv(R / "educacion_combinaciones.csv").query("medida == 'dif_nat_est' and grupo != 'nacidos fuera'")
    s = q.assign(s=np.sign(q.valor)).pivot_table(index=["convencion", "calibrar", "sanidad", "indirectos", "capital", "grupo"], columns="hijos", values="s")
    assert (s.hijo == s.todos).all()
