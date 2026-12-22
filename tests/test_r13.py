"""Ronda 13 (D32): el primer plano de la web se recorta sin perder texto ni cambiar cifras o veredictos."""
import re
import subprocess
from html import unescape
from pathlib import Path

import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
WEB = RAIZ / "publicacion" / "web"
BASE = "03da72d"   # última versión publicada antes de la ronda 13


def _plano(html: str) -> str:
    html = re.sub(r"<(script|style)\b.*?</\1>", " ", html, flags=re.S)
    return re.sub(r"\W+", " ", unescape(re.sub(r"<[^>]+>", "", html))).lower()


def _antes(ruta: str) -> str:
    r = subprocess.run(["git", "show", f"{BASE}:{ruta}"], cwd=RAIZ, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        pytest.skip("historial no disponible (clon superficial)")
    return r.stdout


def test_nada_se_pierde():
    from f6_afirmaciones import render
    c = pd.read_csv(RAIZ / "output" / "cifras_clave.csv")
    web = " ".join(_plano(p.read_text(encoding="utf-8")) for p in WEB.glob("*.html"))
    faltan = []
    for linea in render(re.sub(r"<!--.*?-->", "", _antes("docs/documento/sitio.md"), flags=re.S), c).splitlines():
        campo, _, resto = linea.partition(":")
        if linea.startswith("- "):
            partes = linea[2:].split("|")[:2]
        elif campo in ("titulo", "respuesta", "implicaciones", "titular", "hallazgo", "favorable", "desfavorable"):
            partes = resto.replace("@fiscal|", "").split("|")[:2]
        else:
            continue
        faltan += [x for x in partes if _plano(x).strip() and _plano(x).strip() not in web]
    assert not faltan, faltan[:5]


def test_resumen_anterior_conservado():
    doc = (RAIZ / "docs" / "documento" / "documento.md").read_text(encoding="utf-8")
    viejo = _antes("docs/documento/documento.md").split("### Resumen ejecutivo\n")[1].split("*Resumen reescrito a posteriori")[0].strip()
    assert viejo in doc.split("## Bloque 11")[1]


def test_cifras_y_veredictos_intactos():
    """Ninguna cifra publicada cambia ni desaparece; las rondas posteriores solo añaden identificadores (la 14, los R14_*)."""
    antes = _antes("output/cifras_clave.csv").splitlines()
    ahora = (RAIZ / "output" / "cifras_clave.csv").read_text(encoding="utf-8").splitlines()
    assert not set(antes) - set(ahora)
    assert {x.split(",")[0][:4] for x in set(ahora) - set(antes)} <= {"R14_"}
    f = "output/r10/afirmaciones_29.csv"
    assert _antes(f) == (RAIZ / f).read_text(encoding="utf-8")


def test_portada_da_el_signo_en_los_dos_sentidos():
    t = (RAIZ / "docs" / "documento" / "sitio.md").read_text(encoding="utf-8").split("@@ bloque-1")[0]
    fiscal = next(x for x in t.splitlines() if x.startswith("tarjeta: cuentas-publicas"))
    assert "_MEDIO&" in fiscal and "_MARGINAL|" in fiscal and "_CONGESTION}}" in fiscal and "otros dos métodos" in fiscal
