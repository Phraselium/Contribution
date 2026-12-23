"""Ronda 18 (D39): estilo visual con fichas; el detalle, a un toque, y las reservas a la vista."""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import pytest

import sitio

RAIZ = Path(__file__).resolve().parents[1]
WEB = RAIZ / "publicacion" / "web"
T = pd.read_csv(RAIZ / "output" / "r10" / "afirmaciones_29.csv")


def _html(n: str) -> str:
    return (WEB / f"{n}.html").read_text(encoding="utf-8")


@pytest.mark.parametrize("n", [k for k, _ in sitio.TEMAS] + ["afirmaciones"])
def test_cada_ficha_abre_su_detalle(n):
    h = _html(n)
    fichas, detalles = re.findall(r'data-det="([^"]+)"', h), re.findall(r'class="det" id="([^"]+)"', h)
    assert sorted(fichas) == sorted(detalles) and len(set(fichas)) == len(fichas)
    assert all(f'href="#{x}"' in h for x in fichas)   # sin JavaScript, el enlace baja hasta el detalle
    if n != "afirmaciones":
        assert len(fichas) >= 2 and h.count('<section class="arg"') == 1


def test_columnas_segun_el_veredicto():
    en = [v for *_, vs in sitio.COLUMNAS for v in vs]
    assert len(en) == len(set(en)) and set(T.veredicto) <= set(en)
    h = _html("afirmaciones")
    for x in T.itertuples():
        nombre = next(n for _, n, _, vs in sitio.COLUMNAS if x.veredicto in vs)
        col = next(c for c in h.split('<section class="col"')[1:] if f'data-det="f-{sitio.slug(x.id)}"' in c)
        assert f"{nombre}</h2>" in col, x.id
    sin = next(vs for k, *_, vs in sitio.COLUMNAS if k == "sin")
    assert "incorrecta" not in sin and "«Sin pruebas» no quiere decir que la frase sea falsa" in h


def test_mismo_trato_a_favor_y_en_contra():
    """Todas las fichas tienen las mismas piezas, y el color depende del veredicto y no del sentido."""
    h = _html("afirmaciones")
    fichas = re.findall(r"<li (data-tema=.*?)</li>", h, re.S)
    assert len(fichas) == len(T) == 29
    for f in fichas:
        assert "style=" not in f and all(f.count(f'class="{c}') == 1 for c in ("fi-n", "fi-c", "fi-g", "ic"))
    cuenta = pd.Series(re.findall(r'data-sentido="([^"]+)"', h)).value_counts()
    assert cuenta["favorable"] == (T.sentido == "favorable").sum() and cuenta["desfavorable"] == (T.sentido == "desfavorable").sum()


def test_solo_azules_y_grises():
    css = sitio.ESTILO + " ".join(c for _, _, c, _ in sitio.COLUMNAS) + " ".join(_html(k) for k, _ in sitio.TEMAS)
    for x in {c.lower() for c in re.findall(r"#[0-9A-Fa-f]{6}\b", css)}:
        r, g, b = (int(x[i:i + 2], 16) for i in (1, 3, 5))
        assert r <= g + 1 <= b + 2, x   # ni rojos, ni verdes, ni morados


def test_reservas_a_la_vista():
    """La salvedad que cambia la lectura de una cifra no se esconde en el detalle."""
    def vista(n):
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", re.sub(r'<div class="detalles">.*?</section></div>', "", _html(n), flags=re.S)))
    assert "con otras dos formas de comparar sale negativo" in vista("cuentas-publicas") and "también sale negativo" in vista("index")
    assert "serían entre" in vista("seguridad") and "Son condenas, no delitos cometidos" in vista("seguridad")
    assert "la demanda total crece con la población" in vista("servicios") and "también creció" in vista("trabajo")
    assert "sin revisar" in vista("vivienda") and "no se pueden comparar cifra a cifra" in vista("vivienda")


def test_pictogramas_salen_de_las_cifras():
    c = pd.read_csv(RAIZ / "output" / "cifras_clave.csv").set_index("id")
    assert sitio._n_iconos("R15_EMP_CONTRIB_FUERA/10", c) == pytest.approx(c.valor["R15_EMP_CONTRIB_FUERA"] / 10)
    assert sitio._n_iconos("10-R15_SAN_CONSULTAS_MENOS/10", c) == pytest.approx(10 - c.valor["R15_SAN_CONSULTAS_MENOS"] / 10)
    assert sitio._n_iconos("R12_DIRECTA_Resto_del_mundo_MEDIO/200", c) == pytest.approx(-c.valor["R12_DIRECTA_Resto_del_mundo_MEDIO"] / 200)
