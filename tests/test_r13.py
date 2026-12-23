"""Ronda 13 (D32): se recorta sin cambiar cifras o veredictos. Desde la ronda 15 (D36) el texto retirado de la web queda en el documento y en git."""
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
BASE = "03da72d"   # última versión publicada antes de la ronda 13


def _antes(ruta: str) -> str:
    r = subprocess.run(["git", "show", f"{BASE}:{ruta}"], cwd=RAIZ, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        pytest.skip("historial no disponible (clon superficial)")
    return r.stdout


def test_resumen_anterior_conservado():
    doc = (RAIZ / "docs" / "documento" / "documento.md").read_text(encoding="utf-8")
    viejo = _antes("docs/documento/documento.md").split("### Resumen ejecutivo\n")[1].split("*Resumen reescrito a posteriori")[0].strip()
    assert viejo in doc.split("## Bloque 11")[1]


def test_cifras_y_veredictos_intactos():
    """Ninguna cifra publicada cambia ni desaparece; las rondas posteriores solo añaden identificadores (R14_*, R15_*, R17_*)."""
    antes = _antes("output/cifras_clave.csv").splitlines()
    ahora = (RAIZ / "output" / "cifras_clave.csv").read_text(encoding="utf-8").splitlines()
    assert not set(antes) - set(ahora)
    assert {x.split(",")[0][:4] for x in set(ahora) - set(antes)} <= {"R14_", "R15_", "R17_"}
    f = "output/r10/afirmaciones_29.csv"
    assert _antes(f) == (RAIZ / f).read_text(encoding="utf-8")


def test_portada_da_el_signo_en_los_dos_sentidos():
    t = (RAIZ / "docs" / "documento" / "sitio.md").read_text(encoding="utf-8").split("@@ poblacion")[0]
    fiscal = next(x for x in t.splitlines() if x.startswith("tarjeta: cuentas-publicas"))
    assert "_MEDIO&" in fiscal and "_MARGINAL|" in fiscal and "con otras dos formas de comparar también sale negativo" in fiscal
