"""M1 · Ronda 6, R6-M2 (a posteriori): bootstrap recalibrado de la variante simétrica de los bienes públicos.

En A4.3 el signo del intervalo de muestreo de las diferencias a igual edad y sexo coincide con el interruptor de bienes públicos: con
coste medio (principal, OCDE) el resto de la UE contiene el cero en 32 de 32 combinaciones y el resto del mundo queda por debajo; con
coste marginal cero para los nacidos fuera, los dos quedan por encima. Esa convención favorable no tenía simétrica. Aquí se añade:
bienes públicos a coste medio y servicios congestionables (GF03-GF06, GF08) con un coste marginal de los nacidos fuera igual al doble del
medio (f4_fiscal, opción resto="congestion"), en las 32 combinaciones de los demás supuestos, con las mismas réplicas bootstrap de
A4.3 (SEED=20261019). Supuesto, no estimación: el doble es simétrico del cero respecto al coste medio. Sin red.
Salida: output/r6/bootstrap_congestion.csv (la lee r6_1_fiscal.py).
"""
from __future__ import annotations

import itertools
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a4_3_bootstrap_combinaciones as B3  # noqa: E402
import f4_fiscal as F  # noqa: E402
from comun import OUT  # noqa: E402

O = OUT / "r6"
COMB = list(itertools.product([True, False], ["edad_sexo", "observado"], ["medio"], ["hijo", "padres"], ["epf", "uniforme"],
                              ["rentas", "persona"]))


def _comb(i: int) -> list[dict]:
    s = {**dict(zip(B3.SUP, COMB[i])), "resto": "congestion"}
    G = B3._G
    d = G["d"]
    punto = B3.medidas(F.contribuciones(d, G["ctas"], G["perf"], G["rat"], s))
    reps = [B3.medidas(F.contribuciones(d.assign(w=d.w * m), G["ctas"], G["perf"], G["rat"], s)) for m in G["mult"]]
    filas = []
    for k, v in punto.items():
        r = np.array([x[k] for x in reps])
        filas.append({**s, "comb": i, "grupo": k[0], "medida": k[1], "punto": v, "p025": np.percentile(r, 2.5),
                      "p975": np.percentile(r, 97.5), "ee": r.std(ddof=1), "replicas": len(r)})
    return filas


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=min(14, os.cpu_count() or 1), initializer=B3._init) as ex:
        filas = [f for res in ex.map(_comb, range(len(COMB))) for f in res]
    r = pd.DataFrame(filas)
    r.to_csv(O / "bootstrap_congestion.csv", index=False, float_format="%.2f")
    print(f"{len(COMB)} combinaciones × {B3.B} réplicas en {time.time() - t0:.0f} s")
    print(r.groupby(["grupo", "medida"]).apply(lambda x: pd.Series({"punto>0": (x.punto > 0).sum(), "ic>0": (x.p025 > 0).sum(),
                                                                     "ic<0": (x.p975 < 0).sum()}), include_groups=False).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
