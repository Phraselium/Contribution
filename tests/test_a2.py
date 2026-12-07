"""Tests de la ampliación A2 (a posteriori): medidas de concentración, lector PC-Axis con «;» en las etiquetas, lectura de la
tabla A1 de la OIT, fórmula de los escenarios salariales y existencia de las salidas versionadas."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src" / "m1"))
import a2_comun as A  # noqa: E402


def test_duncan_extremos():
    a = pd.Series({"x": 10.0, "y": 0.0})
    b = pd.Series({"x": 0.0, "y": 5.0})
    assert A.duncan(a, b) == pytest.approx(1.0)
    assert A.duncan(a, a * 3) == pytest.approx(0.0)


def test_duncan_alinea_sectores_ausentes():
    a = pd.Series({"x": 1.0, "y": 1.0})
    b = pd.Series({"x": 1.0, "z": 1.0})
    assert A.duncan(a, b) == pytest.approx(0.5)


def test_krugman_es_doble_de_duncan_frente_al_total():
    a = pd.Series({"x": 3.0, "y": 1.0})
    t = pd.Series({"x": 1.0, "y": 1.0})
    assert A.krugman(a, t) == pytest.approx(2 * A.duncan(a, t))


def test_hhi():
    assert A.hhi(pd.Series([1.0, 1.0, 1.0, 1.0])) == pytest.approx(0.25)
    assert A.hhi(pd.Series([5.0])) == pytest.approx(1.0)


def test_duncan_aleatorio_positivo_y_decrece_con_n():
    rng = np.random.default_rng(20261019)
    p = np.array([0.5, 0.3, 0.2])
    pequeno = A.duncan_aleatorio(p * 40, p * 40, rng, B=300)
    grande = A.duncan_aleatorio(p * 40000, p * 40000, rng, B=300)
    assert pequeno > grande > 0


def test_leer_px_con_punto_y_coma_en_etiquetas(tmp_path):
    px = ('STUB="Sección";\nHEADING="Periodo";\n'
          'VALUES("Sección")="A Agricultura; ganadería","F Construcción";\n'
          'VALUES("Periodo")="2024","2025";\n'
          'DATA=\n1 2\n3 ".." ;\n')
    f = tmp_path / "t.px"
    f.write_bytes(px.encode("latin-1"))
    d = A.leer_px(f)
    assert list(d["Sección"].unique()) == ["A Agricultura; ganadería", "F Construcción"]
    assert d.valor.iloc[:3].tolist() == [1.0, 2.0, 3.0]
    assert np.isnan(d.valor.iloc[3])


def test_leer_px_falla_si_no_cuadra(tmp_path):
    f = tmp_path / "t.px"
    f.write_bytes(b'STUB="a";\nVALUES("a")="x","y";\nDATA=\n1 ;\n')
    with pytest.raises(ValueError):
        A.leer_px(f)


def test_leer_oit_tabla_a1():
    import a2_4_automatizacion as aut
    html = ("<p>Table A1. ISCO-08 occupations by exposure gradient</p><table>"
            "<tr><td>Gradient 4</td><td>4132</td><td>Data entry clerks</td><td>0.70</td><td>0.11</td></tr>"
            "<tr><td>Not Exposed</td><td>9312</td><td>Civil engineering labourers</td><td>0.05</td><td>0.06</td></tr>"
            "<tr><td>Gradient 1</td><td>2421</td><td>Management and organization analysts</td><td>0.45</td><td>0.2</td></tr></table>")
    d = aut.leer_oit(html)
    assert set(d.index) == {"4132", "9312", "2421"}
    assert d.loc["4132", "oit"] == pytest.approx(0.70)
    assert d.loc["4132", "oit_alta"] == 1.0 and d.loc["2421", "oit_alta"] == 0.0
    assert d.loc["9312", "oit_expuesta"] == 0.0 and d.loc["2421", "oit_expuesta"] == 1.0


@pytest.mark.parametrize("x,e,esperado", [(0.0, 0.25, 0.0), (0.1, 1.0, 0.1), (0.21, 0.5, 0.4641)])
def test_subida_salarial(x, e, esperado):
    import a2_6_escenarios as esc
    assert esc.subida(x, e) == pytest.approx(esperado, abs=1e-4)


def test_salidas_a2_suprimidas_y_etiquetadas():
    c = pd.read_csv(RAIZ / "output" / "cifras_clave.csv")
    a2 = c[c.id.str.startswith("A2_")]
    assert len(a2) > 0
    assert set(a2.capa) <= {"C1", "C4"}
    assert a2.descripcion.str.contains("a posteriori").all()
    r = pd.read_csv(RAIZ / "output" / "a2" / "escenarios_reserva_nativa_2025.csv")
    assert r.loc[r.n_muestral < 50, "personas"].isna().all()
