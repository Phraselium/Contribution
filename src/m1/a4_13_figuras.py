"""M1-A4 · Figuras de la Parte IV (a posteriori (A4)). Sin red; solo lee salidas de los bloques 9 y 11. Sin cifras nuevas.

- a4_delincuencia_serie.png: tasa de condenados por 1.000 residentes de 18 y más a igual edad y sexo, por nacionalidad (española y
  extranjera), y cociente, 2013-último año (C4; agregados, no causal).
- a4_fecundidad_icf.png: indicador coyuntural de fecundidad por nacionalidad de la madre, 2009-2024 (C1).
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a4_comun as C  # noqa: E402

F = C.O / "figuras"
GRIS, AZUL = "#4d4d4d", "#1f77b4"


def main() -> int:
    F.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 9, "svg.hashsalt": "m1", "axes.spines.top": False, "axes.spines.right": False})
    t = pd.read_csv(C.O / "delincuencia_tasas_adultos.csv")
    t = t[t.nac.isin(["española", "extranjera"])].pivot_table(index="anio", columns="nac", values="tasa_edad_sexo")
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.3))
    ax = axs[0]
    ax.plot(t.index, t["española"], color=AZUL, marker="o", ms=3, label="nacionalidad española")
    ax.plot(t.index, t["extranjera"], color=GRIS, marker="o", ms=3, label="nacionalidad extranjera")
    ax.set_ylim(0, None)
    ax.set_title("Condenados por 1.000 residentes de 18 y más,\na igual edad y sexo (estructura de los españoles)")
    ax.legend(frameon=False)
    ax = axs[1]
    ax.plot(t.index, t["extranjera"] / t["española"], color=GRIS, marker="o", ms=3)
    ax.axhline(1, color="#999", lw=0.6)
    ax.set_ylim(0, None)
    ax.set_title("Cociente extranjera / española,\na igual edad y sexo")
    fig.text(0, -0.04, "Fuente: INE, Estadística de la Población Condenada (tabla 25645) y ECP (tabla 56947). Por nacionalidad, condenas "
             "firmes inscritas en el año; agregados, no causal. A posteriori (A4).", fontsize=7)
    fig.savefig(F / "a4_delincuencia_serie.png", bbox_inches="tight", dpi=150, metadata={"Software": None})
    plt.close(fig)
    f = pd.read_csv(C.O / "fecundidad_icf_espana_extranjero.csv").pivot_table(index="anio", columns="madre", values="icf")
    fig, ax = plt.subplots(figsize=(5.5, 3.3))
    ax.plot(f.index, f["España"], color=AZUL, marker="o", ms=3, label="madre española")
    ax.plot(f.index, f["Extranjero"], color=GRIS, marker="o", ms=3, label="madre extranjera")
    ax.set_ylim(0, None)
    ax.set_title("Indicador coyuntural de fecundidad por nacionalidad de la madre")
    ax.legend(frameon=False)
    fig.text(0, -0.04, "Fuente: INE, Indicadores Demográficos Básicos (tabla 1407). A posteriori (A4).", fontsize=7)
    fig.savefig(F / "a4_fecundidad_icf.png", bbox_inches="tight", dpi=150, metadata={"Software": None})
    plt.close(fig)
    print("a4_13_figuras:", sorted(p.name for p in F.glob("*.png")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
