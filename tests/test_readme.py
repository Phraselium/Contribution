"""El README es la portada: sus resultados son frases literales del documento publicado y sus enlaces internos existen."""
from __future__ import annotations

import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
README = (RAIZ / "README.md").read_text(encoding="utf-8")


def test_resultados_literales_del_documento():
    documento = (RAIZ / "publicacion" / "documento_m1" / "documento.md").read_text(encoding="utf-8")
    bloque = re.search(r"<!-- resultados:.*?-->\n(.*?)<!-- fin resultados -->", README, flags=re.S).group(1)
    frases = [x[2:].strip() for x in bloque.splitlines() if x.startswith("- ")]
    assert frases
    assert [f for f in frases if f not in documento] == []


def test_enlaces_internos():
    enlaces = re.findall(r"\]\((?!https?://|#)([^)#]+)", README)
    assert enlaces
    assert [x for x in enlaces if not (RAIZ / x).exists()] == []
