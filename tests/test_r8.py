"""Tests de la ronda 8 (a posteriori, D26): «lo que se sabe» antes de cada NO ESTIMABLE y de cada «no se puede saber», sin estimación nueva
ni cambio de clase; cifras R8 con id, capa y rótulo; marcadores resueltos en el documento y en la web."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src" / "m1"))
DOC = RAIZ / "docs" / "documento" / "documento.md"
CIFRAS = RAIZ / "output" / "cifras_clave.csv"
R8 = RAIZ / "output" / "r8"


def test_fase_r8_registrada():
    assert '"r8"' in (RAIZ / "src" / "m1" / "fase.py").read_text(encoding="utf-8")
    assert "m1_r8:" in (RAIZ / "Makefile").read_text(encoding="utf-8")


@pytest.mark.skipif(not CIFRAS.exists(), reason="sin cifras consolidadas")
def test_cifras_r8_con_capa_sin_c3():
    c = pd.read_csv(CIFRAS)
    r = c[c.id.str.startswith("R8_")]
    assert len(r) >= 17
    assert r.capa.isin(["C1", "C2", "C4"]).all()
    v = c.set_index("id").valor
    d = v["R8_DEL_COMPOSICION_2013_2025"] + v["R8_DEL_TASA_ESP_2013_2025"] + v["R8_DEL_TASA_EXT_2013_2025"]
    assert abs(d - v["R8_DEL_DTOTAL_2013_2025"]) < 0.02
    assert v["R8_PEN_COMPARACIONES_MISMO_SIGNO"] <= v["R8_PEN_COMPARACIONES_N"]


@pytest.mark.skipif(not (R8 / "lo_que_se_sabe.csv").exists(), reason="sin salida de la ronda 8")
def test_cada_pregunta_dice_lo_establecido_antes_del_limite():
    t = pd.read_csv(R8 / "lo_que_se_sabe.csv", keep_default_na=False)
    for col in ("hechos", "cotas", "signo", "no_afirmable", "dato", "custodio", "acceso"):
        assert t[col].str.strip().ne("").all(), col
    import r8_1_saber
    md = r8_1_saber.tabla_markdown()
    for bloque in md.split("\n\n**")[1:]:
        assert bloque.index("*Hechos.*") < bloque.index("*Lo que no se puede afirmar.*") < bloque.index("*Dato que lo resolvería.*")


@pytest.mark.skipif(not (R8 / "afirmaciones_saber.csv").exists(), reason="sin salida de la ronda 8")
def test_cada_no_se_puede_saber_tiene_linea():
    a = pd.read_csv(RAIZ / "output" / "r7" / "afirmaciones_29.csv")
    s = pd.read_csv(R8 / "afirmaciones_saber.csv")
    faltan = set(a.loc[a.veredicto.eq("no se puede saber"), "id"]) - set(s.id)
    assert not faltan, faltan


@pytest.mark.skipif(not CIFRAS.exists(), reason="sin cifras consolidadas")
def test_marcadores_resueltos_en_el_documento():
    import cifras as cm
    import publicar
    from f6_afirmaciones import render
    texto = render(publicar.bloques(DOC.read_text(encoding="utf-8")), cm.consolidar())
    assert "{{" not in texto and "[FALTA CIFRA" not in texto
    assert "Lo que se sabe de cada pregunta abierta" in texto


def test_sin_lenguaje_causal_en_textos_r8():
    import r8_1_saber
    patron = re.compile(r"\b(efecto causal|impacto causal|provoc(a|an|ó|aron)|se debe a|por culpa de)", re.I)
    textos = [str(v) for p in r8_1_saber.PREGUNTAS for v in p.values()] + [t for _, t in r8_1_saber.AFIRMACIONES.values()]
    assert not [t for t in textos if patron.search(t)]
