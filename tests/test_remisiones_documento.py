"""Ronda 7 (a posteriori): tras la reorganización en bloques MECE, toda remisión interna del documento a una sección con etiqueta
(A2.x, A3.x, A4.x, R6-Mx, «sección N», «anexo X») apunta a un encabezado que existe en docs/documento/documento.md."""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOC = (RAIZ / "docs" / "documento" / "documento.md").read_text(encoding="utf-8")
ENCABEZADOS = [l.lstrip("#").strip() for l in DOC.splitlines() if re.match(r"^#{2,3} ", l)]


def _existe(prefijo: str) -> bool:
    return any(e.startswith(prefijo) or f" {prefijo}" in e for e in ENCABEZADOS)


def test_remisiones_a_secciones_etiquetadas():
    cuerpo = "\n".join(l for l in DOC.splitlines() if not l.startswith("#"))
    faltan = set()
    for et in set(re.findall(r"\b(A[234]\.\d{1,2})\b", cuerpo)):
        if not any(e.startswith(et + " ") for e in ENCABEZADOS):
            faltan.add(et)
    for n in set(re.findall(r"\bR6-M(\d{1,2})\b", cuerpo)):
        if not _existe(f"R6-M{n}"):
            faltan.add(f"R6-M{n}")
    for n in set(re.findall(r"\bsecci[oó]n (\d)\b", cuerpo, flags=re.I)):
        if not any(e.startswith(f"Sección {n}") for e in ENCABEZADOS):
            faltan.add(f"sección {n}")
    for x in set(re.findall(r"\banexo ([GHJK])\b", cuerpo, flags=re.I)):
        if not any(e.startswith(f"Anexo {x.upper()}.") for e in ENCABEZADOS):
            faltan.add(f"anexo {x}")
    assert not faltan, f"remisiones a secciones inexistentes: {sorted(faltan)}"


def test_bloques_mece_en_orden():
    bloques = [int(m) for m in re.findall(r"^## Bloque (\d+)\. ", DOC, flags=re.M)]
    assert bloques == list(range(12))
