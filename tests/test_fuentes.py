"""M1 · Descargador: la comparación con el registro usa la ruta completa (familia incluida), no solo el nombre del fichero."""
import csv
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src" / "m1"))
import fuentes  # noqa: E402


def test_sha_registrados_distingue_familias(tmp_path, monkeypatch):
    cat = tmp_path / "fuentes.csv"
    with cat.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fuentes.COLS)
        w.writeheader()
        w.writerow({c: "" for c in fuentes.COLS} | {"ruta": "data/raw/ecv/grandes/datos_2025.zip", "url": "https://x/ecv", "sha256": "a" * 64})
        w.writerow({c: "" for c in fuentes.COLS} | {"ruta": "data/raw/epf/grandes/otro.zip", "url": "https://x/epf_otro", "sha256": "b" * 64})
    monkeypatch.setattr(fuentes, "CATALOGO", cat)
    # misma ruta en otra familia: no cuenta como edición anterior (antes daba una falsa discrepancia)
    assert fuentes.sha_registrados("https://x/epf", "epf", "datos_2025.zip") == set()
    # misma familia y nombre (en grandes/): sí
    assert fuentes.sha_registrados("https://x/nueva", "ecv", "datos_2025.zip") == {"a" * 64}
    # misma URL: sí, aunque cambie el nombre
    assert fuentes.sha_registrados("https://x/epf_otro", "epf", "renombrado.zip") == {"b" * 64}
