"""Ronda 15 (D36): web al grano y datos más recientes."""
from __future__ import annotations

import re
from html import unescape
from pathlib import Path

import pandas as pd
import pytest

import sitio

RAIZ = Path(__file__).resolve().parents[1]
WEB = RAIZ / "publicacion" / "web"
PRINCIPALES = ["index", "poblacion", "trabajo", "cuentas-publicas", "servicios", "vivienda", "seguridad", "explorar", "afirmaciones", "metodologia", "fuentes"]


def _c():
    return pd.read_csv(RAIZ / "output" / "cifras_clave.csv").set_index("id")


def _html(n: str) -> str:
    return (WEB / f"{n}.html").read_text(encoding="utf-8")


def test_direcciones_conservadas_e_historial_fuera():
    antes = {"resumen", "sintesis", "debate", "marco", "glosario", "limitaciones", "datos"}
    assert antes == set(sitio.REDIRIGE)
    for n in antes:
        assert f"url={sitio.REDIRIGE[n]}" in _html(n)
    assert not (WEB / "historial.html").exists() and all("historial" not in _html(n).lower() for n in PRINCIPALES if n not in ("fuentes", "metodologia"))
    assert (WEB / sitio.VERIFICACION_GOOGLE).exists()   # Search Console
    mapa = (WEB / "sitemap.xml").read_text(encoding="utf-8")
    assert all(f"{n}.html" not in mapa for n in antes) and mapa.count("<loc>") == len(PRINCIPALES) + 1   # y el resumen en inglés (D40)


@pytest.mark.parametrize("n", [x for x in PRINCIPALES if x != "fuentes"])
def test_sin_codigos_internos_y_breve(n):
    t = sitio.visible(_html(n))
    assert not sitio.CODIGO_INTERNO.search(t)
    # desde la ronda 17 las líneas de evidencia (citas) no cuentan: test_r17 limita su longitud
    prosa = re.sub(r'<p class="[^"]*\bev">.*?</p>', " ", _html(n).split("<main")[1].split("</main>")[0], flags=re.S)
    # desde la ronda 18 tampoco el detalle que se abre a un toque: lo que se limita es lo que se ve al llegar
    prosa = re.sub(r'<div class="detalles">.*?(?=<details|<aside|</div></div>|$)', " ", prosa, flags=re.S)
    prosa = re.sub(r"<(script|style|svg|details)\b.*?</\1>", " ", prosa, flags=re.S)
    assert len(re.findall(r"\w+", unescape(re.sub(r"<[^>]+>", " ", prosa)))) <= (850 if n == "afirmaciones" else 650)


@pytest.mark.parametrize("n", [k for k, _ in sitio.TEMAS])
def test_cada_tema_es_una_piramide(n):
    h = _html(n)
    assert h.count("<h1>") == 1 and 'class="big' in h and 'id="implicaciones"' in h and 3 <= h.count('class="arg"') <= 5
    assert h.count("<figure") == h.count('class="ex-nota ev">Fuente: ') + h.count('class="ex-nota">Fuente: ') - (n == "cuentas-publicas")


def test_las_29_frases_con_su_veredicto():
    h, t = _html("afirmaciones"), pd.read_csv(RAIZ / "output" / "r10" / "afirmaciones_29.csv")
    assert h.count('class="fr"') == len(t) == 29
    for x in t.itertuples():
        assert h.count(f'data-det="f-{sitio.slug(x.id)}"') == 1
        trozo = h.split(f'id="f-{sitio.slug(x.id)}"')[1].split("</section>")[0]
        assert x.veredicto.capitalize() in trozo and sitio.esc(x.afirmacion.rstrip(".")) in trozo


def test_lecturas_del_empleo():
    """«Menos» solo si el intervalo excluye el cero; «sin diferencia clara», si lo contiene."""
    c = _c()
    b = lambda k: c.loc[f"R15_EMP_BRECHA_{k}"]  # noqa: E731
    assert b("M_edad_y_sexo").ic_sup < 0 and b("M_completo").ic_sup < 0 and b("África_edad_y_sexo").ic_sup < 0
    for k in ("H_edad_y_sexo", "H_completo", "América Latina_edad_y_sexo", "UE-14_edad_y_sexo"):
        assert b(k).ic_inf < 0 < b(k).ic_sup, k
    assert c.valor["R15_EMP_CONTRIB_FUERA"] > 50 and c.valor["R15_EMP_AUMENTO_ESPANA"] > 0
    assert abs(100 * (1 - c.valor["R15_EMP_AUMENTO_ESPANA"] / c.valor["R15_EMP_AUMENTO"]) - c.valor["R15_EMP_CONTRIB_FUERA"]) < 0.3


def test_fecundidad_de_2025():
    f, c = pd.read_csv(RAIZ / "output" / "r15" / "fecundidad.csv").set_index(["madre", "anio"]).icf, _c().valor
    assert round(f["Extranjero", 2025], 2) == c["R15_ICF_EXTRANJERO_2025"] and round(f["España", 2025], 2) == c["R15_ICF_ESPANA_2025"]
