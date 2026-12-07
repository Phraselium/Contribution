"""Tests de la ampliación A4 (a posteriori): utilidades de los bloques 9 y 11, orden de ejecución, rótulo y capas de las cifras A4,
supresión, síntesis sin índice compuesto y existencia de las salidas versionadas."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src" / "m1"))
import a4_11_delincuencia as D  # noqa: E402
import a4_comun as C  # noqa: E402
from a4_9_familias import slug  # noqa: E402


def test_slug_quita_acentos_y_signos():
    assert slug("UE-27 sin España") == "UE_27_SIN_ESPANA"
    assert slug("América Latina") == "AMERICA_LATINA"
    assert slug("África") == "AFRICA"


def test_pob_grupos_reparte_el_quinquenio_y_promedia_dos_anios():
    p = pd.DataFrame({"prov": "Total Nacional", "anio": [2024, 2025, 2024, 2025], "nac": "española", "sexo": "hombre",
                      "e5": [15, 15, 20, 20], "v": [10.0, 30.0, 50.0, 50.0]})
    g = D.pob_grupos(p, 2024, {"18-20": (18, 20)})
    # 18-19: dos quintos de la media 20 = 8; 20: un quinto de 50 = 10
    assert g.loc[("española", "hombre", "18-20")] == pytest.approx(18.0)


def test_pob_grupos_excluye_grupos_sin_poblacion_en_un_anio():
    p = pd.DataFrame({"prov": "Total Nacional", "anio": [2024, 2025, 2024, 2025], "nac": ["española", "española", "UE", "UE"],
                      "sexo": "mujer", "e5": 20, "v": [5.0, 5.0, 0.0, 7.0]})
    g = D.pob_grupos(p, 2024, {"20-24": (20, 24)})
    assert set(g.index.get_level_values(0)) == {"española"}


def test_tasa_estandarizada_de_los_espanoles_es_su_bruta():
    t = pd.read_csv(RAIZ / "output" / "a4" / "delincuencia_tasas_adultos.csv")
    e = t[t.nac == "española"]
    assert (e.tasa_bruta - e.tasa_edad_sexo).abs().max() < 1e-9


def test_supresion_en_tipos_de_delito():
    t = pd.read_csv(RAIZ / "output" / "a4" / "delincuencia_tipos.csv")
    pocos = (t.extranjera < 50) | (t["Española"] < 50)
    assert t.loc[pocos, "cociente"].isna().all()


def test_fase_a4_ordena_por_bloque():
    import fase
    src = fase.SRC
    txt = (src / "fase.py").read_text(encoding="utf-8")
    assert '"a4"' in txt
    nombres = sorted((p for p in src.glob("a4_*.py") if not p.stem.endswith(("_descarga", "_comun"))),
                     key=lambda p: int(re.match(r"a4_(\d+)_", p.stem).group(1)))
    orden = [p.stem for p in nombres]
    assert orden.index("a4_1_segunda_generacion") < orden.index("a4_10_dinastias")
    assert orden.index("a4_9_familias") < orden.index("a4_10_dinastias") < orden.index("a4_12_sintesis")


def test_cifras_a4_rotuladas_y_sin_c3():
    c = pd.read_csv(RAIZ / "output" / "cifras_clave.csv")
    a4 = c[c.id.str.startswith("A4_")]
    assert len(a4) > 300
    assert a4.descripcion.str.contains(C.A4, regex=False).all()
    assert set(a4.capa) <= {"C1", "C2", "C4"}
    assert a4.id.str.fullmatch(r"[\w\-]+").all()            # sin espacios ni signos (los grupos «España» siguen la convención F3/F4)
    assert not a4.id.str.contains("__").any()                # sin dobles guiones bajos de signos perdidos


def test_sintesis_sin_indice_compuesto_y_con_ids_existentes():
    s = pd.read_csv(RAIZ / "output" / "a4" / "sintesis_multidimensional.csv")
    assert not any("indice" in c or "total" in c for c in s.columns)
    ids = set(pd.read_csv(RAIZ / "output" / "cifras_clave.csv").id)
    md = (RAIZ / "output" / "a4" / "sintesis_multidimensional.md").read_text(encoding="utf-8")
    usados = set(re.findall(r"\{\{([A-Za-z0-9_\-]+)\}\}", md))
    assert usados and usados <= ids


@pytest.mark.parametrize("f", ["segunda_generacion.csv", "tasas_salida_edad.csv", "ciclo_inmobiliario_jackknife.csv",
                               "ibi_iva_sensibilidad.csv", "servicios_coste_tres_niveles.csv", "aporte_epa_ramas.csv",
                               "fecundidad_icf_espana_extranjero.csv", "dinastias.csv", "delincuencia_tasas_adultos.csv",
                               "delincuencia_cotas.csv", "sintesis_multidimensional.csv", "bootstrap_combinaciones.csv"])
def test_salidas_a4_versionadas(f):
    assert (RAIZ / "output" / "a4" / f).exists()
