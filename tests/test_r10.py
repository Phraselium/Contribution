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
