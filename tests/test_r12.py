"""Ronda 12: contribución fiscal neta a igual edad, sexo, educación y región."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src" / "m1"))
R = RAIZ / "output" / "r12"


def test_raking_iguala_los_margenes():
    import r12_1_nivel_completo as r
    rng = np.random.default_rng(20261019)
    a, b, w = rng.integers(0, 3, 500), rng.integers(0, 2, 500), rng.random(500)
    x, falta = r.raking(w, [(a, np.array([0.5, 0.3, 0.2])), (b, np.array([0.6, 0.4]))])
    assert falta == 0 and np.allclose(np.bincount(a, x), [0.5, 0.3, 0.2], atol=1e-6) and np.allclose(np.bincount(b, x), [0.6, 0.4], atol=1e-6)


def test_celdas_pequenas_se_unen():
    import r12_1_nivel_completo as r
    e5 = np.repeat([20, 25, 30], 40)
    h = np.tile([0, 1], 60)
    g = np.r_[np.ones(40, bool), np.arange(40) < 6, np.ones(40, bool)]     # el tramo de 25 solo tiene 6 personas del grupo
    c = r.celdas_edad_sexo(e5, h, g)
    assert min(np.bincount(c[g])) >= r.MIN_CELDA and set(c[e5 == 25]) <= set(c[e5 == 30])


def test_cuadra_con_lo_publicado():
    q = pd.read_csv(R / "nivel_completo_cuadre.csv").set_index(["grupo", "metodo", "nivel"]).dif.abs()
    assert q.xs("mco", level="metodo").max() < 15 and q[("Resto del mundo", "directa", "edad y sexo")] < 2


def test_lecturas_del_texto():
    q = pd.read_csv(R / "nivel_completo_resumen.csv").query("regla == 'publicadas' and nivel == 'completo'").set_index(["grupo", "convencion", "metodo"])
    l, n = q.lectura, q.neta
    rm, ue, met = "Resto del mundo", "Resto UE", ("directa", "mco", "estr_grupo")
    assert all(l[(rm, c, m)] == "negativo" for c in ("medio", "congestion") for m in met)
    assert all(l[(ue, "marginal", m)] == "positivo" and l[(ue, "congestion", m)] == "negativo" for m in met)
    assert l[(rm, "marginal", "directa")] == "positivo" and n[(rm, "marginal", "mco")] < 0 and n[(rm, "marginal", "estr_grupo")] < 0
    x = q.loc[(ue, "medio", "directa")]
    assert x.p025 < 0 < x.p975 and all(l[(ue, "medio", m)] == "negativo" for m in met[1:])
    s = pd.read_csv(R / "nivel_completo_sensibilidad.csv").query("convencion == 'medio'")
    assert (np.sign(s.neta) == s.grupo.map({rm: -1, ue: 1})).all()
