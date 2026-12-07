"""M1-A4 · Bloque 1 (a posteriori): segunda generación con los módulos de transmisión intergeneracional de la ECV
(docs/ampliacion_a4.md, 1).

ECV 2011 y 2019, adultos de 25-59 años del módulo (los únicos con país de nacimiento del padre y de la madre: PT060 y PT070; el módulo
de 2023 no lo trae). Grupos:
- segunda generación: nacidos en España con al menos un progenitor nacido fuera;
- variante «extranjera»: además, al menos un progenitor de nacionalidad extranjera (PT090/PT100), lo que excluye a hijos de
  emigrantes españoles nacidos fuera;
- primera generación: nacidos fuera (para situar a la segunda);
- referencia: nacidos en España de padre y madre nacidos en España.
Medidas: ocupado (PL031 1-4); renta disponible equivalente del hogar (escala OCDE modificada aproximada con el tamaño del hogar y los
adultos del fichero de personas: los de 14 y 15 años cuentan como menores); prestaciones monetarias recibidas por persona (personales
más las del hogar repartidas por persona); contribución directa por persona (impuestos sobre la renta y cotizaciones del hogar
repartidos según la renta bruta personal, más cotizaciones del empleador, menos prestaciones monetarias). Las medidas en euros se
expresan en % de la media de la referencia del mismo año (así se suman 2011 y 2019 sin deflactar). Tres niveles con efectos fijos de
año: bruto; edad (quinquenal) y sexo; además estudios (tres niveles) y región (NUTS2). EE agrupados por hogar; pesos personales PB040.
La ECV no publica estratos ni secciones: no se reproduce el diseño completo (se dice). Celdas < 50 observaciones, suprimidas.
Salidas: output/a4/segunda_generacion.csv y cifras A4_B1_*.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a4_comun as C  # noqa: E402
import econ  # noqa: E402
from comun import UMBRAL_CELDA, Cifras  # noqa: E402

ECV = "ECV 2011 y 2019 (INE, módulo de transmisión intergeneracional)"
FUERA = {"2", "3", "4"}
NIVELES = ("bruto", "edad y sexo", "completo")


def num(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.str.strip() if s.dtype == object else s, errors="coerce")


def educ(v: pd.Series, anio: int) -> pd.Series:
    x = num(v)
    if anio == 2011:   # ISCED 1997 a un dígito
        return pd.Series(np.select([x <= 2, x <= 4, x >= 5], ["baja", "media", "alta"], "nd"), index=v.index).where(x.notna(), "nd")
    return pd.Series(np.select([x < 300, x < 500, x >= 500], ["baja", "media", "alta"], "nd"), index=v.index).where(x.notna(), "nd")


def cargar(anio: int) -> pd.DataFrame:
    f = C.ecv_modulo(anio)
    p, h, dd = f["P"], f["H"], f["D"]
    p = p.apply(lambda s: s.str.strip())
    d = pd.DataFrame({"anio": anio, "pid": num(p.PB030), "w": num(p.PB040), "edad": anio - 1 - num(p.PB140),
                      "sexo": p.PB150.map({"1": "hombre", "2": "mujer"}), "nac": p.PB210, "padre": p.PT060, "madre": p.PT070,
                      "nac_padre": p.PT090, "nac_madre": p.PT100, "educ": educ(p.PE040, anio),
                      "ocupado": num(p.PL031).between(1, 4).astype(float).where(num(p.PL031).notna())})
    d["hid"] = (d.pid // 100).astype("int64")
    ing = ["PY010G", "PY050G", "PY090G", "PY100G", "PY110G", "PY120G", "PY130G", "PY140G"]
    for c in ing + ["PY030G"]:
        d[c] = num(p[c]).fillna(0.0)
    h = h.apply(lambda s: s.str.strip())
    hh = pd.DataFrame({"hid": num(h.HB030).astype("int64"), "HY020": num(h.HY020), "HY140G": num(h.HY140G).fillna(0),
                       "n": num(h.HX040), "prest_h": num(h.HY050G).fillna(0) + num(h.HY060G).fillna(0) + num(h.HY070G).fillna(0)})
    dd = dd.apply(lambda s: s.str.strip())
    hh = hh.merge(pd.DataFrame({"hid": num(dd.DB030).astype("int64"), "region": dd.DB040}), on="hid", how="left")
    d = d.merge(hh, on="hid", how="left")
    adultos = d.groupby("hid").pid.transform("size").clip(upper=d.n)   # personas de 16 y más del fichero P
    d["renta_eq"] = d.HY020 / (1 + 0.5 * (adultos - 1) + 0.3 * (d.n - adultos).clip(lower=0))
    bruta = d.PY010G + d.PY050G.clip(lower=0) + d[["PY090G", "PY100G", "PY110G", "PY120G", "PY130G", "PY140G"]].sum(axis=1)
    tot = bruta.groupby(d.hid).transform("sum")
    cuota = np.where(tot > 0, bruta / tot.where(tot > 0, 1), 1 / adultos)
    d["prestaciones"] = d[["PY090G", "PY100G", "PY110G", "PY120G", "PY130G", "PY140G"]].sum(axis=1) + d.prest_h / d.n
    d["contrib_directa"] = d.HY140G * cuota + d.PY030G - d.prestaciones
    d = d[d.edad.between(25, 59) & d.padre.isin(["1"] + sorted(FUERA)) & d.madre.isin(["1"] + sorted(FUERA)) & d.nac.isin(["1", "2", "3"])]
    alguno = d.padre.isin(FUERA) | d.madre.isin(FUERA)
    ext = d.nac_padre.isin(FUERA) | d.nac_madre.isin(FUERA)
    d["grupo"] = np.select([d.nac.isin(["2", "3"]), (d.nac == "1") & alguno, (d.nac == "1") & ~alguno],
                           ["primera generación", "segunda generación", "referencia"], "otro")
    d["seg_ext"] = (d.grupo == "segunda generación") & ext
    return d


def niveles(d: pd.DataFrame, y: str, grupos: list[str]) -> list[dict]:
    x = d.dropna(subset=[y, "w"]).copy()
    x = x[x.grupo.isin(["referencia"] + grupos)]
    x["e5"] = (x.edad // 5 * 5).astype(int).astype(str) + "|" + x.sexo
    out = []
    dummies = {k: pd.get_dummies(x[k].astype(str), drop_first=True).to_numpy(float) for k in ("anio", "e5", "educ", "region")}
    G = np.column_stack([(x.grupo == g).astype(float) for g in grupos])
    c = np.ones((len(x), 1))
    for nivel, X in (("bruto", np.hstack([c, G, dummies["anio"]])), ("edad y sexo", np.hstack([c, G, dummies["anio"], dummies["e5"]])),
                     ("completo", np.hstack([c, G, dummies["anio"], dummies["e5"], dummies["educ"], dummies["region"]]))):
        r = econ.ols(x[y].to_numpy(float), X, x.hid.astype(str) + "_" + x.anio.astype(str), x.w.to_numpy(float))
        for i, g in enumerate(grupos):
            n = int((x.grupo == g).sum())
            ok = n >= UMBRAL_CELDA
            out.append({"variable": y, "grupo": g, "nivel_ajuste": nivel, "brecha": r["b"][1 + i] if ok else np.nan,
                        "ee": r["se"][1 + i] if ok else np.nan, "n_muestral": n,
                        "media_grupo": np.average(x.loc[x.grupo == g, y], weights=x.loc[x.grupo == g, "w"]) if ok else np.nan,
                        "media_referencia": np.average(x.loc[x.grupo == "referencia", y], weights=x.loc[x.grupo == "referencia", "w"])})
    return out


def main() -> int:
    C.O.mkdir(parents=True, exist_ok=True)
    d = pd.concat([cargar(2011), cargar(2019)], ignore_index=True)
    # medidas en euros: % de la media de la referencia del mismo año
    for v in ("renta_eq", "prestaciones", "contrib_directa"):
        m = d[d.grupo == "referencia"].groupby("anio").apply(lambda g: np.average(g[v].dropna(), weights=g.loc[g[v].notna(), "w"]),
                                                            include_groups=False)
        d[f"{v}_rel"] = 100 * d[v] / d.anio.map(m).abs()
    d.loc[d.seg_ext, "grupo2"] = "segunda generación (progenitor extranjero)"
    filas = []
    for y in ("ocupado", "renta_eq_rel", "prestaciones_rel", "contrib_directa_rel"):
        filas += niveles(d, y, ["segunda generación", "primera generación"])
        filas += [dict(f, grupo="segunda generación (progenitor extranjero)") for f in
                  niveles(d.assign(grupo=np.where(d.seg_ext, "sgx", np.where(d.grupo == "referencia", "referencia", "otro"))), y, ["sgx"])]
    r = pd.DataFrame(filas)
    r.to_csv(C.O / "segunda_generacion.csv", index=False, float_format="%.5f")
    cf = Cifras("a4_1_segunda_generacion", "src/m1/a4_1_segunda_generacion.py")
    nombre = {"ocupado": ("EMPLEO", "pp", "Brecha de la tasa de empleo de 25-59 años"),
              "renta_eq_rel": ("RENTA", "% de la media de la referencia", "Diferencia de renta disponible equivalente"),
              "prestaciones_rel": ("PREST", "% de la media de la referencia", "Diferencia de prestaciones monetarias por persona"),
              "contrib_directa_rel": ("CONTRIB", "% de la media de la referencia", "Diferencia de contribución directa por persona "
                                      "(impuestos sobre la renta y cotizaciones menos prestaciones monetarias)")}
    gid = {"segunda generación": "SEGGEN", "primera generación": "PRIMGEN", "segunda generación (progenitor extranjero)": "SEGGEN_EXT"}
    nid = {"bruto": "BRUTO", "edad y sexo": "EDADSEXO", "completo": "COMPLETO"}
    for _, x in r[r.brecha.notna()].iterrows():
        k, u, txt = nombre[x.variable]
        f = 100 if x.variable == "ocupado" else 1
        cf.add(f"A4_B1_{k}_{gid[x.grupo]}_{nid[x.nivel_ajuste]}", round(f * x.brecha, 1), u,
               f"{txt}, {x.grupo} frente a nacidos en España de padre y madre nacidos en España, 25-59 años, {x.nivel_ajuste} "
               f"(n = {x.n_muestral}; efectos fijos de año) ({C.A4})", "C1" if x.nivel_ajuste == "bruto" and x.variable == "ocupado" else "C4",
               ECV, "2011 y 2019", "España", x.grupo, nivel_ajuste=x.nivel_ajuste,
               ic_inf=round(f * (x.brecha - 1.96 * x.ee), 1), ic_sup=round(f * (x.brecha + 1.96 * x.ee), 1))
    for g, k in gid.items():
        n = int(r.loc[r.grupo == g, "n_muestral"].max())
        cf.add(f"A4_B1_N_{k}", n, "personas (muestra)", f"Adultos de 25-59 años del módulo de la ECV 2011 y 2019: {g} ({C.A4})", "C1",
               ECV, "2011 y 2019", "España", g)
    cf.escribir()
    print(f"a4_1_segunda_generacion: {len(cf.filas)} cifras")
    print(r.pivot_table(index=["variable", "grupo"], columns="nivel_ajuste", values="brecha").round(3).to_string())
    print(r.groupby("grupo").n_muestral.max())
    return 0


if __name__ == "__main__":
    sys.exit(main())
