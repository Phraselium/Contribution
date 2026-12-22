"""Tests de la ronda 6 (a posteriori, D23): variante simétrica de bienes públicos, orden de la fase r6, cifras R6 con capa y rótulo,
síntesis corregida, veredictos de delincuencia con el mismo estándar y marcas «corregido a posteriori (ronda 6)» en el documento."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src" / "m1"))
import a2_6_escenarios as A26  # noqa: E402
import a4_12_sintesis as S  # noqa: E402

DOC = RAIZ / "docs" / "documento" / "documento.md"
CIFRAS = RAIZ / "output" / "cifras_clave.csv"


def test_congestion_por_defecto_no_cambia_el_principal():
    src = (RAIZ / "src" / "m1" / "f4_fiscal.py").read_text(encoding="utf-8")
    # la variante solo se activa con s["resto"] == "congestion"; el valor por defecto es «persona»
    assert 's.get("resto", "persona") == "congestion"' in src


def test_subida_con_elasticidad_alta_es_menor():
    assert A26.subida(0.5, 2.0) < A26.subida(0.5, 1.0) < A26.subida(0.5, 0.5)
    assert A26.subida(0.5, 1.0) == pytest.approx(0.5)


def test_fase_r6_ordena_bootstrap_primero_y_sintesis_al_final():
    src = (RAIZ / "src" / "m1" / "fase.py").read_text(encoding="utf-8")
    assert '"r6_2_bootstrap_congestion": 0' in src
    assert 'scripts.append(SRC / "a4_12_sintesis.py")' in src
    assert 's.stem != "a4_12_sintesis"' in src


def test_sintesis_sin_frases_corregidas():
    t = " ".join(" ".join(map(str, f)) for f in S.FILAS)
    for viejo in ("parte baja de la distribución", "Converge con los años", "negativa a los 30", "descendente desde 2013",
                  "ninguna diferencia con signo negativo determinado", "con padres nacidos fuera, %"):
        assert viejo not in t, viejo
    imp = next(f for f in S.FILAS if f[0] == "Impacto en nativos (empleo)")
    assert imp[4] == "F5V_AR_P1_H1" and "P1-H2" in imp[6] and "P1-E3c" in imp[6]
    cv = next(f for f in S.FILAS if f[0] == "Ciclo vital")
    assert cv[5] == "C2"


@pytest.mark.skipif(not CIFRAS.exists(), reason="sin cifras consolidadas")
def test_cifras_r6_con_capa_y_rotulo():
    c = pd.read_csv(CIFRAS)
    r = c[c.id.str.startswith("R6_")]
    assert len(r) > 100
    assert r.capa.isin(["C1", "C2", "C3", "C4"]).all()
    assert r.descripcion.str.contains("ronda 6").all()
    assert not r.capa.eq("C3").any()        # nada causal en la ronda 6


@pytest.mark.skipif(not CIFRAS.exists(), reason="sin cifras consolidadas")
def test_simetria_de_convenciones_publicada():
    ids = set(pd.read_csv(CIFRAS).id)
    for conv in ("MARGINAL", "MEDIO", "CONGESTION"):
        for g in ("Resto_UE", "Resto_del_mundo"):
            assert f"R6_M2_{conv}_DIF_NAT_EST_{g}" in ids
            assert f"R6_M2_{conv}_DIF_NAT_EST_{g}_IC_NEG" in ids
    for h in ("P1_H1", "P1_H2", "P1_E3a", "P1_E3c"):     # mismas pruebas para los indicios en las dos direcciones
        assert f"R6_M8_CICLO_{h}_NIVEL1999" in ids
        assert f"R6_M8_PRETEND_{h}_2000_2004" in ids


def test_documento_veredictos_de_delincuencia_con_el_mismo_estandar():
    d = DOC.read_text(encoding="utf-8")
    fila = {k: next(ln for ln in d.splitlines() if ln.startswith(f"| «{k}")) for k in
            ("La llegada de inmigrantes ha disparado", "Dar estatus legal", "España tiene una proporción")}
    # ronda 9 (D27, aprobada por el autor): escala graduada con el veredicto anterior visible, en las dos direcciones
    assert "| exagerada (corregido a posteriori, ronda 9; antes: no se puede saber" in fila["La llegada de inmigrantes ha disparado"]
    assert "no la apoya" not in fila["La llegada de inmigrantes ha disparado"]
    assert "| se sostiene en parte (corregido a posteriori, ronda 9; antes: no se puede saber" in fila["Dar estatus legal"]
    # ronda 10 (D28): misma escala para las afirmaciones que la ronda 9 no tocaba
    assert "| exagerada (corregido a posteriori, ronda 10; antes: engañosa" in fila["España tiene una proporción"]


def test_documento_marca_las_correcciones_y_quita_las_frases():
    d = DOC.read_text(encoding="utf-8")
    assert d.count("corregido a posteriori, ronda 6") + d.count("Corregido a posteriori, ronda 6") >= 20
    for viejo in ("con inclinación positiva en los escenarios explorados", "aporta más que un nativo de esa edad",
                  "Los nacidos en España con los dos padres nacidos fuera", "- **Salidas por edad (C4).**", "- **Concentración (C4).**",
                  "cuatro hechos lo debilitan"):
        assert viejo not in d, viejo
    assert "## Parte V. Ronda 6" in d
    # el resumen ejecutivo recoge las Partes II a IV
    # (desde la ronda 10, D28, en el resumen conservado en el bloque 11; el vigente cabe en una página)
    resumen = d.split("### Resumen ejecutivo hasta la ronda 9")[1].split("### Procedencia y fecha")[0]
    for parte in ("*Parte II", "*Parte III", "*Parte IV"):
        assert parte in resumen


def test_tabla_antes_despues_tiene_las_trece_correcciones():
    t = (RAIZ / "docs" / "rondas" / "ronda_6_antes_despues.md").read_text(encoding="utf-8")
    for i in range(1, 14):
        assert re.search(rf"\| R6-M{i}[a-z]? \|", t), f"falta R6-M{i}"
