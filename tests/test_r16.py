"""Ronda 16 (D37): explorador por origen, sexo y comunidad autónoma."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

import r16_1_explorador as r16
import sitio

RAIZ = Path(__file__).resolve().parents[1]
T = pd.read_csv(RAIZ / "output" / "r16" / "explorador.csv", dtype={"ccaa": str})
C = pd.read_csv(RAIZ / "output" / "cifras_clave.csv").set_index("id").valor


def _v(tema, origen="todos", sexo="ambos", ccaa="00"):
    return T[(T.tema == tema) & (T.origen == origen) & (T.sexo == sexo) & (T.ccaa == ccaa)].iloc[0]


def test_reglas_de_la_especificacion():
    e = T[T.tema.isin(["empleo", "paro", "vivienda", "sanidad"])]
    ok = e[e.estado == "ok"]
    minimo = ok.tema.map({"empleo": 50, "paro": 50, "vivienda": 100, "sanidad": 50})
    assert (ok.n >= minimo).all() and (ok[ok.tema != "sanidad"].margen <= 10).all()
    s = ok[ok.tema == "sanidad"]
    assert (s.margen <= 0.25 * s.valor + 1e-3).all()
    sin = T[~T.estado.isin(["ok", "poca muestra"])]
    assert sin[["valor", "ref", "margen", "cuota"]].isna().all().all()   # sin dato suficiente no hay número, ni siquiera en el CSV
    p = T[T.tema == "poblacion"]
    assert p.valor.min() >= 50 and p.antes.min() >= 50
    assert not T[T.ccaa.isin(["18", "19"]) & (T.tema == "condenas")].valor.notna().any()


def test_no_contradice_al_resto_de_la_web():
    assert abs(_v("poblacion").cuota - C["F3_POB_FUERA_ECP_2026"]) < 0.06
    assert abs(_v("empleo").valor - C["R15_EMP_TASA_FUERA"]) < 0.06 and abs(_v("paro").valor - C["R15_EMP_PARO_FUERA"]) < 0.06
    assert abs(_v("vivienda", "noue").valor - C["F3_VIV_propietario_Resto_del_mundo_2021_2025"]) < 0.06
    assert abs(_v("condenas").valor - C["A4_B11_TASA_BRUTA_EXTRANJERA_2025"]) < 0.1 and abs(_v("condenas").ref - C["A4_B11_TASA_BRUTA_ESPANOLA_2025"]) < 0.1
    assert C["R15_SAN_CONSULTAS_MENOS"] - 10 < 100 * (1 - _v("sanidad").valor / _v("sanidad").ref) < C["R15_SAN_CONSULTAS_MENOS"] + 10
    b = {"todos": "T", "África": "África"}
    for o, k in b.items():
        assert abs((_v("empleo", o).valor - _v("empleo", o).ref) - C[f"R15_EMP_BRECHA_{k}_edad_y_sexo"]) < 1.5


def test_sumas_de_poblacion():
    p = T[T.tema == "poblacion"].set_index(["origen", "sexo", "ccaa"]).valor
    com = [c for c in r16.CCAA]
    assert p["todos", "ambos"].loc[com].sum() == p["todos", "ambos", "00"] == p["todos", "hombre", "00"] + p["todos", "mujer", "00"]
    assert p["ue", "ambos", "00"] + p["noue", "ambos", "00"] == p["todos", "ambos", "00"]
    assert sum(p[x, "ambos", "00"] for x in r16.PAISES) < p["todos", "ambos", "00"]


def test_razon_y_referencia():
    d = pd.DataFrame({"w": [1.0, 1, 2, 2], "y": [1.0, 0, 1, 0], "uno": 1.0, "hogar": [1, 2, 3, 4], "celda": ["a", "a", "b", "b"]})
    v, ee = r16.razon(d, "y", "uno", 1.0)
    assert v == 0.5 and np.isclose(ee, np.sqrt(4 / 3 * (2 * 0.25 + 2 * 1) / 36))
    g = d.assign(w=[3.0, 0, 1, 0])
    ref = d.assign(y=[1.0, 1, 0, 0])
    assert np.isclose(r16.referencia(ref, g, "y", "uno", 1.0)[0], 0.75)   # 3/4 del grupo en la celda a


def test_pagina_y_datos():
    h = (RAIZ / "publicacion" / "web" / "explorar.html").read_text(encoding="utf-8")
    d = json.loads(re.search(r'id="ex-datos">(.*?)</script>', h, re.S).group(1))
    assert set(d["d"]) == set(T.tema) and set(d["origen"]) == set(T[T.tema == "poblacion"].origen) and set(d["ccaa"]) == set(r16.CCAA)
    assert set(d["zona"]) == set(r16.PAISES) and set(d["zona"].values()) <= set(d["origen"])
    assert all(isinstance(v, str) or len(v) == 5 for t, x in d["d"].items() if t != "poblacion" for v in x.values())
    for otra in ("index", *[k for k, _ in sitio.TEMAS]):   # un único explorador, enlazado desde el menú
        o = (RAIZ / "publicacion" / "web" / f"{otra}.html").read_text(encoding="utf-8")
        assert 'href="explorar.html"' in o and "ex-datos" not in o
