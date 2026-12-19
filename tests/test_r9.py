"""Tests de la ronda 9 (a posteriori, D27): escala graduada de veredictos en lugar de «no se puede saber», con la misma regla en las dos
direcciones, el veredicto anterior visible y sin cambiar ninguna cifra ni el balance de la ronda 7."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src" / "m1"))
R7 = RAIZ / "output" / "r7" / "afirmaciones_29.csv"
R9 = RAIZ / "output" / "r9" / "afirmaciones_29.csv"


def test_fase_r9_registrada():
    assert '"r9"' in (RAIZ / "src" / "m1" / "fase.py").read_text(encoding="utf-8")
    assert "m1_r9:" in (RAIZ / "Makefile").read_text(encoding="utf-8")


def test_veredictos_en_la_escala_y_sin_no_se_puede_saber():
    import r9_1_veredictos as r9
    assert len(r9.R9_VEREDICTOS) == 19
    assert {v for v, _ in r9.R9_VEREDICTOS.values()} <= set(r9.ESCALA) - {"no se puede saber"}


@pytest.mark.skipif(not (R7.exists() and R9.exists()), reason="sin salidas de las rondas 7 y 9")
def test_antes_y_despues_coherentes():
    a, b = pd.read_csv(R7), pd.read_csv(R9)
    assert list(a.id) == list(b.id)
    assert (b.veredicto_anterior == a.veredicto).all()          # el veredicto anterior se conserva tal cual
    assert not b.veredicto.eq("no se puede saber").any()
    cambia = b[b.veredicto != b.veredicto_anterior]
    assert cambia.veredicto_anterior.eq("no se puede saber").all()
    # misma escala en las dos direcciones: cada veredicto nuevo usado en un sentido se usa también en el otro
    nuevos = {"sin respaldo", "depende de supuestos", "exagerada", "se sostiene en parte"}
    for v in nuevos:
        assert (cambia[cambia.sentido == "favorable"].veredicto == v).any() == (cambia[cambia.sentido == "desfavorable"].veredicto == v).any(), v


def test_aplicar_md_deja_visible_el_anterior():
    import r9_1_veredictos as r9
    md = "## A2 · «x»\n- **Veredicto: no se puede saber** (confianza media). Razón.\n"
    out = r9.aplicar_md(md, pd.DataFrame(columns=["id", "valor"]))
    assert "- **Veredicto: sin respaldo** (corregido a posteriori, ronda 9" in out
    assert "- Veredicto hasta la ronda 8: no se puede saber" in out
    assert r9.aplicar_md(out, pd.DataFrame(columns=["id", "valor"])) == out
