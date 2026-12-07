"""M1-A2 · Bloque 7 (a posteriori): figuras de la ampliación A2 a partir de las salidas versionadas de output/a2 (sin red).
Los mapas del bloque 3 y la figura de la reserva nativa del bloque 6 los generan sus propios scripts; publicar.py copia todo
output/a2/figuras a publicacion/documento_m1/figuras.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a2_comun import RAMAS, O  # noqa: E402

plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})
F = O / "figuras"


def cuotas_ramas() -> None:
    s = pd.read_csv(O / "sector_cuotas.csv", dtype={"sector": str})
    top = s[s.anio == 2025].sort_values("cuota_fuera", ascending=False).sector.head(5).tolist()
    fig, ax = plt.subplots(figsize=(7, 3.4))
    for k in RAMAS:
        x = s[s.sector == k].sort_values("anio")
        ax.plot(x.anio, 100 * x.cuota_fuera, lw=1.6 if k in top else 0.8, color=None if k in top else "#b0b0b0",
                label=RAMAS[k] if k in top else None)
    ax.set_ylabel("% de los ocupados de la rama nacidos fuera")
    ax.set_title("Cuota de nacidos fuera por rama (EPA, ACT1; 2026 = media de T1-T3; A2)", fontsize=9)
    ax.xaxis.get_major_locator().set_params(integer=True)
    ax.legend(fontsize=6.5, frameon=False, loc="upper left")
    fig.savefig(F / "a2_cuota_ramas.png", bbox_inches="tight")
    plt.close(fig)


def automatizacion() -> None:
    m = pd.read_csv(O / "automatizacion_medias_epa.csv")
    m = m[m.definicion == "nacidos fuera"].set_index("grupo")
    ind = [("oit_expuesta", "Expuesta a la IA generativa\n(OIT, gradientes 1-4)"), ("oit_alta", "Muy expuesta a la IA\ngenerativa (OIT, 3-4)"),
           ("fo_alto", "Riesgo alto de\nautomatización (Frey-Osborne)"), ("robot_alto", "Muy expuesta a robots\n(Webb, percentil ≥ 75)")]
    fig, ax = plt.subplots(figsize=(8.5, 3.4))
    w = 0.38
    for i, (g, col) in enumerate((("España", "#1f77b4"), ("Nacidos fuera", "#4d4d4d"))):
        ax.bar([j + (i - 0.5) * w for j in range(len(ind))], [100 * m.loc[g, k] for k, _ in ind], w, color=col,
               label="nacidos en España" if g == "España" else "nacidos fuera")
    ax.set_xticks(range(len(ind)), [t for _, t in ind], fontsize=6.5)
    ax.set_ylabel("% de los ocupados (2025)")
    ax.set_title("Ocupados en ocupaciones expuestas, por origen (bruto; gran grupo CNO-11; C4)", fontsize=9)
    ax.legend(frameon=False, fontsize=7)
    fig.savefig(F / "a2_automatizacion.png", bbox_inches="tight")
    plt.close(fig)


def main() -> int:
    F.mkdir(parents=True, exist_ok=True)
    cuotas_ramas()
    automatizacion()
    print("a2_7_figuras: output/a2/figuras")
    return 0


if __name__ == "__main__":
    sys.exit(main())
