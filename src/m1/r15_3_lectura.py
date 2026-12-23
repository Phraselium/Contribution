"""M1 · Ronda 15 (D36): dos cifras publicadas, escritas como las lee cualquiera («un 17 % menos», no «0,83 veces»). Sin dato ni cálculo nuevo.

Lee output/cifras_clave.csv y escribe output/cifras/r15_3_lectura.csv. El intervalo se da la vuelta con la misma cuenta.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import OUT, Cifras  # noqa: E402

RAZONES = {"R15_SAN_CONSULTAS_MENOS": ("R14_ESDE2025_RAZON_CONSULTAS_15MAS_EDADSEXO", "Consultas médicas"),
           "R15_SAN_MEDICAMENTOS_MENOS": ("R14_ESDE2025_RAZON_FAR_15MAS_EDADSEXO", "Medicamentos recetados")}


def main() -> int:
    c = pd.read_csv(OUT / "cifras_clave.csv").set_index("id")
    cf = Cifras("r15_3_lectura", "src/m1/r15_3_lectura.py")
    for i, (o, n) in RAZONES.items():
        r = c.loc[o]
        v, a, b = (round(100 * (1 - float(x)), 1) for x in (r.valor, r.ic_sup, r.ic_inf))
        assert a > 0   # «menos» solo si el intervalo excluye la igualdad
        cf.add(i, v, "% menos", f"{n} por persona de 15 y más años, nacidos fuera frente a nacidos en España de igual edad y sexo (es 1 − {o})",
               r.capa, r.fuente, r.periodo, r.ambito, "nacidos fuera", nivel_ajuste="edad y sexo", ic_inf=a, ic_sup=b)
    cf.escribir()
    print(f"r15_3_lectura: {len(cf.filas)} cifras")
    return 0


if __name__ == "__main__":
    sys.exit(main())
