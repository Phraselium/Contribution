"""A posteriori: publicar.py no regenera la publicación si falla alguna puerta de make check."""
from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src" / "m1"))
import check  # noqa: E402
import publicar  # noqa: E402


def test_no_publica_si_falla_una_puerta(tmp_path, monkeypatch):
    monkeypatch.setattr(check, "puertas_previas", lambda: ["pytest"])
    monkeypatch.setattr(publicar, "PUB", tmp_path / "publicacion")
    monkeypatch.setattr(publicar, "DOC", tmp_path / "publicacion" / "documento_m1")
    monkeypatch.setattr(publicar.cmod, "consolidar", lambda: (_ for _ in ()).throw(AssertionError("no debe consolidar")))
    assert publicar.main() == 1
    assert not (tmp_path / "publicacion").exists()


def test_puertas_previas_no_incluye_la_de_publicacion():
    nombres = [n for n, _ in check.pasos_previos()]
    assert "publicacion generada" not in nombres
    assert {"pytest", "puerta de la fase 5", "referencias", "lenguaje causal"} <= set(nombres)


def test_puertas_previas_devuelve_las_que_fallan(monkeypatch):
    monkeypatch.setattr(check, "pasos_previos", lambda: [("a", lambda: []), ("b", lambda: ["error"])])
    assert check.puertas_previas() == ["b"]
