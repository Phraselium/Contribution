"""M1 · Ronda 14 (a posteriori, D33): ganancia media anual por nacionalidad hasta 2024 (Encuesta Anual de Estructura Salarial, C1, bruto).

Dato oficial publicado por el INE (tablas 28190, por grupo de nacionalidad, y 28202, española y extranjera). Es ganancia bruta al año por trabajador, no
por hora: incluye la diferencia de jornada y de meses. No sustituye a la brecha por hora de la EES 2022 ni admite ajuste. Solo asalariados, sin
trabajadores del hogar ni sector agrario.
Salidas: output/r14/salario_anual.csv y output/cifras/r14_3_salario_anual.csv.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import OUT, RAW, Cifras  # noqa: E402

O = OUT / "r14"
R14 = "a posteriori (ronda 14)"
FUENTE = "Encuesta Anual de Estructura Salarial (INE, tablas 28190 y 28202)"
SEXO = {"Ambos sexos": "total", "Mujeres": "mujeres", "Hombres": "hombres"}


def lee(n: str) -> pd.DataFrame:
    d = pd.read_csv(RAW / "r14" / n, sep=";", dtype=str, encoding="utf-8-sig")
    # «-» delante de la cifra o vacío: el INE avisa de poca muestra o no publica; no se usa
    v = d.Total.str.strip()
    ok = v.str.fullmatch(r"[\d.]+,\d+")
    d["ganancia"] = pd.to_numeric(v.where(ok).str.replace(".", "", regex=False).str.replace(",", ".", regex=False))
    d["marca"] = v.where(~ok.fillna(False)).fillna("")
    return d.assign(anio=d.Periodo.astype(int), sexo=d.Sexo.map(SEXO))


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    b = lee("eaes_t28202.csv")
    b = b[b["Comunidades y Ciudades Autónomas"] == "Total Nacional"]
    a = lee("eaes_t28190.csv")
    a = a[~a.Nacionalidad.isin(["Total", "Española"])]
    t = pd.concat([b, a])[["Nacionalidad", "sexo", "anio", "ganancia", "marca"]]
    esp = t[t.Nacionalidad == "Española"].set_index(["sexo", "anio"]).ganancia
    t["brecha"] = 100 * (t.ganancia / [esp[k] for k in zip(t.sexo, t.anio)] - 1)
    t.sort_values(["Nacionalidad", "sexo", "anio"]).to_csv(O / "salario_anual.csv", index=False, float_format="%.2f")
    cf = Cifras("r14_3_salario_anual", "src/m1/r14_3_salario_anual.py")
    x = t.set_index(["Nacionalidad", "sexo", "anio"])
    for an in (2022, 2024):
        for g, i, gr in (("Española", "ESPANOLA", "nacionalidad española"), ("Extranjera", "EXTRANJERA", "nacionalidad extranjera")):
            cf.add(f"R14_SAL_ANUAL_{i}_{an}", round(x.ganancia[(g, "total", an)]), "€ al año", f"Ganancia media anual bruta por trabajador, {gr} ({R14})", "C1",
                   FUENTE, str(an), "España", gr, nivel_ajuste="bruto")
        for sx in ("total", "mujeres", "hombres"):
            suf = "" if sx == "total" else f"_{sx.upper()}"
            cf.add(f"R14_SAL_ANUAL_BRECHA{suf}_{an}", round(x.brecha[("Extranjera", sx, an)], 1), "%", "Diferencia de la ganancia media anual: extranjeros respecto a "
                   f"españoles, {sx if suf else 'ambos sexos'} ({R14})", "C1", FUENTE, str(an), "España", "nacionalidad extranjera", nivel_ajuste="bruto")
    cf.escribir()
    print(t[t.sexo == "total"].pivot(index="anio", columns="Nacionalidad", values="brecha").round(1).to_string())
    print(t[(t.anio == 2024)].round(1).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
