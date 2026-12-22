"""Ronda 14 (D33): población, sanidad y salario con la edición más reciente."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src" / "m1"))
R = RAIZ / "output" / "r14"


def _c():
    return pd.read_csv(RAIZ / "output" / "cifras_clave.csv").set_index("id")


def test_hogares_enlazan_con_la_ronda_11_y_suman():
    t, c = pd.read_csv(R / "hogares_por_edad.csv"), _c().valor
    s = t.groupby("grupo")[["hogares_2015_2022", "hogares_2022_2026", "hogares_2015_2026"]].sum() / 1e3
    for g, i in (("España", "ESPANA"), ("nacidos fuera", "FUERA")):
        assert abs(s.loc[g, "hogares_2015_2022"] - c[f"R11_HOG_EDAD_{i}"]) < 0.51
        assert abs(s.loc[g, "hogares_2015_2026"] - c[f"R14_HOG_EDAD_{i}_2015_2026"]) < 0.51
        assert abs(s.loc[g, "hogares_2015_2022"] + s.loc[g, "hogares_2022_2026"] - s.loc[g, "hogares_2015_2026"]) < 1e-3
    assert t.n_muestral.min() >= 50


def test_mapa_52_provincias_y_titular():
    t, c = pd.read_csv(R / "provincias_2026.csv", dtype={"prov": str}), _c().valor
    assert len(t) == 52 and round(t.ecp_2026.max(), 1) == c.R14_POB_FUERA_PROV_MAX_2026 and round(t.ecp_2026.min(), 1) == c.R14_POB_FUERA_PROV_MIN_2026
    assert t.dif_fuente_2022.abs().max() < 1     # las dos fuentes enlazan en 2022
    tit = (RAIZ / "src" / "m1" / "sitio.py").read_text(encoding="utf-8")
    es = [f"{c[i]:.1f}".replace(".", ",") for i in ("R14_POB_FUERA_PROV_MIN_2026", "R14_POB_FUERA_PROV_MAX_2026")]
    assert f"oscila entre el {es[0]} % y el {es[1]} %" in tit


def test_lecturas_de_sanidad():
    """Regla 2 de la especificación: «menos» solo si el intervalo excluye el 1; «parecido», si lo contiene."""
    c = _c()
    r = lambda s, t="15MAS": c.loc[f"R14_ESDE2025_RAZON_{s}_{t}_EDADSEXO"]  # noqa: E731
    assert r("CONSULTAS").ic_sup < 1 and r("FAR").ic_sup < 1 and r("CONSULTAS", "35_54").ic_sup < 1
    for s, t in (("URG", "15MAS"), ("HOSP", "15MAS"), ("URG", "35_54")):
        assert r(s, t).ic_inf < 1 < r(s, t).ic_sup
    a = c.loc["R14_ESDE2023_RAZON_CONSULTAS_15MAS_EDADSEXO"]
    assert a.ic_inf < 1 < a.ic_sup
    q = pd.read_csv(R / "salud_razones.csv")
    assert q[~q.suprimida.astype(bool)].n_grupo.min() >= 50


def test_salario_anual_sale_de_la_tabla():
    c = _c().valor
    t = pd.read_csv(R / "salario_anual.csv").query("sexo == 'total'").set_index(["Nacionalidad", "anio"]).ganancia
    for a in (2022, 2024):
        assert round(100 * (t["Extranjera", a] / t["Española", a] - 1), 1) == c[f"R14_SAL_ANUAL_BRECHA_{a}"]


def test_la_web_avisa_de_lo_que_no_compara():
    t = (RAIZ / "docs" / "documento" / "sitio.md").read_text(encoding="utf-8")
    assert "No mide un cambio desde 2020" in t and "No equivale a la brecha por hora" in t
    assert not re.search(r"en 2015-2022 y los nacidos en España restan", t)
