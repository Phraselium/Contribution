"""M1 · Ronda 15 (a posteriori, D36): fecundidad de 2025 y saldo migratorio exterior de 2025. Sin red.

Fecundidad: el mismo cálculo que A4.9 (a4_9_familias.icf_espana_extranjero) con la edición de la ECP que ya trae el 1 de enero de 2026,
necesaria para la población media de 2025. Debe reproducir el indicador publicado de 2024 con dos decimales; si la ECP se ha revisado, se
escribe la diferencia. Saldo: tabla 69765 (dato oficial). Lee tablas grandes no versionadas (checksum en data/fuentes.csv).
Salidas: output/r15/fecundidad.csv y cifras R15_ICF_* y R15_SALDO_*.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a4_9_familias as F  # noqa: E402
from comun import OUT, RAW, Cifras  # noqa: E402

O = OUT / "r15"
G = RAW / "r15" / "grandes"


def ecp_mujeres() -> pd.DataFrame:
    t = pd.read_csv(G / "ine_t56937_20261223.csv", sep=";", dtype=str)
    t = t[(t.Sexo == "Mujeres") & t.Periodo.str.startswith("1 de enero de")].copy()
    t["anio"] = t.Periodo.str[-4:].astype(int)
    t["e5"] = t["Grupo quinquenal de edad"].str.extract(r"(\d+)")[0].astype(float)
    t = t[t.e5.between(15, 45)].copy()
    t["v"] = F.num(t.Total)
    return t.rename(columns={t.columns[0]: "pais"})[["pais", "anio", "e5", "v"]]


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("r15_2_poblacion", "src/m1/r15_2_poblacion.py")
    pub = pd.read_csv(OUT / "cifras_clave.csv").set_index("id")["valor"].astype(float, errors="ignore")
    r = F.icf_espana_extranjero(ecp_mujeres())
    r = r.dropna(subset=["icf"])
    r[["madre", "anio", "icf"]].to_csv(O / "fecundidad.csv", index=False, float_format="%.4f")
    x = r.set_index(["madre", "anio"]).icf
    for g, k, n in (("España", "ESPANA", "en España"), ("Extranjero", "EXTRANJERO", "en el extranjero")):
        print(g, 2024, "publicado", pub[f"A4_B9_ICF_{k}_2024"], "ahora", round(x[(g, 2024)], 3), "· 2025", round(x[(g, 2025)], 3))
        assert abs(round(x[(g, 2024)], 2) - float(pub[f"A4_B9_ICF_{k}_2024"])) <= 0.011
        cf.add(f"R15_ICF_{k}_2025", round(x[(g, 2025)], 2), "hijos por mujer", f"Indicador coyuntural de fecundidad de las madres nacidas {n}",
               "C1", "MNP y ECP (INE)", "2025", "España", f"nacidas {n}")
    s = pd.read_csv(G / "ine_t69765_20261223.csv", sep=";", dtype=str)
    s.columns = ["ambito", "prov", "edad", "pais", "sexo", "tipo", "anio", "total"]
    s = s[(s.ambito == "Total Nacional") & s.prov.isna() & (s.edad == "Total") & (s.sexo == "Ambos sexos") & (s.tipo == "Saldo exterior")]
    v = F.num(s.total).groupby([s.pais, s.anio]).sum()
    for a in ("2024", "2025"):
        fuera = v[("Total", a)] - v[("España", a)]
        cf.add(f"R15_SALDO_FUERA_{a}", round(fuera / 1e3), "miles", f"Saldo migratorio con el extranjero de los nacidos fuera, {a}", "C1",
               "Estadística de Migraciones (INE)", a, "España", "nacidos fuera")
    cf.escribir()
    print(f"r15_2_poblacion: {len(cf.filas)} cifras")
    return 0


if __name__ == "__main__":
    sys.exit(main())
