"""Resumen en inglés (D40): mismas cifras que la portada en español, una sola página y enlaces en los dos sentidos."""
from __future__ import annotations

import re
import sys
from html import unescape
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "m1"))
import sitio  # noqa: E402

WEB = Path(__file__).resolve().parents[1] / "publicacion" / "web"
ES, EN = ((WEB / f).read_text(encoding="utf-8") for f in ("index.html", "english.html"))


def _t(h: str) -> str:
    h = h.split("<main")[1].split(">", 1)[1].split("</main>")[0]
    h = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", h, flags=re.S)
    h = re.sub(r"</?(?:span|strong|em|a|i)\b[^>]*>", "", h)   # en línea: no separan palabras
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", h)).split())


def _numeros(h: str, ingles: bool) -> set[float]:
    miles, dec = (",", ".") if ingles else (".", ",")
    return {float(x.replace(miles, "").replace(dec, ".")) for x in re.findall(r"\d+(?:[.,]\d+)*", _t(h))}


def test_cada_cifra_grande_es_la_de_la_portada():
    grandes = lambda h, ing: [sorted(_numeros("<main>" + b + "</main>", ing)) for b in re.findall(r'<p class="big-v">.*?</p>', h, flags=re.S)]  # noqa: E731
    es, en = grandes(ES, False), grandes(EN, True)
    assert len(es) == len(en) == 6 and es == en
    assert re.findall(r"<strong>(\d+)</strong>", ES) == re.findall(r"<strong>(\d+)</strong>", EN)


def test_ninguna_cifra_que_no_este_en_la_web_en_espanol():
    todas = set()
    for k, _ in sitio.NAV:
        todas |= _numeros((WEB / f"{k}.html").read_text(encoding="utf-8"), False)
    assert _numeros(EN, True) - todas == set()


@pytest.mark.parametrize("patron", [r"\d,\d{1,2}(?!\d)", r"\d\.\d{3}\b", r"\d %"])
def test_formato_ingles(patron):
    assert not re.search(patron, _t(EN))


def test_enlaces_en_los_dos_sentidos_y_breve():
    assert '<html lang="en">' in EN and 'href="index.html" lang="es"' in EN and 'href="english.html" lang="en"' in ES
    assert all('hreflang="en"' in h and 'hreflang="x-default"' in h for h in (ES, EN))
    assert len(_t(EN).split()) <= 640 and not sitio.CODIGO_INTERNO.search(_t(EN))
