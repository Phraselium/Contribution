"""Tests de la ampliación A3 (a posteriori): utilidades del lector del SEPE, razones de uso sanitario, lector de la EPA 1999-2004,
rótulo y capas de las cifras A3 y existencia de las salidas versionadas."""
from __future__ import annotations

import io
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src" / "m1"))
import a3_6_salud as S  # noqa: E402
import a3_7_pretendencia_epa as P  # noqa: E402
import a3_comun as C  # noqa: E402


def test_num_no_numerico_es_nan():
    assert np.isnan(C.num("3,5"))   # coma decimal: no es un float de Python
    assert C.num("12") == 12.0
    assert np.isnan(C.num(None))


def test_educ3_codigos_comunes_a_ense_y_eese():
    e = S.educ3(pd.Series(["02", "05", "06", "07", "08", "09", "98", None]))
    assert e.tolist() == ["bajo", "bajo", "medio", "medio", "alto", "alto", "nd", "nd"]


def test_razon_bruta_es_cociente_de_medias_ponderadas():
    y = np.array([1.0, 3.0, 2.0, 2.0])
    w = np.array([1.0, 1.0, 2.0, 2.0])
    g = np.array([1.0, 1.0, 0.0, 0.0])
    X = np.column_stack([np.ones(4), g])
    assert S.razon(y, X, w, g == 0) == pytest.approx(1.0)
    y2 = np.array([4.0, 4.0, 2.0, 2.0])
    assert S.razon(y2, X, w, g == 0) == pytest.approx(2.0)


def _registro(nivel="1", prov="28", e5="30", reg="   ", est="S1", aoi="04", f="0001000") -> str:
    r = [" "] * 176
    for txt, a in ((nivel, 12), (prov, 5), (e5, 15), (reg, 29), (est, 38), (aoi, 165), (f, 169)):
        r[a:a + len(txt)] = list(txt)
    return "".join(r)


def test_lector_epa9904_filtra_nativos_y_nivel(tmp_path):
    lineas = [_registro(), _registro(reg="350"), _registro(nivel="2"), _registro(aoi="09", est="SU"), _registro(aoi="01")]
    z = tmp_path / "epa_datos_2t03.zip"
    with zipfile.ZipFile(z, "w") as zz:
        zz.writestr("datos_2t03", "\n".join(lineas) + "\n")
    d = P.trimestre(z)
    assert len(d) == 2                                   # sin nacido fuera, sin nivel 2, sin población contada aparte
    assert set(d.anio) == {2003} and set(d.trim) == {2}
    assert d.educ.tolist() == ["baja", "media_alta"]
    assert d.ocu.tolist() == [1.0, 0.0]
    assert d.edad6.iloc[0] == "25-34"


def test_lector_epa9904_estudios_de_1999(tmp_path):
    z = tmp_path / "epa_datos_1t99.zip"
    with zipfile.ZipFile(z, "w") as zz:
        zz.writestr("datos_1t99", "\n".join([_registro(est="05"), _registro(est="06")]) + "\n")
    d = P.trimestre(z)
    assert d.anio.iloc[0] == 1999
    assert d.educ.tolist() == ["baja", "media_alta"]


def test_cifras_a3_rotuladas_y_sin_c3():
    c = pd.read_csv(RAIZ / "output" / "cifras_clave.csv")
    a3 = c[c.id.str.startswith("A3_")]
    assert len(a3) > 200
    assert a3.descripcion.str.contains(C.A3, regex=False).all()
    assert set(a3.capa) <= {"C1", "C2", "C4"}


@pytest.mark.parametrize("f", ["paro_descomposicion.csv", "cronologia.csv", "empleo_sexo_tres_niveles.csv", "salud_razones.csv",
                               "salud_segunda_generacion.csv", "pretendencia_e3a.csv", "figuras/a3_paro_extranjeros.png"])
def test_salidas_a3_versionadas(f):
    assert (RAIZ / "output" / "a3" / f).exists()


def test_supresion_en_salud():
    r = pd.read_csv(RAIZ / "output" / "a3" / "salud_razones.csv")
    assert r.loc[r.n_grupo < 50, "razon"].isna().all()


def test_csv_epa9904_lee_bytes():
    # el lector de ancho fijo acepta bytes (como los da zipfile)
    b = io.BytesIO((_registro() + "\n").encode("latin-1"))
    d = pd.read_fwf(b, colspecs=[(a, b_) for _, a, b_ in P.CAMPOS], names=[c for c, _, _ in P.CAMPOS], dtype=str)
    assert d.prov.iloc[0] == "28"
