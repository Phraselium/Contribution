"""Ronda 17 (D38): cada afirmación visible dice qué prueba la sostiene, y las citas llevan a la fuente original."""
from __future__ import annotations

import re
from html import unescape
from pathlib import Path

import pandas as pd
import pytest

import sitio

RAIZ = Path(__file__).resolve().parents[1]
WEB = RAIZ / "publicacion" / "web"
EV = re.compile(r'<p class="(?:ex-nota )?ev">(.*?)</p>', re.S)


def _html(n: str) -> str:
    return (WEB / f"{n}.html").read_text(encoding="utf-8")


def _texto(x: str) -> str:
    return unescape(re.sub(r"<[^>]+>", "", x))


@pytest.mark.parametrize("n", [k for k, _ in sitio.TEMAS] + ["afirmaciones"])
def test_toda_afirmacion_lleva_su_evidencia(n):
    h = _html(n)
    lineas = EV.findall(h)
    assert len(lineas) == h.count('class="fr"' if n == "afirmaciones" else 'class="arg"')
    for x in lineas:
        assert any(f"<strong>{t}" in x for t in sitio.EVIDENCIA) and "href=" in x and "@" not in x
        assert len(re.findall(r"\w+", _texto(x))) <= 65, _texto(x)


def test_los_estudios_citados_estan_en_la_bibliografia():
    r = pd.read_csv(RAIZ / "output" / "f1" / "referencias.csv")
    dois = set(r.doi.dropna().str.lower())
    for k, (nombre, ref) in sitio.CITAS.items():
        assert ref.startswith("https://") or ref.lower() in dois, k
    textos = (RAIZ / "docs/documento/sitio.md").read_text(encoding="utf-8").split("-->", 1)[1] + " ".join(g[3] for g in sitio.GRAFICOS.values())
    usadas = set(re.findall(r"@([A-Z][A-Z0-9]*)", textos))
    assert usadas == set(sitio.CITAS)


def test_sin_negaciones_universales():
    """No haber encontrado una medición no prueba que no exista."""
    for n in [k for k, _ in sitio.NAV if k != "fuentes"] + ["afirmaciones"]:
        assert not re.search(r"nadie ha medido|no hay estudios|no existe una estimación|más repetidas", _texto(_html(n)), re.I), n


def test_mensajes_corregidos():
    c = pd.read_csv(RAIZ / "output" / "cifras_clave.csv").set_index("id").valor
    # seguridad: la tasa total ha subido entre 2016 y 2025; las partes suman el cambio
    assert c["R6_M5_TASA_TOTAL_2025"] > c["R7_AM7_TASA_TOTAL_2016"]
    assert abs(c["R10_M5_COMP_2016_2025"] + c["R10_M5_EXT_2016_2025"] + c["R10_M5_ESP_2016_2025"] - c["R10_M5_DTOTAL_2016_2025"]) < 0.02
    assert "misma que en 2019" not in _html("seguridad") + _html("index") + _html("afirmaciones")
    # delitos violentos: mismo peso, pero tasa mayor
    assert c["A4_B11_TASA_BRUTA_EXTRANJERA_2025"] * c["R10_D5_VIOLENTOS_EXT_2025"] > c["A4_B11_TASA_BRUTA_ESPANOLA_2025"] * c["R10_D5_VIOLENTOS_ESP_2025"]
    # vivienda: el aumento neto de hogares es de nacidos en el extranjero, y ninguna estimación atribuye toda la subida
    assert c["R14_HOG_EDAD_FUERA_2015_2026"] > 0 > c["R14_HOG_EDAD_ESPANA_2015_2026"]
    f = pd.read_csv(RAIZ / "output" / "cifras" / "r17_1_revision.csv").set_index("id")
    assert f.loc["R17_VIV_FC_COMPRA", "ic_sup"] < 100
    assert (f.drop("R17_EMP_H_AFRICA").clasificacion != "IDENTIFICADO").all() and f.drop("R17_EMP_H_AFRICA").descripcion.str.contains("cifra de otro estudio").all()
