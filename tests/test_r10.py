"""Ronda 10: derivados que se quedaron desfasados y defectos de maquetación de la web que ninguna puerta detectaba."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src" / "m1"))


def test_referencias_al_dia():
    fichas = sum(len(re.findall(r"^### ", p.read_text(encoding="utf-8"), re.M)) for p in (RAIZ / "docs" / "literatura").glob("*.md"))
    assert len(pd.read_csv(RAIZ / "output" / "f1" / "referencias.csv")) == fichas, "ejecute src/m1/f1_tablas.py"


def test_excel_con_todas_las_cifras():
    ids = set(pd.read_csv(RAIZ / "output" / "cifras_clave.csv").id)
    wb = load_workbook(RAIZ / "output" / "f7" / "tablas_m1.xlsx", read_only=True)
    hoja = {f[0] for f in wb["Cifras"].iter_rows(values_only=True)}
    assert ids <= hoja, f"faltan {len(ids - hoja)} cifras: ejecute src/m1/f7_tablas.py"


def test_portada_visible_sin_animacion():
    import sitio
    assert ".js .paso{opacity:0" not in sitio.ESTILO
    i, j = sitio.SITIO_JS.index("prefers-reduced-motion: reduce"), sitio.SITIO_JS.index("classList.add('anim')")
    assert i < j


def test_patron_de_ruta_enlaza_a_su_carpeta():
    import sitio
    assert 'output/a2">' in sitio.enlace_ruta("output/a2/concentracion_*.csv")


def test_ruptura_de_2016_declarada():
    for f in ("documento.md", "sitio.md"):
        assert "ruptura de serie" in (RAIZ / "docs" / "documento" / f).read_text(encoding="utf-8")


# ── D28: mensajes y veredictos ─────────────────────────────────────────────────────────────────────────────────────────────
def test_fase_r10_registrada():
    assert '"r10"' in (RAIZ / "src" / "m1" / "fase.py").read_text(encoding="utf-8")
    assert "m1_r10:" in (RAIZ / "Makefile").read_text(encoding="utf-8")


def test_solo_cambian_tres_veredictos_y_el_anterior_se_conserva():
    r9, r10 = (pd.read_csv(RAIZ / "output" / r / "afirmaciones_29.csv") for r in ("r9", "r10"))
    assert list(r9.id) == list(r10.id) and (r10.veredicto_ronda9 == r9.veredicto).all()
    assert set(r10[r10.veredicto != r10.veredicto_ronda9].id) == {"F2", "D-5", "D-6"}


def test_portada_sin_los_mensajes_retirados():
    t = (RAIZ / "docs" / "documento" / "sitio.md").read_text(encoding="utf-8")
    for retirado in ("F4_NETA_PC_FUERA_POSITIVAS", "F5_P1_H1_NACIONALIDAD", "F3_VIV_DEMANDA_ESPANA", "R8_DEL_COMPOSICION_2013_2025", "más bajo desde 2020",
                     "la educación de los hijos", "el mismo uso de consultas"):
        assert retirado not in t, retirado


def test_resumen_ejecutivo_de_una_pagina():
    d = (RAIZ / "docs" / "documento" / "documento.md").read_text(encoding="utf-8")
    r = d.split("### Resumen ejecutivo\n")[1].split("### Resumen no técnico")[0]
    prosa = " ".join(x for x in r.splitlines() if not x.startswith("|"))
    assert len(prosa.split()) <= 650
    assert "### Resumen ejecutivo hasta la ronda 9" in d   # el anterior se conserva íntegro en el bloque 11


def test_tres_convenciones_y_umbral_coherentes():
    c = pd.read_csv(RAIZ / "output" / "cifras_clave.csv").set_index("id").valor
    assert c["R10_M2_POS_nacidos_fuera_MEDIO"] + c["R10_M2_POS_nacidos_fuera_MARGINAL"] == c["F4_NETA_PC_FUERA_POSITIVAS"]
    s = c["R10_M5_COMP_2016_2025"] + c["R10_M5_ESP_2016_2025"] + c["R10_M5_EXT_2016_2025"]
    assert abs(s - c["R10_M5_DTOTAL_2016_2025"]) < 0.02
