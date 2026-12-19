"""Tests de la ronda 7 (a posteriori, D25): cifras R7 sin estimación nueva, balance único de las 29 afirmaciones y frases corregidas con su
nota «Corregido a posteriori (ronda 7)» en el documento."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src" / "m1"))
DOC = RAIZ / "docs" / "documento" / "documento.md"
CIFRAS = RAIZ / "output" / "cifras_clave.csv"


def test_fase_r7_rehace_fichas_y_sintesis():
    src = (RAIZ / "src" / "m1" / "fase.py").read_text(encoding="utf-8")
    assert '"r7"' in src and 'SRC / "f6_afirmaciones.py", SRC / "a4_12_sintesis.py"' in src


@pytest.mark.skipif(not CIFRAS.exists(), reason="sin cifras consolidadas")
def test_cifras_r7_con_capa_y_rotulo():
    c = pd.read_csv(CIFRAS)
    r = c[c.id.str.startswith("R7_")]
    assert len(r) >= 50
    assert r.descripcion.str.contains("ronda 7").all()
    assert not r.capa.eq("C3").any()
    v = c.set_index("id").valor
    assert v["R7_BM7_N_TOTAL"] == v["R7_BM7_FAV_N"] + v["R7_BM7_DESFAV_N"] + v["R7_BM7_SIN_DIR_N"] == 29
    assert v["R7_BM4_N_PLAUSIBLES"] == 6


def test_balance_29_cuadra():
    t = pd.read_csv(RAIZ / "output" / "r7" / "afirmaciones_29.csv")
    assert len(t) == 29 and set(t.origen) == {"sección 7", "A2.6", "A4.9"}
    assert t.sentido.isin(["favorable", "desfavorable", "sin dirección"]).all()


def test_frases_corregidas_con_nota():
    d = DOC.read_text(encoding="utf-8")
    # la frase antigua solo sobrevive citada en su nota («antes decía …»); la nueva está en el cuerpo
    for viejo, nuevo in (("es el único resultado que no cambia de signo", "Cada uno sobrevive a dos de las tres convenciones"),
                         ("y depende de una sola comunidad", "su magnitud depende mucho de una comunidad"),
                         ("El reparto proporcional carga más a quien paga más impuestos", "equivale a subirlos a todos"),
                         ("que no llega a ser positivo", "toca el cero")):
        assert nuevo in d, nuevo
        for k in range(d.count(viejo)):
            pos = [j for j in range(len(d)) if d.startswith(viejo, j)][k]
            assert "antes decía" in d[max(0, pos - 300):pos], viejo
    assert d.count("Corregido a posteriori (ronda 7, 19-12-2026)") >= 20
